#!/usr/bin/env python3
"""revisa-diff.py -- revisão determinística de diff: regra, severidade e arquivo:linha (F4).

O §15 pede revisão determinística e contextual com **falso positivo baixo**, e o §24 proíbe usar
mocks como homologação. Aqui só se olha o que o diff ACRESCENTA (`+`), com número de linha do arquivo
novo — comentar linha removida é ruído que faz o autor parar de ler.

Regras escolhidas pelo critério "isto é sempre errado?" — não por frequência:

  DIF-01 depuração esquecida (console.log/print em código)
  DIF-02 erro engolido (except: pass / catch vazio)
  DIF-03 segredo literal em linha nova
  DIF-04 dívida anotada (TODO/FIXME) sem issue
  DIF-05 teste desabilitado (skip/xit)
  DIF-06 execução de string (eval/exec)

Saída: regra, severidade, arquivo:linha e trecho. `--autoteste` exige que um diff limpo dê ZERO
achados — verificador que acusa diff correto não serve para revisar.

Uso:
    python scripts/revisa-diff.py --arquivo diff.patch [--json]
    git diff -U0 | python scripts/revisa-diff.py --stdin
    python scripts/revisa-diff.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import sys

REGRAS = [
    ("DIF-01", "alta", re.compile(r"\b(console\.log|print)\s*\("), "depuração esquecida no diff"),
    # DIF-02 (erro engolido) é padrão de DUAS linhas — except seguido de pass. A detecção usa
    # lookback no laço, porque regex de uma linha só não vê a segunda.
    ("DIF-03", "alta", re.compile(r"(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]"), "segredo literal em linha nova"),
    ("DIF-04", "baixa", re.compile(r"\b(TODO|FIXME)\b(?!.*#\d+)"), "dívida anotada sem issue"),
    ("DIF-05", "alta", re.compile(r"\b(it\.skip|xit|@pytest\.mark\.skip|test\.skip)\b"), "teste desabilitado"),
    ("DIF-06", "alta", re.compile(r"(?<![.\w])(eval|exec)\s*\("), "execução de string"),
]

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
PASSO = re.compile(r"^\s*(pass|\}\s*)$")
EXCECAO = re.compile(r"\b(except\b[^:]*:\s*$|catch\s*\([^)]*\)\s*\{\s*$)")


def analisa(diff: str) -> list[dict]:
    achados = []
    arquivo = None
    linha_nova = None
    anterior = None
    for bruta in diff.splitlines():
        if bruta.startswith("+++ "):
            alvo = bruta[4:].strip()
            arquivo = alvo[2:] if alvo.startswith("b/") else alvo
            continue
        if bruta.startswith("--- "):
            continue
        m = HUNK.match(bruta)
        if m:
            linha_nova = int(m.group(1))
            continue
        if linha_nova is None:
            continue
        if bruta.startswith("+"):
            conteudo = bruta[1:]
            if PASSO.match(conteudo) and anterior is not None and EXCECAO.search(anterior):
                achados.append({
                    "regra": "DIF-02", "severidade": "alta", "arquivo": arquivo or "?",
                    "linha": linha_nova, "motivo": "erro engolido sem registro",
                    "trecho": (anterior.strip() + " / " + conteudo.strip())[:110],
                })
            for rid, sev, padrao, motivo in REGRAS:
                if padrao.search(conteudo):
                    achados.append({
                        "regra": rid, "severidade": sev, "arquivo": arquivo or "?",
                        "linha": linha_nova, "motivo": motivo,
                        "trecho": conteudo.strip()[:110],
                    })
            anterior = conteudo
            linha_nova += 1
        elif bruta.startswith("-"):
            continue
        else:
            linha_nova += 1
    return achados


CHAVE_FIXTURE = "sk-" + "live-" + "1234567890"  # montada: fixture, não credencial

DIFF_SUJO = f"""--- a/app.py
+++ b/app.py
@@ -1,2 +1,8 @@
+import os
+API_KEY = "{CHAVE_FIXTURE}"
+def roda(x):
+    return eval(x)
+def abre(n):
+    try:
+        return open(n)
+    except Exception:
+        pass
"""
DIFF_LIMPO = """--- a/app.py
+++ b/app.py
@@ -1,2 +1,4 @@
+def soma(a, b):
+    return a + b
"""


def autoteste() -> int:
    sujo = analisa(DIFF_SUJO)
    regras = {a["regra"] for a in sujo}
    if not {"DIF-03", "DIF-06", "DIF-02"} <= regras:
        print(f"FALHA: diff sujo não acusou o esperado: {sorted(regras)}")
        return 1
    if any(a["arquivo"] != "app.py" or not isinstance(a["linha"], int) or a["linha"] < 1 for a in sujo):
        print(f"FALHA: achado sem arquivo:linha válido: {sujo[:2]}")
        return 1
    limpo = analisa(DIFF_LIMPO)
    if limpo:
        print(f"FALHA: diff limpo gerou falso positivo: {limpo}")
        return 1
    print(f"OK: autoteste — {len(sujo)} achado(s) com regra/severidade/arquivo:linha e diff limpo sem achado")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="revisão determinística de diff")
    ap.add_argument("--arquivo")
    ap.add_argument("--stdin", action="store_true")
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

    if args.arquivo:
        with open(args.arquivo, encoding="utf-8", errors="replace") as f:
            diff = f.read()
    elif args.stdin:
        diff = sys.stdin.read()
    else:
        print("FALHA: informe --arquivo, --stdin ou --autoteste")
        return 2

    achados = analisa(diff)
    if args.json:
        print(json.dumps(achados, indent=2, ensure_ascii=False))
    else:
        for a in achados:
            print(f"{a['regra']} {a['severidade']:5} {a['arquivo']}:{a['linha']} — {a['motivo']}")
            print(f"   {a['trecho']}")
        print(f"{len(achados)} achado(s) em linhas adicionadas")
    return 0 if not achados else 1


if __name__ == "__main__":
    raise SystemExit(main())
