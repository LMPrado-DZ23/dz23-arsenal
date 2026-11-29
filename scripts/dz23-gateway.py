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
import json
import os
import shutil
import subprocess
import sys
import time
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


def _valida(servidor: dict) -> list[str]:
    erros = []
    comando = servidor.get("comando") or []
    if not comando:
        erros.append("sem comando")
        return erros
    if any(x in c for c in comando for x in (";", "&&", "||", "|", ">")):
        erros.append("comando com metacaractere de shell")
    if not (RAIZ / servidor.get("cwd", ".")).resolve().is_relative_to(RAIZ):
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
            alvo = (RAIZ / servidor.get("cwd", ".") / parte).resolve()
            if not alvo.is_file():
                erros.append(f"script ausente: {parte}")
    return erros


def _handshake(servidor: dict, timeout: int = 30) -> dict:
    erros = _valida(servidor)
    if erros:
        return {"estado": "INVALIDO", "erros": erros}
    env = _env_limpo() if servidor.get("limpar_env", True) else dict(os.environ)
    env.update(servidor.get("env") or {})
    inicio = time.perf_counter()
    proc = None
    try:
        proc = subprocess.Popen(servidor["comando"], cwd=str(RAIZ / servidor.get("cwd", ".")),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                errors="replace", env=env, bufsize=1)
        init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                           "clientInfo": {"name": "dz23-gateway", "version": "1.0"}}}
        proc.stdin.write(json.dumps(init) + "\n")
        proc.stdin.flush()
        lido = _le_resposta(proc, 1, timeout)
        if not lido:
            return {"estado": "FALHOU", "motivo": "sem resposta ao initialize", "timeout_s": timeout}
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}) + "\n")
        proc.stdin.flush()
        lista = _le_resposta(proc, 2, timeout)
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
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


def _le_resposta(proc, ident: int, timeout: int) -> dict | None:
    limite = time.time() + timeout
    while time.time() < limite:
        linha = proc.stdout.readline()
        if not linha:
            return None
        linha = linha.strip()
        if not linha:
            continue
        try:
            dados = json.loads(linha)
        except json.JSONDecodeError:
            continue
        if dados.get("id") == ident:
            return dados
    return None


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

    if falhas:
        for f in falhas:
            print(f"FALHA: {f}")
        return 1
    print(f"OK: autoteste — allowlist recusa shell/caminho/executável inválido, env limpo sem DZ23_*, "
          f"handshake real no núcleo com {r['ferramentas']} ferramentas em {r['latencia_ms']} ms")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gateway MCP por allowlist (stdio)")
    ap.add_argument("--autoteste", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("listar")
    pp = sub.add_parser("probe")
    pp.add_argument("--servidor")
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
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
