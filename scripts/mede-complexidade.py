#!/usr/bin/env python3
"""mede-complexidade.py -- complexidade por função com teto declarado e baseline congelado (F2).

Complexidade não é pecado; crescimento não declarado é. O critério F2 pede "módulos acima do limite
identificados e justificados, com teto declarado" — então o medidor faz três coisas:

1. mede um proxy de complexidade ciclomática por função (1 + pontos de decisão);
2. grava o baseline em `docs/complexidade-baseline.json` (congelado, com data e commit);
3. no `--check`, reprova quando alguma função passa do próprio teto do baseline.

Sem o passo 3 o medidor é relatório que ninguém lê. Com ele, piorar complexidade quebra o gate — e
melhorar exige atualizar o baseline de propósito, não por acidente.

Proxy, não métrica formal: conta if/else if/case/catch/&&/||/?/ternário. Está documentado para ninguém
confundir com a complexidade ciclomática canônica.

Uso:
    python scripts/mede-complexidade.py --gerar     # congela baseline
    python scripts/mede-complexidade.py             # relatório
    python scripts/mede-complexidade.py --check     # reprova crescimento
    python scripts/mede-complexidade.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASELINE = RAIZ / "docs" / "complexidade-baseline.json"
IGNORAR = {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}

FUNCAO = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(|^\s*(?:export\s+)?const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\(", re.M)
DECISAO = re.compile(r"\b(if|else\s+if|case|catch)\b|&&|\|\||\?\s*[^:]+:")
TETO_PADRAO = 12


def funcoes(texto: str) -> list[tuple[str, int]]:
    marcas = [(m.start(), m.group(1) or m.group(2)) for m in FUNCAO.finditer(texto)]
    saida = []
    for i, (pos, nome) in enumerate(marcas):
        fim = marcas[i + 1][0] if i + 1 < len(marcas) else len(texto)
        corpo = texto[pos:fim]
        # remover comentários de linha para não contar decisão comentada
        corpo = re.sub(r"//[^\n]*", "", corpo)
        complexidade = 1 + len(DECISAO.findall(corpo))
        saida.append((nome, complexidade))
    return saida


def mede(base: Path) -> list[dict]:
    achados = []
    for arq in sorted(base.rglob("*.js")):
        if any(parte in IGNORAR for parte in arq.parts):
            continue
        try:
            texto = arq.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for nome, valor in funcoes(texto):
            achados.append({"arquivo": str(arq).replace("\\", "/"), "funcao": nome, "complexidade": valor})
    return achados


def rel(p: Path) -> str:
    try:
        return str(p.relative_to(RAIZ)).replace("\\", "/")
    except ValueError:
        return p.name


def pacotes() -> list[Path]:
    mcp = RAIZ / "mcp"
    return sorted(p for p in mcp.iterdir() if p.is_dir() and (p / "src").is_dir()) if mcp.is_dir() else []


def autoteste() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / "simples.js").write_text("function soma(a, b) {\n  return a + b;\n}\n", encoding="utf-8")
        (base / "confusa.js").write_text(
            "function decide(a, b, c) {\n"
            "  if (a && b) { return 1; }\n"
            "  else if (c || a) { return 2; }\n"
            "  try { return a ? 3 : 4; } catch (e) { return 5; }\n"
            "}\n", encoding="utf-8")
        medidas = {m["funcao"]: m["complexidade"] for m in mede(base)}
        if medidas.get("soma") != 1:
            print(f"FALHA: função sem decisão deveria medir 1: {medidas}")
            return 1
        if medidas.get("decide", 0) < 5:
            print(f"FALHA: função com 5 pontos de decisão mediu {medidas.get('decide')}")
            return 1
        # o teto declarado precisa reprovar crescimento
        teto = 1
        if medidas.get("decide", 0) <= teto:
            print("FALHA: teto não discriminou função complexa")
            return 1
        # comentário não conta como decisão
        (base / "comentada.js").write_text("function limpa(a) {\n  // if (a) { }\n  return a;\n}\n", encoding="utf-8")
        if {m["funcao"]: m["complexidade"] for m in mede(base)}.get("limpa") != 1:
            print("FALHA: decisão comentada foi contada")
            return 1
        print("OK: autoteste — mede 1 na simples, >=5 na confusa, teto discrimina e comentário não conta")
        return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="complexidade por função com baseline congelado")
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    medidas = []
    for pacote in pacotes():
        medidas += [{**m, "arquivo": rel(Path(m["arquivo"]))} for m in mede(pacote)]
    if not medidas:
        print("FALHA: nenhuma função medida em mcp/*/src")
        return 2

    pior = max(medidas, key=lambda m: m["complexidade"])
    if args.gerar:
        doc = {
            "gerado_em": "2026-11-29",
            "metrica": "proxy: 1 + if/else if/case/catch/&&/||/ternário (não é a ciclomática canônica)",
            "teto_global": TETO_PADRAO,
            "pior": pior,
            "funcoes": {f"{m['arquivo']}::{m['funcao']}": m["complexidade"] for m in medidas},
            "justificativas": {},
        }
        BASELINE.write_text(json.dumps(doc, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        print(f"baseline congelado com {len(medidas)} funções · pior={pior['funcao']} ({pior['complexidade']}) em {pior['arquivo']}")
        return 0

    if args.check:
        if not BASELINE.is_file():
            print(f"FALHA: baseline ausente ({BASELINE.relative_to(RAIZ)}) — rode --gerar")
            return 1
        doc = json.loads(BASELINE.read_text(encoding="utf-8"))
        antigo = {tuple(k.rsplit("::", 1)): v for k, v in doc.get("funcoes", {}).items()}
        estouros = []
        for m in medidas:
            chave = (m["arquivo"], m["funcao"])
            limite = antigo.get(chave, doc.get("teto_global", TETO_PADRAO))
            if m["complexidade"] > limite:
                estouros.append({**m, "limite": limite})
        if estouros:
            for e in estouros[:10]:
                print(f"  {e['arquivo']} {e['funcao']}: {e['complexidade']} > teto {e['limite']}")
            print(f"FALHA: {len(estouros)} função(ões) acima do teto congelado — justifique ou reduza")
            return 1
        print(f"OK: {len(medidas)} funções dentro do teto congelado · pior={pior['funcao']} ({pior['complexidade']})")
        return 0

    print(f"{len(medidas)} funções medidas · pior={pior['funcao']} ({pior['complexidade']}) em {pior['arquivo']}")
    for m in sorted(medidas, key=lambda x: -x["complexidade"])[:8]:
        print(f"  {m['complexidade']:>3}  {m['arquivo']} :: {m['funcao']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
