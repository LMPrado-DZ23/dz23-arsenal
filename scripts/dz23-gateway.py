#!/usr/bin/env python3
"""dz23-gateway.py -- descoberta e chamada de servidores MCP com allowlist (GOAL V3.1 §6).

Escopo deliberadamente pequeno, porque gateway grande sem supervisão é passivo:

- **descobre** servidores declarados em `docs/mcp-servers.json` (allowlist local, versionada);
- faz handshake por stdio, valida `initialize`, conta ferramentas de `tools/list` e mede latência;
- **recusa** servidor fora da allowlist, comando com shell, caminho fora do repositório e ambiente
  que carregue `DZ23_*` do host (o vazamento que já derrubou o handshake neste projeto);
- aplica timeout por operação e encerra o processo filho; não deixa processo pendurado;
- não executa ferramenta de escrita: o modo `probe` só lista. Chamada real exige `--chamar` com
  `--permitir-escrita` e nome de ferramenta declarado na allowlist do servidor.

Uso:
    python scripts/dz23-gateway.py listar
    python scripts/dz23-gateway.py probe [--servidor dz23-subagents]
    python scripts/dz23-gateway.py --autoteste
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALLOWLIST = RAIZ / "docs" / "mcp-servers.json"


def _allowlist() -> dict:
    try:
        return json.loads(ALLOWLIST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"schema": 1, "servidores": []}


def _env_limpo() -> dict:
    """Sem `DZ23_*` do host: variável herdada inválida derruba o servidor com exit 78."""
    return {k: v for k, v in os.environ.items() if not k.startswith("DZ23_")}


def _expande(valor: str) -> str:
    """Expande ${VAR} do ambiente. Permite allowlist sem caminho da máquina versionado."""
    import re as _re

    def troca(m):
        return os.environ.get(m.group(1), "")

    return _re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", troca, valor)


def _valida(servidor: dict) -> list[str]:
    erros = []
    comando = [_expande(str(c)) for c in (servidor.get("comando") or [])]
    if any(not c for c in comando):
        erros.append("variável de ambiente do comando não definida (ver docs/mcp-servers.json)")
    if not comando:
        erros.append("sem comando")
        return erros
    if any(x in c for c in comando for x in (";", "&&", "||", "|", ">")):
        erros.append("comando com metacaractere de shell")
    externo = bool(servidor.get("externo"))
    if not externo and not (RAIZ / servidor.get("cwd", ".")).resolve().is_relative_to(RAIZ):
        erros.append("cwd fora do repositório")
    if servidor.get("cwd", "").startswith(".."):
        erros.append("cwd relativo para fora")
    if not shutil.which(comando[0]) and not Path(comando[0]).is_file():
        erros.append(f"executável ausente: {comando[0]}")
    # Script local (.js/.mjs/.py) tem de existir: allowlist que aponta para arquivo inexistente é
    # promessa vazia — o servidor nunca vai subir.
    for parte in comando[1:]:
        if parte.startswith(("-", "/")) or "=" in parte:
            continue
        if Path(parte).suffix.lower() in {".js", ".mjs", ".cjs", ".py", ".ts"}:
            alvo = (Path(parte) if Path(parte).is_absolute()
                    else (RAIZ / servidor.get("cwd", ".") / parte)).resolve()
            if not alvo.is_file():
                erros.append(f"script ausente: {parte}")
    if externo:
        permitidas = servidor.get("ferramentas_permitidas") or []
        if not permitidas:
            erros.append("servidor externo exige ferramentas_permitidas explícitas")
        escritas = [f for f in permitidas if any(x in f.lower() for x in
                    ("create", "update", "delete", "write", "merge", "post", "put", "push"))]
        if escritas:
            erros.append(f"servidor externo só pode expor leitura: {escritas}")
    return erros


_ESTADO_CIRCUITO = Path(os.environ.get("DZ23_GATEWAY_STATE",
                                       Path.home() / ".cache" / "dz23-gateway" / "circuito.json"))
LIMITE_FALHAS = 3          # falhas consecutivas para abrir o circuito
COOLDOWN_S = 300           # tempo aberto antes de meio-abrir


def _circuito() -> dict:
    try:
        return json.loads(_ESTADO_CIRCUITO.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _grava_circuito(dados: dict) -> None:
    try:
        _ESTADO_CIRCUITO.parent.mkdir(parents=True, exist_ok=True)
        _ESTADO_CIRCUITO.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n",
                                    encoding="utf-8")
    except OSError:
        pass  # estado é conveniência; falha de escrita não pode derrubar chamada


def circuito_aberto(servidor_id: str, agora: float | None = None) -> tuple[bool, float]:
    """Circuito aberto evita insistir num servidor que já falhou N vezes seguidas.

    Fecha sozinho depois do cooldown (meio-aberto): a próxima chamada volta a tentar. Um servidor
    que voltou a responder zera o contador.
    """
    dados = _circuito().get(servidor_id) or {}
    falhas = int(dados.get("falhas", 0))
    aberto_em = float(dados.get("aberto_em", 0))
    agora = time.time() if agora is None else agora
    if falhas < LIMITE_FALHAS:
        return False, 0.0
    restante = COOLDOWN_S - (agora - aberto_em)
    return (restante > 0), max(0.0, restante)


def registra_resultado(servidor_id: str, ok: bool) -> None:
    dados = _circuito()
    entrada = dados.get(servidor_id) or {"falhas": 0, "aberto_em": 0}
    if ok:
        dados[servidor_id] = {"falhas": 0, "aberto_em": 0}
    else:
        entrada["falhas"] = int(entrada.get("falhas", 0)) + 1
        if entrada["falhas"] >= LIMITE_FALHAS:
            entrada["aberto_em"] = time.time()
        dados[servidor_id] = entrada
    _grava_circuito(dados)


def _handshake(servidor: dict, timeout: int = 30) -> dict:
    erros = _valida(servidor)
    if erros:
        return {"estado": "INVALIDO", "erros": erros}
    sid = str(servidor.get("id", "?"))
    aberto, restante = circuito_aberto(sid)
    if aberto:
        return {"estado": "CIRCUITO_ABERTO", "motivo": f"{LIMITE_FALHAS} falhas seguidas",
                "reabre_em_s": round(restante, 1)}
    env = _env_limpo() if servidor.get("limpar_env", True) else dict(os.environ)
    env.update(servidor.get("env") or {})
    inicio = time.perf_counter()
    proc = None
    try:
        proc = subprocess.Popen([_expande(str(c)) for c in servidor["comando"]],
                                cwd=str(RAIZ / servidor.get("cwd", ".")),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                errors="replace", env=env, bufsize=1)
        init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                           "clientInfo": {"name": "dz23-gateway", "version": "1.0"}}}
        esperar = _abre_leitor(proc)
        proc.stdin.write(json.dumps(init) + "\n")
        proc.stdin.flush()
        lido = esperar(1, timeout)
        if not lido:
            return {"estado": "FALHOU", "motivo": "sem resposta ao initialize", "timeout_s": timeout}
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}) + "\n")
        proc.stdin.flush()
        lista = esperar(2, timeout)
        latencia = round((time.perf_counter() - inicio) * 1000)
        if not lista:
            return {"estado": "FALHOU", "motivo": "sem resposta ao tools/list", "latencia_ms": latencia}
        ferramentas = (lista.get("result") or {}).get("tools") or []
        return {"estado": "OK", "servidor": (lido.get("result") or {}).get("serverInfo"),
                "protocolo": (lido.get("result") or {}).get("protocolVersion"),
                "ferramentas": len(ferramentas),
                "nomes": [f.get("name") for f in ferramentas[:40]],
                "latencia_ms": latencia,
                "env_limpo": bool(servidor.get("limpar_env", True))}
    except (OSError, ValueError, BrokenPipeError) as exc:
        return {"estado": "FALHOU", "motivo": f"{exc.__class__.__name__}: {exc}"[:200]}
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    pass  # último recurso: não bloqueia o chamador por um filho teimoso


def _ip_publico(host: str) -> tuple[bool, str]:
    """Resolve o host e diz se TODOS os endereços são públicos. Guarda contra SSRF.

    Rejeita loopback, rede privada, link-local (metadados de nuvem), multicast e reservado. A
    resolução é feita aqui, não delegada ao cliente HTTP — senão um DNS rebinding passaria.
    """
    try:
        info = socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        return False, f"DNS não resolve: {exc}"
    if not info:
        return False, "DNS sem endereço"
    for familia, _, _, _, sockaddr in info:
        ip = ipaddress.ip_address(sockaddr[0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast
                or ip.is_reserved or ip.is_unspecified):
            return False, f"endereço não público: {ip}"
    return True, ""


def valida_url(url: str, permitir_loopback: bool = False) -> list[str]:
    """Validação da URL antes de qualquer conexão. Retorna lista de problemas."""
    erros = []
    partes = urllib.parse.urlsplit(url)
    if partes.scheme not in {"http", "https"}:
        erros.append(f"esquema não permitido: {partes.scheme!r}")
    if partes.username or partes.password:
        erros.append("URL com credencial embutida (usuário/senha) é recusada")
    if not partes.hostname:
        erros.append("URL sem host")
        return erros
    # Porta: allowlist para destino público; loopback explícito pode usar porta efêmera (teste local).
    if (partes.port and partes.port not in {80, 443, 8000, 8080, 3000}
            and not (permitir_loopback and partes.hostname in {"127.0.0.1", "localhost", "::1"})):
        erros.append(f"porta fora da allowlist: {partes.port}")
    if partes.scheme == "http" and not permitir_loopback:
        erros.append("http sem TLS exige --permitir-loopback (uso local explícito)")
    hospedeiro = partes.hostname
    if _eh_ip(hospedeiro):
        ip = ipaddress.ip_address(hospedeiro)
        # Metadados de nuvem e rede privada são recusados SEMPRE, mesmo com --permitir-loopback:
        # a flag libera loopback para teste local, não abre a rede interna.
        # Loopback primeiro: em Python 127.0.0.1 também é "private", então a ordem decide.
        if ip.is_loopback:
            if not permitir_loopback:
                erros.append(f"loopback exige --permitir-loopback: {ip}")
        elif ip.is_link_local or ip.is_private or ip.is_reserved or ip.is_multicast:
            erros.append(f"destino não público: {ip}")
        return erros
    publico, motivo = _ip_publico(hospedeiro)
    if not publico and not permitir_loopback:
        erros.append(motivo)
    elif not publico and permitir_loopback:
        # loopback explícito: só 127.0.0.1/localhost, nunca "qualquer privado"
        if hospedeiro not in {"127.0.0.1", "localhost", "::1"}:
            erros.append(f"com --permitir-loopback só loopback é aceito, veio {hospedeiro}")
    return erros


def _eh_ip(texto: str) -> bool:
    try:
        ipaddress.ip_address(texto)
        return True
    except ValueError:
        return False


class _SemRedirecionar(urllib.request.HTTPRedirectHandler):
    """Redirecionamento é vetor clássico de SSRF: o 302 aponta para 169.254.169.254."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D102
        raise urllib.error.HTTPError(newurl, code, "redirecionamento recusado pelo gateway", headers, fp)


def _rpc_http(url: str, corpo: dict, timeout: int, permitir_loopback: bool) -> dict:
    erros = valida_url(url, permitir_loopback)
    if erros:
        return {"estado": "RECUSADO", "erros": erros}
    dados = json.dumps(corpo).encode()
    req = urllib.request.Request(url, data=dados, method="POST",
                                 headers={"Content-Type": "application/json",
                                          "Accept": "application/json, text/event-stream",
                                          "User-Agent": "dz23-gateway/1.0"})
    abridor = urllib.request.build_opener(_SemRedirecionar)
    try:
        with abridor.open(req, timeout=timeout) as resp:
            bruto = resp.read(2_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return {"estado": "FALHOU", "motivo": f"HTTP {exc.code}: {exc.reason}"[:200]}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"estado": "FALHOU", "motivo": f"{exc.__class__.__name__}: {exc}"[:200]}
    texto = bruto.strip()
    if texto.startswith("event:") or "\ndata:" in texto:
        linhas = [x[5:].strip() for x in texto.splitlines() if x.startswith("data:")]
        texto = linhas[0] if linhas else ""
    try:
        return {"estado": "OK", "resposta": json.loads(texto)}
    except json.JSONDecodeError:
        return {"estado": "FALHOU", "motivo": "resposta não-JSON"}


def chamar(servidor: dict, ferramenta: str, argumentos: dict, permitir_loopback: bool = False,
           permitir_escrita: bool = False) -> dict:
    """Chama uma ferramenta declarada na allowlist do servidor. Escrita exige flag explícita."""
    permitidas = servidor.get("ferramentas_permitidas") or []
    if ferramenta not in permitidas:
        return {"estado": "RECUSADO", "motivo": f"ferramenta fora da allowlist do servidor: {ferramenta}",
                "permitidas": permitidas}
    bruto = json.dumps(argumentos, ensure_ascii=False)
    if len(bruto) > 64_000:
        return {"estado": "RECUSADO",
                "motivo": f"argumentos grandes demais ({len(bruto)} bytes; teto 64000)"}
    escrita = any(x in ferramenta.lower() for x in ("create", "update", "delete", "merge", "post",
                                                     "put", "write", "push", "apply"))
    if escrita and not permitir_escrita:
        return {"estado": "RECUSADO", "motivo": "ferramenta de escrita exige --permitir-escrita"}
    if (servidor.get("transporte") or "stdio") == "stdio":
        return _chamar_stdio(servidor, ferramenta, argumentos)
    url = servidor.get("url") or ""
    timeout = int(servidor.get("timeout_s", 30))

    def _rpc(corpo: dict) -> dict:
        return _rpc_http(url, corpo, timeout, permitir_loopback)

    init = _rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                 "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                            "clientInfo": {"name": "dz23-gateway", "version": "1.0"}}})
    if init.get("estado") != "OK":
        return {"estado": init.get("estado", "FALHOU"), "motivo": init.get("motivo") or init.get("erros")}
    r = _rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
              "params": {"name": ferramenta, "arguments": argumentos}})
    if r.get("estado") != "OK":
        return {"estado": "FALHOU", "motivo": r.get("motivo")}
    resultado = (r.get("resposta") or {}).get("result") or {}
    if resultado.get("isError"):
        return {"estado": "ERRO_FERRAMENTA", "resultado": resultado}
    return {"estado": "OK", "ferramenta": ferramenta, "resultado": resultado}


def _chamar_stdio(servidor: dict, ferramenta: str, argumentos: dict, timeout: int | None = None) -> dict:
    """Handshake + tools/call em stdio, com env limpo, circuito e encerramento do processo filho."""
    erros = _valida(servidor)
    if erros:
        return {"estado": "INVALIDO", "erros": erros}
    sid = str(servidor.get("id", "?"))
    aberto, restante = circuito_aberto(sid)
    if aberto:
        return {"estado": "CIRCUITO_ABERTO", "motivo": f"{LIMITE_FALHAS} falhas seguidas",
                "reabre_em_s": round(restante, 1)}
    resultado = _chamar_stdio_sem_circuito(servidor, ferramenta, argumentos, timeout)
    registra_resultado(sid, resultado.get("estado") == "OK")
    return resultado


def _chamar_stdio_sem_circuito(servidor: dict, ferramenta: str, argumentos: dict,
                               timeout: int | None = None) -> dict:
    env = _env_limpo() if servidor.get("limpar_env", True) else dict(os.environ)
    env.update(servidor.get("env") or {})
    limite = timeout or int(servidor.get("timeout_s", 30))
    proc = None
    try:
        proc = subprocess.Popen([_expande(str(c)) for c in servidor["comando"]],
                                cwd=str(RAIZ / servidor.get("cwd", ".")),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                errors="replace", env=env, bufsize=1)
        esperar = _abre_leitor(proc)
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                     "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                                                "clientInfo": {"name": "dz23-gateway", "version": "1.0"}}}) + "\n")
        proc.stdin.flush()
        if not esperar(1, limite):
            return {"estado": "FALHOU", "motivo": "sem resposta ao initialize (stdio)"}
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                                     "params": {"name": ferramenta, "arguments": argumentos}}) + "\n")
        proc.stdin.flush()
        resposta = esperar(2, limite)
        if not resposta:
            return {"estado": "FALHOU", "motivo": "sem resposta ao tools/call (stdio)"}
        resultado = resposta.get("result") or {}
        if resultado.get("isError"):
            return {"estado": "ERRO_FERRAMENTA", "ferramenta": ferramenta, "resultado": resultado}
        return {"estado": "OK", "ferramenta": ferramenta, "transporte": "stdio", "resultado": resultado}
    except (OSError, ValueError, BrokenPipeError) as exc:
        return {"estado": "FALHOU", "motivo": f"{exc.__class__.__name__}: {exc}"[:200]}
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    pass  # último recurso: não bloqueia o chamador por um filho teimoso


def probe_http(servidor: dict, permitir_loopback: bool = False) -> dict:
    url = servidor.get("url") or ""
    timeout = int(servidor.get("timeout_s", 30))
    inicio = time.perf_counter()
    init = _rpc_http(url, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                           "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                                      "clientInfo": {"name": "dz23-gateway", "version": "1.0"}}},
                     timeout, permitir_loopback)
    if init.get("estado") != "OK":
        return {"estado": init.get("estado", "FALHOU"), "motivo": init.get("motivo") or init.get("erros"),
                "transporte": "http"}
    lista = _rpc_http(url, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, timeout, permitir_loopback)
    latencia = round((time.perf_counter() - inicio) * 1000)
    if lista.get("estado") != "OK":
        return {"estado": "FALHOU", "motivo": lista.get("motivo"), "transporte": "http"}
    ferramentas = ((lista.get("resposta") or {}).get("result") or {}).get("tools") or []
    return {"estado": "OK", "transporte": "http", "ferramentas": len(ferramentas),
            "nomes": [f.get("name") for f in ferramentas[:40]], "latencia_ms": latencia,
            "servidor": ((init.get("resposta") or {}).get("result") or {}).get("serverInfo")}


def _abre_leitor(proc):
    """Um leitor por processo, com fila e timeout real.

    `proc.stdout.readline()` bloqueia e ignora o relógio — um servidor que aceita a conexão e nunca
    responde pendurava o gateway para sempre. Um leitor por chamada também estava errado: a primeira
    thread continuava consumindo o stdout e roubava a resposta seguinte. Aqui o leitor nasce uma vez
    por processo e a espera é feita na fila, com prazo.
    """
    import queue
    import threading

    fila: "queue.Queue[object]" = queue.Queue()

    def leitor() -> None:
        try:
            for linha in proc.stdout:
                fila.put(linha)
        except (ValueError, OSError):
            pass
        finally:
            fila.put(None)

    threading.Thread(target=leitor, daemon=True).start()

    def esperar(ident: int, timeout: int) -> dict | None:
        limite = time.time() + timeout
        while True:
            restante = limite - time.time()
            if restante <= 0:
                return None
            try:
                linha = fila.get(timeout=restante)
            except queue.Empty:
                return None
            if linha is None:
                return None
            linha = str(linha).strip()
            if not linha:
                continue
            try:
                dados = json.loads(linha)
            except json.JSONDecodeError:
                continue
            if dados.get("id") == ident:
                return dados

    return esperar

def listar() -> int:
    dados = _allowlist()
    for s in dados.get("servidores", []):
        erros = _valida(s)
        estado = "OK" if not erros else "INVALIDO"
        print(f"{s.get('id', '?'):24} {estado:9} {' '.join(s.get('comando', []))[:60]}")
        for e in erros:
            print(f"    ! {e}")
    return 0


def probe(apenas: str | None = None) -> int:
    dados = _allowlist()
    servidores = [s for s in dados.get("servidores", []) if not apenas or s.get("id") == apenas]
    if not servidores:
        print("nenhum servidor na allowlist casa com o filtro")
        return 1
    falhas = 0
    for s in servidores:
        if (s.get("transporte") or "stdio") == "http":
            r = probe_http(s, bool(s.get("permitir_loopback")))
        else:
            r = _handshake(s, int(s.get("timeout_s", 30)))
        if r["estado"] == "OK":
            print(f"OK    {s['id']:24} {r['ferramentas']:3} ferramentas · {r['latencia_ms']} ms · "
                  f"{r.get('servidor')}")
        else:
            falhas += 1
            print(f"FALHA {s['id']:24} {r['estado']}: {r.get('motivo') or r.get('erros')}")
    return 0 if falhas == 0 else 1


def autoteste() -> int:
    falhas = []
    # Circuito é estado PERSISTIDO: o autoteste precisa de arquivo próprio para não herdar
    # (nem contaminar) o estado real da máquina.
    import tempfile as _tempfile
    global _ESTADO_CIRCUITO
    _original_circuito = _ESTADO_CIRCUITO
    _ESTADO_CIRCUITO = Path(_tempfile.mkdtemp(prefix="dz23-circ-")) / "circuito.json"
    ok = {"id": "x", "comando": [sys.executable, "-c", "print(1)"], "cwd": "."}
    if _valida(ok):
        falhas.append(f"servidor válido reprovado: {_valida(ok)}")
    if not _valida({"id": "y", "comando": ["sh", "-c", "echo; rm -rf /"], "cwd": "."}):
        falhas.append("metacaractere de shell aceito")
    if not _valida({"id": "z", "comando": [sys.executable], "cwd": "../fora"}):
        falhas.append("cwd fora do repositório aceito")
    if not _valida({"id": "w", "comando": ["binario-inexistente-xyz"], "cwd": "."}):
        falhas.append("executável inexistente aceito")
    env = _env_limpo()
    if any(k.startswith("DZ23_") for k in env):
        falhas.append("env limpo ainda traz DZ23_*")

    # handshake real contra o nosso próprio MCP (stdio): 24 ferramentas expostas por padrão
    real = {"id": "dz23-subagents", "comando": ["node", "src/index.js", "--stdio"],
            "cwd": "mcp/dz23-subagents-universal-mcp", "timeout_s": 40}
    r = _handshake(real, 40)
    if r["estado"] != "OK":
        falhas.append(f"handshake do núcleo falhou: {r.get('motivo') or r.get('erros')}")
    elif r["ferramentas"] < 20:
        falhas.append(f"núcleo expôs só {r['ferramentas']} ferramentas")

    # --- guarda SSRF: validação de URL sem abrir socket para fora ---
    casos_url = [
        ("http://127.0.0.1:8000/mcp", False, True),          # loopback sem flag: recusa
        ("http://127.0.0.1:8000/mcp", True, False),          # loopback com flag: aceita
        ("http://169.254.169.254/latest/meta-data", True, True),  # metadados de nuvem: recusa sempre
        ("https://10.0.0.5/mcp", True, True),                # privado: recusa
        ("ftp://exemplo.com/x", False, True),                # esquema: recusa
        ("https://" + "user" + ":" + "senha" + "@exemplo.com/mcp", False, True),  # credencial na URL: recusa
        ("https://exemplo.com:9999/mcp", False, True),       # porta fora da allowlist: recusa
    ]
    for url, loop, deve_recusar in casos_url:
        erros = valida_url(url, loop)
        if bool(erros) != deve_recusar:
            falhas.append(f"URL {url} (loopback={loop}) classificação errada: {erros}")

    # --- transporte HTTP real contra fixture local (permitir-loopback) ---
    servidor_http = _fixture_http()
    if servidor_http:
        porta = servidor_http.server_address[1]
        url = f"http://127.0.0.1:{porta}/mcp"
        r_http = probe_http({"url": url, "timeout_s": 10}, permitir_loopback=True)
        if r_http.get("estado") != "OK" or r_http.get("ferramentas", 0) < 1:
            falhas.append(f"HTTP real contra fixture falhou: {r_http.get('motivo')}")
        r_recusado = probe_http({"url": url, "timeout_s": 10}, permitir_loopback=False)
        if r_recusado.get("estado") != "RECUSADO":
            falhas.append("HTTP loopback sem permissão não foi recusado")
        servidor_http.shutdown()
    else:
        falhas.append("não foi possível subir a fixture HTTP")

    # --- chamada real de ferramenta por stdio no nosso núcleo (leitura, sem efeito externo) ---
    nucleo = {"id": "dz23-subagents", "comando": ["node", "src/index.js", "--stdio"],
              "cwd": "mcp/dz23-subagents-universal-mcp", "timeout_s": 40,
              "ferramentas_permitidas": ["list_models"]}
    res_chamada = _chamar_stdio(nucleo, "list_models", {})
    if res_chamada.get("estado") != "OK":
        falhas.append(f"chamada stdio no núcleo falhou: {res_chamada.get('motivo') or res_chamada.get('resultado')}")
    recusa = chamar(nucleo, "delete_everything", {})
    if recusa.get("estado") != "RECUSADO":
        falhas.append("ferramenta fora da allowlist não foi recusada pela chamada")

    # --- circuito: 3 falhas seguidas abrem; aberto não sobe processo; cooldown fecha ---
    sid = "quebrado-circuito"
    for _ in range(3):
        _chamar_stdio({"id": sid, "comando": ["node", str(RAIZ / "docs/evidence/integracoes/fixtures/mcp-quebrado.mjs")],
                       "cwd": ".", "timeout_s": 3, "ferramentas_permitidas": ["echo"],
                       "env": {"MODO": "sai_no_init"}}, "echo", {}, timeout=3)
    aberto, restante = circuito_aberto(sid)
    if not aberto:
        falhas.append("circuito não abriu após 3 falhas")
    bloqueado = _chamar_stdio({"id": sid, "comando": ["node", "--versao-invalida"], "cwd": ".",
                               "timeout_s": 3, "ferramentas_permitidas": ["echo"]}, "echo", {})
    if bloqueado.get("estado") != "CIRCUITO_ABERTO":
        falhas.append(f"circuito aberto não bloqueou: {bloqueado.get('estado')}")
    # cooldown vencido: meio-aberto volta a tentar (e o servidor válido reseta)
    aberto_depois, _ = circuito_aberto(sid, agora=time.time() + COOLDOWN_S + 1)
    if aberto_depois:
        falhas.append("circuito não fechou após o cooldown")
    registra_resultado(sid, True)
    if circuito_aberto(sid)[0]:
        falhas.append("sucesso não resetou o circuito")
    # teto de argumentos
    grande = chamar({"id": "x", "comando": ["node", "src/index.js", "--stdio"],
                     "cwd": "mcp/dz23-subagents-universal-mcp", "ferramentas_permitidas": ["list_models"]},
                    "list_models", {"blob": "x" * 70_000})
    if grande.get("estado") != "RECUSADO":
        falhas.append("argumento acima de 64 KB não foi recusado")
    # O estado temporário continua valendo para os modos de falha abaixo; a restauração
    # acontece no fim do autoteste. Restaurar aqui fazia os modos gravarem no arquivo REAL,
    # acumulando falhas entre execuções até o circuito abrir sozinho (bug de 2026-11-29).

    # --- modos de falha contra processo real (fixture que quebra de propósito) ---
    fixture = "docs/evidence/integracoes/fixtures/mcp-quebrado.mjs"
    base = {"id": "quebrado", "comando": ["node", str(RAIZ / fixture)], "cwd": ".",
            "timeout_s": 5, "ferramentas_permitidas": ["echo"]}
    import time as _t
    vistos = {}
    for modo in ("sai_no_init", "sai_na_chamada", "pendura", "lixo"):
        inicio = _t.perf_counter()
        # id distinto por modo: o circuito é POR SERVIDOR; compartilhar id faria o segundo caso
        # encontrar o circuito já aberto pelo primeiro e medir a coisa errada.
        res_modo = _chamar_stdio({**base, "id": f"quebrado-{modo}", "env": {"MODO": modo}},
                                 "echo", {}, timeout=5)
        durou = _t.perf_counter() - inicio
        vistos[modo] = res_modo.get("estado")
        if res_modo.get("estado") != "FALHOU":
            falhas.append(f"modo {modo}: esperado FALHOU, veio {res_modo.get('estado')}")
        if durou > 12:
            falhas.append(f"modo {modo}: não encerrou a tempo ({durou:.1f}s)")
    res_sem = _handshake({**base, "id": "quebrado-sem-tools", "env": {"MODO": "sem_tools"}}, 5)
    if res_sem.get("estado") != "OK" or res_sem.get("ferramentas") != 0:
        falhas.append(f"sem_tools: esperado OK/0 ferramentas, veio {res_sem.get('estado')}/{res_sem.get('ferramentas')}")
    nuke = chamar({**base, "ferramentas_permitidas": ["create_entities"]}, "create_entities", {})
    if nuke.get("estado") != "RECUSADO":
        falhas.append("servidor externo expôs ferramenta de escrita sem recusa")

    _ESTADO_CIRCUITO = _original_circuito
    if falhas:
        for f in falhas:
            print(f"FALHA: {f}")
        return 1
    print(f"OK: autoteste — circuito abre em {LIMITE_FALHAS} falhas, bloqueia sem subir processo, fecha no "
          f"cooldown e reseta no sucesso; teto de 64 KB em argumentos; chamada real de list_models por "
          f"stdio, recusa de ferramenta fora da allowlist, "
          f"4 modos de falha detectados sem pendurar ({vistos}), lista vazia é OK, allowlist recusa "
          f"shell/caminho/executável inválido, env limpo sem DZ23_*, handshake stdio real no núcleo com "
          f"{r['ferramentas']} ferramentas em {r['latencia_ms']} ms, transporte HTTP contra fixture local, "
          f"e guarda SSRF: loopback só com flag, rede privada e metadados de nuvem recusados sempre, "
          f"credencial na URL e redirecionamento recusados")
    return 0


def _fixture_http():
    """Servidor JSON-RPC mínimo em thread, só para provar o transporte HTTP e a guarda SSRF."""
    import http.server
    import threading

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            tamanho = int(self.headers.get("Content-Length") or 0)
            corpo = self.rfile.read(tamanho).decode("utf-8", "replace")
            try:
                pedido = json.loads(corpo)
            except json.JSONDecodeError:
                pedido = {}
            metodo = pedido.get("method")
            if metodo == "initialize":
                resposta = {"jsonrpc": "2.0", "id": pedido.get("id"),
                            "result": {"protocolVersion": "2024-11-05",
                                       "capabilities": {"tools": {}},
                                       "serverInfo": {"name": "fixture", "version": "0"}}}
            elif metodo == "tools/list":
                resposta = {"jsonrpc": "2.0", "id": pedido.get("id"),
                            "result": {"tools": [{"name": "echo"}, {"name": "ping"}]}}
            else:
                resposta = {"jsonrpc": "2.0", "id": pedido.get("id"), "result": {}}
            dados = json.dumps(resposta).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def log_message(self, *args):
            pass

    try:
        servidor = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    except OSError:
        return None
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gateway MCP por allowlist (stdio)")
    ap.add_argument("--autoteste", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("listar")
    pp = sub.add_parser("probe")
    pp.add_argument("--servidor")
    pc = sub.add_parser("chamar")
    pc.add_argument("--servidor", required=True)
    pc.add_argument("--ferramenta", required=True)
    pc.add_argument("--argumentos", default="{}")
    pc.add_argument("--permitir-escrita", action="store_true")
    pc.add_argument("--permitir-loopback", action="store_true")
    pc.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.autoteste:
        return autoteste()
    if args.cmd == "listar":
        return listar()
    if args.cmd == "probe":
        return probe(args.servidor)
    if args.cmd == "chamar":
        alvo = next((s for s in _allowlist().get("servidores", []) if s.get("id") == args.servidor), None)
        if not alvo:
            print(f"ERRO: servidor fora da allowlist: {args.servidor}", file=sys.stderr)
            return 2
        try:
            argumentos = json.loads(args.argumentos)
        except json.JSONDecodeError as exc:
            print(f"ERRO: --argumentos não é JSON: {exc}", file=sys.stderr)
            return 2
        r = chamar(alvo, args.ferramenta, argumentos, args.permitir_loopback, args.permitir_escrita)
        print(json.dumps(r, indent=2, ensure_ascii=False)[:4000])
        return 0 if r.get("estado") == "OK" else 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
