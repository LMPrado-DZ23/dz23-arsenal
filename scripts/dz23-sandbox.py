#!/usr/bin/env python3
"""dz23-sandbox.py -- execução isolada em container, com fronteira medida (GOAL V3.1 §7).

O que este módulo **prova** e o que ele **não prova**:

- prova: o comando roda sem rede, com raiz somente leitura, usuário sem privilégio, limite de memória,
  limite de CPU, `no-new-privileges`, sem socket do Docker e sem acesso a caminhos do host fora do
  diretório montado explicitamente;
- **não** prova fronteira de segurança absoluta. Container compartilha kernel: é isolamento de
  processo/namespace, não VM. Quem precisa de fronteira forte usa máquina separada.

Regra de desenho: nada de host montado por padrão. O diretório de trabalho é opcional, montado
`ro` e restrito a um caminho que o chamador informa; socket do Docker nunca é montado.

Uso:
    python scripts/dz23-sandbox.py run --comando "python -c 'print(1)'" [--json]
    python scripts/dz23-sandbox.py --autoteste

Exit: 0 = comando rodou como esperado · 1 = violação/falha · 2 = uso ou ambiente inválido.
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

IMAGENS_PERMITIDAS = {
    "python:3.12-slim",
    "python:3.11-slim",
    "alpine:3.20",
    "ubuntu:24.04",
    "node:22-slim",
}
ROTULO = "dz23.sandbox"
PROIBIDOS = ("/var/run/docker.sock", "/run/docker.sock", "C:\\\\.", "/dev", "/proc/sys")


def _docker(*args: str, timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", *args], capture_output=True, text=True, timeout=timeout,
                          encoding="utf-8", errors="replace")


def docker_disponivel() -> tuple[bool, str]:
    if not shutil.which("docker"):
        return False, "CLI do docker ausente"
    try:
        r = _docker("info", "--format", "{{.ServerVersion}}", timeout=20)
    except (subprocess.TimeoutExpired, OSError) as exc:
        return False, f"engine não respondeu: {exc.__class__.__name__}"
    if r.returncode != 0 or not r.stdout.strip():
        return False, "engine do docker não responde (iniciar serviço/Docker Desktop)"
    return True, r.stdout.strip()


def monta_comando(imagem: str, comando: str, memoria: str, cpus: str, workdir: Path | None,
                  rede: str, pids: int) -> list[str]:
    """Monta o argv do docker. Toda restrição é explícita: nada depende de default da imagem."""
    if imagem not in IMAGENS_PERMITIDAS:
        raise ValueError(f"imagem fora da allowlist: {imagem}")
    if rede not in {"none", "host"}:
        raise ValueError("rede deve ser 'none' (padrão) ou 'host' (explícito)")
    args = [
        "run", "--rm",
        "--name", f"{ROTULO}-{uuid.uuid4().hex[:12]}",
        "--label", f"{ROTULO}=1",
        "--network", "none" if rede == "none" else "host",
        "--memory", memoria, "--memory-swap", memoria,
        "--cpus", cpus, "--pids-limit", str(pids),
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m",
        "--user", "65534:65534",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges:true",
        "--workdir", "/tmp",
    ]
    if workdir is not None:
        args += ["-v", f"{workdir}:/entrada:ro"]
    args += [imagem, "sh", "-c", comando]
    return args


def valida_workdir(workdir: str | None) -> Path | None:
    if not workdir:
        return None
    p = Path(workdir).resolve()
    texto = str(p)
    if any(x in texto for x in PROIBIDOS):
        raise ValueError(f"caminho proibido para montagem: {texto}")
    if not p.is_dir():
        raise ValueError(f"diretório inexistente: {texto}")
    casa = Path.home().resolve()
    sensiveis = {".ssh", ".aws", ".gnupg", ".docker", ".claude", ".codex", ".agents", ".dsh", ".config"}
    partes = {x.lower() for x in p.parts}
    # O home INTEIRO entrega tudo de uma vez; diretório de credenciais entrega token de um serviço.
    # Montar um projeto/temporário específico é permitido — a montagem é somente leitura.
    if p == casa:
        raise ValueError("recusado montar o home inteiro; use um diretório específico")
    if partes & sensiveis:
        raise ValueError(f"recusado montar diretório de credenciais: {sorted(partes & sensiveis)}")
    return p


def run(imagem: str, comando: str, memoria: str = "256m", cpus: str = "1", timeout: int = 60,
        workdir: str | None = None, rede: str = "none", pids: int = 64) -> dict:
    ok, motivo = docker_disponivel()
    inicio = datetime.now(timezone.utc)
    if not ok:
        return {"estado": "BLOCKED", "motivo": motivo, "executou": False}
    try:
        args = monta_comando(imagem, comando, memoria, cpus, valida_workdir(workdir), rede, pids)
    except ValueError as exc:
        return {"estado": "INVALIDO", "motivo": str(exc), "executou": False}
    try:
        r = _docker(*args, timeout=timeout)
        duracao = (datetime.now(timezone.utc) - inicio).total_seconds()
        return {"estado": "OK" if r.returncode == 0 else "FALHOU", "exit_code": r.returncode,
                "stdout": (r.stdout or "")[-2000:], "stderr": (r.stderr or "")[-2000:],
                "duracao_s": round(duracao, 2), "executou": True, "imagem": imagem,
                "rede": rede, "argv": args}
    except subprocess.TimeoutExpired:
        _limpa_orfao()
        return {"estado": "TIMEOUT", "motivo": f"excedeu {timeout}s", "executou": True,
                "duracao_s": timeout, "imagem": imagem}
    except OSError as exc:
        return {"estado": "FALHA_AMBIENTE", "motivo": str(exc)[:200], "executou": False}


def _limpa_orfao() -> int:
    """Remove containers com o nosso rótulo que sobraram de um timeout. Retorna quantos removeu."""
    try:
        r = _docker("ps", "-aq", "--filter", f"label={ROTULO}=1", timeout=30)
    except (subprocess.TimeoutExpired, OSError):
        return 0
    ids = [x for x in (r.stdout or "").split() if x]
    for i in ids:
        _docker("rm", "-f", i, timeout=30)
    return len(ids)


def _violou(resultado: dict, padrao: str) -> bool:
    texto = (resultado.get("stdout", "") + resultado.get("stderr", "")).lower()
    return padrao in texto


def contrato() -> int:
    """Valida o argv e as recusas SEM Docker. Roda no gate de qualquer runner.

    A prova de contenção (rede negada, raiz ro, memória) exige Docker e é feita por `--autoteste`
    numa máquina com engine: ela é evidência de homologação, não um check de CI.
    """
    falhas = []
    args = monta_comando("python:3.12-slim", "echo ok", "256m", "1", None, "none", 64)
    juntos = " ".join(args)
    exigidos = ["--network none", "--read-only", "--cap-drop ALL", "no-new-privileges",
                "--user 65534:65534", "--memory 256m", "--pids-limit 64", "--rm"]
    for item in exigidos:
        if item not in juntos:
            falhas.append(f"argv sem {item!r}")
    if "docker.sock" in juntos:
        falhas.append("argv monta socket do docker")
    if "-v" in args and "/entrada" not in juntos:
        falhas.append("montagem sem caminho esperado")
    try:
        monta_comando("imagem:nao-listada", "echo", "256m", "1", None, "none", 64)
        falhas.append("imagem fora da allowlist foi aceita")
    except ValueError:
        pass
    for ruim in ("/var/run/docker.sock", "/run/docker.sock", str(pathlib_home())):
        try:
            valida_workdir(ruim)
            falhas.append(f"caminho proibido aceito: {ruim}")
        except ValueError:
            pass
    if falhas:
        for f in falhas:
            print(f"FALHA: {f}")
        return 1
    print("OK: contrato — rede none, raiz ro, usuário 65534, caps removidas, allowlist de imagem, "
          "socket do docker e home recusados (sem executar container)")
    return 0


def pathlib_home() -> Path:
    return Path.home()


def autoteste() -> int:
    ok, motivo = docker_disponivel()
    if not ok:
        print(f"BLOCKED: {motivo}")
        return 2
    imagem = "python:3.12-slim"
    casos = []

    # 1. rotina normal funciona
    r = run(imagem, "echo dentro && python -c 'print(6*7)'")
    casos.append(("executa comando", r["estado"] == "OK" and "42" in r.get("stdout", ""), r["estado"]))

    # 2. rede negada (DNS e TCP devem falhar)
    r = run(imagem, "python -c \"import socket;socket.create_connection(('1.1.1.1',53),2)\"")
    casos.append(("rede negada", r.get("exit_code", 1) != 0 and not _violou(r, "traceback: pass"), r["estado"]))

    # 3. raiz somente leitura: escrever em / deve falhar
    r = run(imagem, "touch /proibido")
    casos.append(("raiz somente leitura", r.get("exit_code", 0) != 0, r["estado"]))

    # 4. usuário sem privilégio
    r = run(imagem, "id -u")
    casos.append(("usuário não-root", r.get("stdout", "").strip() == "65534", r.get("stdout", "").strip()))

    # 5. caminho do host fora da montagem não existe
    tmp = Path(tempfile.mkdtemp(prefix="dz23-sbx-"))
    segredo = tmp / "segredo.txt"
    segredo.write_text("nao-deve-vazar", encoding="utf-8")
    os.chmod(segredo, 0o644)
    with tempfile.TemporaryDirectory(prefix="dz23-mont-") as mont:
        # O container roda como 65534: um diretório 0700 do usuário host é ilegível lá dentro.
        # Isso não é falha do sandbox, é permissão de montagem — o teste precisa deixar legível.
        os.chmod(mont, 0o755)
        arquivo = Path(mont) / "ok.txt"
        arquivo.write_text("visivel", encoding="utf-8")
        os.chmod(arquivo, 0o644)
        r = run(imagem, f"test -f {segredo.as_posix()} && echo LEAK || echo sem-acesso", workdir=mont)
        casos.append(("host fora da montagem inacessível", "sem-acesso" in r.get("stdout", ""), r["estado"]))
        r = run(imagem, "cat /entrada/ok.txt", workdir=mont)
        casos.append(("montagem somente leitura funciona", "visivel" in r.get("stdout", ""), r["estado"]))

    # 6. limite de memória mata alocação grande
    r = run(imagem, "python -c \"x=bytearray(400*1024*1024); print(len(x))\"", memoria="128m")
    casos.append(("limite de memória", r.get("exit_code", 0) != 0, r["estado"]))

    # 7. timeout encerra e limpa
    r = run(imagem, "sleep 60", timeout=3)
    orfaos = _limpa_orfao()
    casos.append(("timeout encerra", r["estado"] == "TIMEOUT", r["estado"]))
    casos.append(("limpeza sem órfão", orfaos == 0, f"orfaos={orfaos}"))

    # 8. socket do Docker não é montável
    try:
        valida_workdir("/var/run/docker.sock")
        casos.append(("socket do docker recusado", False, "aceitou"))
    except ValueError:
        casos.append(("socket do docker recusado", True, "recusou"))

    shutil.rmtree(tmp, ignore_errors=True)
    falhas = [c for c in casos if not c[1]]
    for nome, passou, detalhe in casos:
        print(f"  {'OK  ' if passou else 'FALHA'} {nome} :: {detalhe}")
    if falhas:
        print(f"FALHA autoteste: {len(falhas)} caso(s)")
        return 1
    print(f"OK autoteste: {len(casos)} casos — rede, raiz, usuário, memória, timeout, limpeza e montagem")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="execução isolada em container")
    ap.add_argument("--autoteste", action="store_true")
    ap.add_argument("--contrato", action="store_true",
                    help="valida o contrato do sandbox sem Docker (usado no gate)")
    ap.add_argument("--gate", action="store_true",
                    help="modo do quality gate: sem Docker é N/A explícito (não conta como aprovação)")
    sub = ap.add_subparsers(dest="cmd")
    pr = sub.add_parser("run")
    pr.add_argument("--comando", required=True)
    pr.add_argument("--imagem", default="python:3.12-slim")
    pr.add_argument("--memoria", default="256m")
    pr.add_argument("--cpus", default="1")
    pr.add_argument("--timeout", type=int, default=60)
    pr.add_argument("--workdir")
    pr.add_argument("--rede", default="none", choices=["none", "host"])
    pr.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.contrato:
        return contrato()
    if args.gate:
        ok, motivo = docker_disponivel()
        if not ok:
            print(f"N/A: sandbox exige Docker engine ({motivo}) — não conta como aprovação")
            return 0
        return autoteste()
    if args.autoteste:
        return autoteste()
    if args.cmd != "run":
        ap.print_help()
        return 2
    r = run(args.imagem, args.comando, args.memoria, args.cpus, args.timeout, args.workdir, args.rede)
    if args.json:
        r.pop("argv", None)
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(f"{r['estado']} · exit={r.get('exit_code', '-')} · {r.get('duracao_s', 0)}s")
        if r.get("stdout"):
            print(r["stdout"].strip()[:1000])
        if r.get("stderr"):
            print("stderr:", r["stderr"].strip()[:600])
        if r.get("motivo"):
            print("motivo:", r["motivo"])
    return 0 if r["estado"] == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
