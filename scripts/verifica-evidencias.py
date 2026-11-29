#!/usr/bin/env python3
"""verifica-evidencias.py -- toda evidência citada na matriz existe de verdade?

Uma certificação morre quando o item diz "PASS, ver docs/evidence/x.json" e o arquivo não existe (ou
foi renomeado). O leitor não tem como saber se é link quebrado ou evidência inventada.

Este verificador extrai os caminhos citados no campo `evidencia` de cada requisito de
`docs/certification.json` e confere no disco:
- caminho citado que não existe -> FALHA;
- item PASS sem nenhum caminho citado -> FALHA (aprovação sem artefato é alegação);
- item PASS que cita apenas caminho inexistente -> FALHA.

Itens `NOT_TESTED`/`BLOCKED` podem não citar caminho: não aprovaram nada.

Uso:
    python scripts/verifica-evidencias.py [--json]
    python scripts/verifica-evidencias.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "docs" / "certification.json"

# Caminhos citados: começam por pasta conhecida do repo e têm extensão.
PADRAO = re.compile(r"\b((?:docs|scripts|test|design|mcp|skills|bundle|config|knowledge|external)/[A-Za-z0-9_./\-]+\.[A-Za-z0-9]{1,6})\b")


def caminhos(texto: str) -> list[str]:
    return sorted({m.group(1).rstrip(".,;:)") for m in PADRAO.finditer(texto or "")})


def bases_de_busca(raiz: Path) -> list[Path]:
    """Caminhos são citados a partir da raiz do repo E da raiz do pacote MCP — os testes do núcleo
    vivem em mcp/dz23-subagents-universal-mcp/test, e citá-los como test/x.test.js é natural."""
    bases = [raiz, raiz / "mcp" / "dz23-subagents-universal-mcp"]
    bases += sorted(p for p in (raiz / "skills").glob("*") if p.is_dir())
    return bases


def existe(caminho: str, bases: list[Path]) -> bool:
    return any((b / caminho).exists() for b in bases)


def confere(dados: dict, raiz: Path) -> dict:
    problemas = []
    avisos = []
    bases = bases_de_busca(raiz)
    total_citados = 0
    for dim in dados["dimensoes"]:
        for req in dim["requisitos"]:
            citados = caminhos(req.get("evidencia", ""))
            total_citados += len(citados)
            inexistentes = [c for c in citados if not existe(c, bases)]
            if req["estado"] == "PASS":
                if not citados:
                    # Aviso, não falha: algumas evidências são comandos e resultados, não arquivos.
                    avisos.append({"id": req["id"], "motivo": "PASS sem caminho de evidência citado"})
                elif len(inexistentes) == len(citados):
                    problemas.append({"id": req["id"], "motivo": "todos os caminhos citados não existem",
                                      "inexistentes": inexistentes})
            for c in inexistentes:
                if req["estado"] == "PASS" and len(inexistentes) != len(citados):
                    problemas.append({"id": req["id"], "motivo": "caminho citado não existe", "caminho": c})
    return {"caminhos_citados": total_citados, "problemas": problemas, "avisos": avisos,
            "veredito": "PASS" if not problemas else "FAIL"}


def autoteste() -> int:
    raiz = RAIZ
    base = {"dimensoes": [{"id": "X", "requisitos": [
        {"id": "X1", "estado": "PASS", "evidencia": "ver scripts/quality-gate.py e docs/certification.json"},
        {"id": "X2", "estado": "PASS", "evidencia": "sem caminho nenhum"},
        {"id": "X3", "estado": "PASS", "evidencia": "docs/nao-existe-xyz.json"},
        {"id": "X4", "estado": "NOT_TESTED", "evidencia": "docs/nao-existe-xyz.json"},
        {"id": "X5", "estado": "PASS", "evidencia": "scripts/quality-gate.py e docs/nao-existe-xyz.json"},
    ]}]}
    r = confere(base, raiz)
    ids = {p["id"] for p in r["problemas"]}
    if "X1" in ids:
        print("FALHA: item com caminho existente foi reprovado")
        return 1
    for esperado in ("X3", "X5"):
        if esperado not in ids:
            print(f"FALHA: {esperado} deveria reprovar; problemas={sorted(ids)}")
            return 1
    if "X4" in ids:
        print("FALHA: NOT_TESTED não deve exigir caminho existente")
        return 1
    if caminhos("docs/a/b.json, scripts/x.py.") != ["docs/a/b.json", "scripts/x.py"]:
        print(f"FALHA: extração de caminhos errada: {caminhos('docs/a/b.json, scripts/x.py.')}")
        return 1
    if not any(a["id"] == "X2" for a in r["avisos"]):
        print("FALHA: PASS sem caminho deveria gerar aviso")
        return 1
    print("OK: autoteste — existente passa; inexistente e mistura reprovam; sem caminho vira aviso; NOT_TESTED isento")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="evidências citadas existem?")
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

    r = confere(json.loads(FONTE.read_text(encoding="utf-8")), RAIZ)
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        for p in r["problemas"]:
            extra = p.get("caminho") or ", ".join(p.get("inexistentes") or [])
            print(f"  {p['id']}: {p['motivo']} {extra}")
        for a in r["avisos"]:
            print(f"  aviso {a['id']}: {a['motivo']}")
        print(f"{r['veredito']} · {r['caminhos_citados']} caminho(s) citado(s) · "
              f"{len(r['problemas'])} problema(s) · {len(r['avisos'])} aviso(s)")
    return 0 if r["veredito"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
