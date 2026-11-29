#!/usr/bin/env python3
"""verifica-perfil.py -- o perfil declarado bate com a configuração efetiva? (G2)

§28 define defaults operacionais (workers, retries, checkpoint, VRAM) e o G2 exige que o perfil
declarado seja **respeitado por configuração efetiva**. Documento que promete 3 retries enquanto o
código usa 1 é exatamente o tipo de divergência que ninguém percebe até o incidente.

O script lê os limites declarados em `docs/RESOURCE-PROFILE.md` e os defaults efetivos em
`mcp/dz23-subagents-universal-mcp/src/config.js` (linhas `int('DZ23_...', default, ...)`), e compara
só o que é comparável: workers simultâneos, nós em paralelo e retries. RAM/VRAM/checkpoint não têm
valor numérico no runtime e ficam declarados como NÃO VERIFICÁVEIS — não invento equivalência.

Uso:
    python scripts/verifica-perfil.py [--json]
    python scripts/verifica-perfil.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PERFIL = RAIZ / "docs" / "RESOURCE-PROFILE.md"
CONFIG = RAIZ / "mcp" / "dz23-subagents-universal-mcp" / "src" / "config.js"

# chave do doc -> (chave no config.js, rótulo)
COMPARAVEIS = {
    "workers": ("maxMissionJobs", "workers simultâneos"),
    "retries": ("maxRetries", "retries após a tentativa inicial"),
}


def parse_perfil(texto: str) -> dict:
    """Extrai números das linhas de limite do §28 (formato de tabela markdown)."""
    numeros = {}
    for linha in texto.splitlines():
        if not linha.strip().startswith("|"):
            continue
        baixa = linha.lower()
        m = re.search(r"\|\s*(\d+)", linha)  # valor seguido de texto livre ("3, só em falha...")
        if not m:
            continue
        valor = int(m.group(1))
        if "workers simult" in baixa:
            numeros["workers"] = valor
        elif "retries ap" in baixa:
            numeros["retries"] = valor
    return numeros


def parse_config(texto: str) -> dict:
    """Defaults efetivos: int('ENV', default, min, max)."""
    saida = {}
    for chave in {v[0] for v in COMPARAVEIS.values()}:
        m = re.search(rf"{chave}:\s*int\(\s*'DZ23_[A-Z_]+'\s*,\s*(\d+)", texto)
        if m:
            saida[chave] = int(m.group(1))
    return saida


def compara(perfil: dict, config: dict) -> dict:
    linhas = []
    for chave, (no_config, rotulo) in COMPARAVEIS.items():
        declarado = perfil.get(chave)
        efetivo = config.get(no_config)
        ok = declarado is not None and efetivo is not None and declarado == efetivo
        linhas.append({"item": rotulo, "declarado": declarado, "efetivo": efetivo, "ok": ok})
    nao_verificaveis = [
        "RAM por worker (não há limite imposto pelo runtime)",
        "RAM reservada ao sistema (política, não código)",
        "checkpoint a cada 45 min (não implementado no runtime)",
        "VRAM 3,5 GiB (não medida; engine escolhido manualmente)",
    ]
    return {"comparacoes": linhas, "nao_verificaveis": nao_verificaveis,
            "divergencias": [l for l in linhas if not l["ok"]],
            "veredito": "PASS" if not any(not l["ok"] for l in linhas) else "FAIL"}


def autoteste() -> int:
    perfil_ok = {"workers": 2, "retries": 3}
    config_ok = {"maxMissionJobs": 2, "maxRetries": 3}
    if compara(perfil_ok, config_ok)["veredito"] != "PASS":
        print("FALHA: perfil e config iguais reprovados")
        return 1
    r = compara(perfil_ok, {"maxMissionJobs": 2, "maxRetries": 1})
    if r["veredito"] != "FAIL" or r["divergencias"][0]["item"] != "retries após a tentativa inicial":
        print(f"FALHA: divergência de retries não detectada: {r['divergencias']}")
        return 1
    texto_md = "| Workers simultâneos | 2 |\n| Retries após a tentativa inicial | 3, só em falha transitória |"
    if parse_perfil(texto_md) != {"workers": 2, "retries": 3}:
        print(f"FALHA: parse do perfil falhou: {parse_perfil(texto_md)}")
        return 1
    config_js = "maxConcurrency: int('DZ23_MAX_CONCURRENCY', 7, 1, 8),\nmaxRetries: int('DZ23_MAX_RETRIES', 1, 0, 5),"
    if parse_config(config_js) != {"maxRetries": 1}:
        print(f"FALHA: parse do config falhou: {parse_config(config_js)}")
        return 1
    print("OK: autoteste — igual passa, divergência de retries reprova, parsers leem os dois formatos")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="perfil declarado vs configuração efetiva")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()
    if not PERFIL.is_file() or not CONFIG.is_file():
        print(f"FALHA: arquivo ausente ({PERFIL.name} ou {CONFIG.name})")
        return 2

    r = compara(parse_perfil(PERFIL.read_text(encoding="utf-8")), parse_config(CONFIG.read_text(encoding="utf-8")))
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        for l in r["comparacoes"]:
            marca = "OK " if l["ok"] else "DIV"
            print(f"{marca} {l['item']}: declarado={l['declarado']} efetivo={l['efetivo']}")
        print(f"{r['veredito']} · {len(r['divergencias'])} divergência(s) · {len(r['nao_verificaveis'])} item(ns) não verificável(is) no runtime")
    return 0 if r["veredito"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
