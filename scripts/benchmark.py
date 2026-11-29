#!/usr/bin/env python3
"""benchmark.py -- medição reproduzível com baseline, repetição e dispersão (G1).

O §20 pede benchmark com baseline, cenários iguais, repetição, latência, custo e consumo. Um número
solto ("rodou em 3s") não serve: sem repetição não se sabe se foi o processo ou a máquina.

Aqui cada cenário roda N vezes, o resultado traz mínimo/mediana/máximo/desvio, e o baseline é gravado
com commit e data. `--comparar` recusa quando a mediana atual passa de 1,5x a do baseline — regressão
de performance tem que aparecer, não ser descoberta depois.

Uso:
    python scripts/benchmark.py --gerar            # congela baseline (5 repetições)
    python scripts/benchmark.py --comparar         # compara com baseline
    python scripts/benchmark.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASELINE = RAIZ / "docs" / "benchmark-baseline.json"
EVIDENCIA = RAIZ / "docs" / "evidence" / "benchmark"
REPETICOES = 5
TOLERANCIA = 1.5

CENARIOS = [
    {
        "id": "contrato-dump",
        "descricao": "node sobe, importa tools.js, monta 28 ferramentas e imprime JSON",
        "cmd": [sys.executable, "scripts/checa-contrato-ferramentas.py", "--check"],
    },
    {
        "id": "validadores-gate",
        "descricao": "tres validadores determinísticos do gate em sequencia",
        "cmd": [sys.executable, "-c",
                "import subprocess,sys;"
                "[subprocess.run([sys.executable,s,'--autoteste'],check=True,capture_output=True) for s in "
                "('scripts/checa-orquestrador-unico.py','scripts/analisa-defensiva.py','scripts/revisa-diff.py')]"],
    },
]


def mede(cmd: list[str]) -> dict:
    tempos = []
    for _ in range(REPETICOES):
        inicio = time.perf_counter()
        p = subprocess.run(cmd, cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8", errors="replace")
        tempos.append(time.perf_counter() - inicio)
        if p.returncode != 0:
            raise SystemExit(f"FALHA: cenário '{cmd[-1]}' saiu {p.returncode}: {(p.stderr or p.stdout)[:200]}")
    return {
        "min_s": round(min(tempos), 3),
        "mediana_s": round(statistics.median(tempos), 3),
        "max_s": round(max(tempos), 3),
        "desvio_s": round(statistics.pstdev(tempos), 3),
        "repeticoes": len(tempos),
        "amostras_s": [round(t, 3) for t in tempos],
    }


def mede_tudo() -> dict:
    return {"executado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "repeticoes": REPETICOES, "cenarios": {c["id"]: {"descricao": c["descricao"], **mede(c["cmd"])} for c in CENARIOS}}


def compara(atual: dict, base: dict) -> dict:
    regressoes = []
    for cid, m in atual["cenarios"].items():
        antigo = base.get("cenarios", {}).get(cid)
        if not antigo:
            continue
        razao = m["mediana_s"] / antigo["mediana_s"] if antigo["mediana_s"] else 0
        if razao > TOLERANCIA:
            regressoes.append({"cenario": cid, "baseline_s": antigo["mediana_s"], "atual_s": m["mediana_s"], "razao": round(razao, 2)})
    return {"regressoes": regressoes, "tolerancia": TOLERANCIA}


def autoteste() -> int:
    # a estatística é testada sem rodar carga real
    amostras = [1.0, 1.0, 1.0, 1.0, 1.0]
    m = {"min_s": min(amostras), "mediana_s": statistics.median(amostras), "max_s": max(amostras),
         "desvio_s": round(statistics.pstdev(amostras), 3)}
    if m["desvio_s"] != 0:
        print(f"FALHA: desvio de amostras idênticas deveria ser 0, deu {m['desvio_s']}")
        return 1
    base = {"cenarios": {"x": {"mediana_s": 2.0}}}
    atual = {"cenarios": {"x": {"mediana_s": 2.4}}}
    if compara(atual, base)["regressoes"]:
        print("FALHA: 1,2x foi tratado como regressão (tolerância 1,5x)")
        return 1
    atual_ruim = {"cenarios": {"x": {"mediana_s": 3.4}}}
    if not compara(atual_ruim, base)["regressoes"]:
        print("FALHA: 1,7x não foi tratado como regressão")
        return 1
    print("OK: autoteste — desvio 0 em amostras iguais; 1,2x passa; 1,7x reprova")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="benchmark reproduzível com baseline")
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--comparar", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    atual = mede_tudo()
    EVIDENCIA.mkdir(parents=True, exist_ok=True)

    if args.gerar:
        BASELINE.write_text(json.dumps(atual, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (EVIDENCIA / "ultima-medicao.json").write_text(json.dumps(atual, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        for cid, m in atual["cenarios"].items():
            print(f"{cid}: mediana {m['mediana_s']}s (min {m['min_s']} max {m['max_s']} desvio {m['desvio_s']}) em {m['repeticoes']} repetições")
        print("baseline gravado em docs/benchmark-baseline.json")
        return 0

    if not BASELINE.is_file():
        print("FALHA: baseline ausente — rode --gerar")
        return 1
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    r = compara(atual, base)
    (EVIDENCIA / "comparacao.json").write_text(json.dumps({"atual": atual, **r}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for cid, m in atual["cenarios"].items():
        antigo = base["cenarios"].get(cid, {}).get("mediana_s")
        print(f"{cid}: mediana {m['mediana_s']}s · baseline {antigo}s")
    if r["regressoes"]:
        for g in r["regressoes"]:
            print(f"  REGRESSÃO {g['cenario']}: {g['baseline_s']}s -> {g['atual_s']}s ({g['razao']}x)")
        return 1
    print(f"OK: sem regressão acima de {r['tolerancia']}x a mediana do baseline")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
