#!/usr/bin/env python3
"""roda-gate.py -- executa o quality gate, grava evidência e atualiza o estado derivado.

O problema que este arquivo resolve: o gate é executado, mas quem grava o baseline era um script
descartável; o relatório e o `EXECUTION-STATE` eram regenerados "na mão" depois. Enquanto isso, a
regra C03 compara relatório × baseline × `.gate-contagem` — e ficava uma corrida em que o relatório
sempre descrevia a execução anterior, reprovando o gate seguinte por um motivo que não era o gate.

Agora é um comando só, versionado:

    python scripts/roda-gate.py [--skip-consistencia]

Ele faz, nesta ordem: roda `scripts/quality-gate.py`, grava `docs/evidence/gate-<UTC>.log` e `.json`
(commit, comando, ambiente, contagem, exit, sha256 do log), atualiza `baseline.gate` no estado,
regenera `docs/CERTIFICATION-REPORT.md` e `docs/EXECUTION-STATE.md`.

Exit igual ao do gate (0 = tudo passou), para poder encadear em CI/terminal.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESTADO = RAIZ / "docs" / "execution-state.json"
EVIDENCIA = RAIZ / "docs" / "evidence"


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=str(RAIZ), capture_output=True, text=True,
                              encoding="utf-8", errors="replace").stdout.strip()
    except OSError:
        return ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="executa o quality gate e grava evidência + estado")
    ap.add_argument("--skip-regenerar", action="store_true", help="não regenera relatório/estado")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    EVIDENCIA.mkdir(parents=True, exist_ok=True)
    inicio = datetime.now(timezone.utc)
    marca = inicio.strftime("%Y%m%dT%H%M%SZ")
    log = EVIDENCIA / f"gate-{marca}.log"
    meta = EVIDENCIA / f"gate-{marca}.json"
    comando = [sys.executable, "scripts/quality-gate.py"]

    arvore_suja = bool(_git("status", "--porcelain"))
    commit = _git("rev-parse", "HEAD")
    t0 = datetime.now(timezone.utc)
    p = subprocess.run(comando, cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    duracao = round((datetime.now(timezone.utc) - t0).total_seconds(), 1)
    texto = (p.stdout or "") + (("\n" + p.stderr) if p.stderr else "")
    log.write_text(texto, encoding="utf-8")

    linhas = [x for x in texto.splitlines() if "checks passaram" in x]
    partido = linhas[-1].split() if linhas else []
    passaram = int(partido[0].split("/")[0]) if partido and "/" in partido[0] else 0
    total = int(partido[0].split("/")[1]) if partido and "/" in partido[0] else 0

    dados = {
        "schema": 1,
        "log": str(log.relative_to(RAIZ)).replace("\\", "/"),
        "sha256": hashlib.sha256(log.read_bytes()).hexdigest(),
        "executado_em_utc": inicio.isoformat(timespec="seconds"),
        "commit": commit,
        "arvore_suja": arvore_suja,
        # Comando portátil: o caminho do interpretador é da máquina, não da evidência pública.
        "comando": "python scripts/quality-gate.py",
        "ambiente": f"{platform.system()} {platform.release()} · Python {platform.python_version()}",
        "passaram": passaram,
        "checks": total,
        "exit_code": p.returncode,
        "duracao_s": duracao,
    }
    meta.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    estado.setdefault("baseline", {})["gate"] = dados
    ESTADO.write_text(json.dumps(estado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if not args.skip_regenerar:
        for script in ("gera-relatorio-certificacao.py", "gera-estado.py", "dz23-evidence.py"):
            extra = ["gerar"] if script == "dz23-evidence.py" else []
            r = subprocess.run([sys.executable, f"scripts/{script}", *extra], cwd=str(RAIZ),
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode != 0:
                print(f"AVISO: {script} saiu {r.returncode}", file=sys.stderr)

    print(json.dumps(dados, indent=2, ensure_ascii=False))
    return p.returncode


if __name__ == "__main__":
    raise SystemExit(main())
