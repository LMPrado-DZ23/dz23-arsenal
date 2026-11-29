#!/usr/bin/env python3
"""checa-orquestrador-unico.py -- prova que existe um dono só da orquestração.

O ADR-0001 decidiu reutilizar `mcp/dz23-subagents-universal-mcp` como núcleo e o §7 do Goal Master
proíbe orquestrador concorrente. Argumento não prova ausência: o que prova é varrer o repositório
procurando **definições** de motor de missão fora do pacote adotado.

Aqui a diferença é importante: `import {runDag}` e `runDag(...)` são uso legítimo; `export function
runDag` e `function missionStart` fora do pacote são o segundo dono que o §7 proíbe. O script só
reprova definição, não chamada.

`--autoteste` exercita o detector contra uma fixture que *tem* um motor concorrente e exige que ele
fique vermelho — verificador que nunca reprova não é verificador.

Uso:
    python scripts/checa-orquestrador-unico.py
    python scripts/checa-orquestrador-unico.py --autoteste
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DONO = "mcp/dz23-subagents-universal-mcp"

# Assinaturas de DEFINIÇÃO de motor próprio. Se aparecerem fora do dono, há segundo orquestrador.
ASSINATURAS = [
    (re.compile(r"^\s*export\s+(?:async\s+)?function\s+(runDag|missionStart|validatePlan|initialDagState)\b", re.M), "função exportada"),
    (re.compile(r"^\s*(?:async\s+)?function\s+(runDag|missionStart)\b", re.M), "função interna"),
    (re.compile(r"^\s*export\s+class\s+(Router|MissionManager|Orchestrator)\b", re.M), "classe"),
    (re.compile(r"^\s*class\s+(MissionManager|Orchestrator)\b", re.M), "classe interna"),
    (re.compile(r"^\s*def\s+(run_dag|mission_start|validate_plan)\s*\(", re.M), "função Python"),
]

IGNORAR = {".git", "node_modules", "__pycache__", ".venv", "docs", "external", "bundle"}


def varre(base: Path) -> list[dict]:
    achados = []
    for p in sorted(base.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".js", ".mjs", ".cjs", ".py"}:
            continue
        if any(parte in IGNORAR for parte in p.parts):
            continue
        rel = p.relative_to(base).as_posix()
        if rel.startswith(DONO + "/"):
            continue
        try:
            texto = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for padrao, tipo in ASSINATURAS:
            for m in padrao.finditer(texto):
                linha = texto[: m.start()].count("\n") + 1
                achados.append({"arquivo": rel, "linha": linha, "tipo": tipo, "trecho": m.group(0).strip()[:80]})
    return achados


def autoteste() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / "mcp" / "dz23-subagents-universal-mcp").mkdir(parents=True)
        (base / "mcp" / "dz23-subagents-universal-mcp" / "index.js").write_text(
            "export function runDag() {}\n", encoding="utf-8")
        limpo = varre(base)
        if limpo:
            print(f"FALHA: dono legítimo foi acusado ({limpo})")
            return 1

        (base / "scripts").mkdir()
        (base / "scripts" / "motor-concorrente.js").write_text(
            "export async function runDag(job) { return job; }\n", encoding="utf-8")
        sujo = varre(base)
        if not sujo:
            print("FALHA: motor concorrente fora do dono NÃO foi detectado")
            return 1
        print(f"OK: autoteste — dono ignorado, concorrente detectado em {sujo[0]['arquivo']}:{sujo[0]['linha']}")
        return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="prova que há um único dono da orquestração")
    ap.add_argument("--autoteste", action="store_true", help="exercita o detector contra fixture negativa")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    if not (RAIZ / DONO).is_dir():
        print(f"FALHA: dono declarado ausente: {DONO}")
        return 1

    achados = varre(RAIZ)
    if achados:
        for a in achados:
            print(f"  {a['arquivo']}:{a['linha']} — {a['tipo']}: {a['trecho']}")
        print(f"FALHA: {len(achados)} definição(ões) de motor de missão fora de {DONO} — §7 proíbe orquestrador concorrente")
        return 1

    print(f"OK: nenhum motor de missão definido fora de {DONO} — dono único confirmado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
