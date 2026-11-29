#!/usr/bin/env python3
"""gera-tokens.py -- tokens de design utilizáveis, com contraste medido (C6).

O critério C6 pede "tokens e componentes utilizáveis, não só descrição" e auditoria de acessibilidade.
Então este script não descreve paleta: ele **emite** `design/tokens.css` e `design/tokens.json` e
calcula o contraste WCAG de cada par texto/fundo, reprovando o que não passa.

Fórmula WCAG 2.x implementada direto (luminância relativa + razão), sem dependência:
    (L1 + 0.05) / (L2 + 0.05)

Mínimos aplicados: 4.5:1 para texto normal, 3:1 para texto grande e para limite de componente.

Uso:
    python scripts/gera-tokens.py --gerar        # escreve tokens.json e tokens.css
    python scripts/gera-tokens.py --auditar      # mede contraste e reprova o que falhar
    python scripts/gera-tokens.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "design"

# Paleta base do arsenal: escura, contraste alto, sem depender de cinza "quase lá".
PALETA = {
    "cor-fundo": "#0B0F14",
    "cor-superficie": "#121820",
    "cor-superficie-alta": "#1A222C",
    "cor-texto": "#E6EDF3",
    "cor-texto-suave": "#A8B3BF",
    "cor-primaria": "#2F81F7",
    "cor-primaria-contraste": "#04121F",
    "cor-sucesso": "#2EA043",
    "cor-alerta": "#D29922",
    "cor-erro": "#F85149",
}

PARES = [
    {"texto": "cor-texto", "fundo": "cor-fundo", "minimo": 4.5, "uso": "texto normal sobre fundo"},
    {"texto": "cor-texto", "fundo": "cor-superficie", "minimo": 4.5, "uso": "texto normal sobre superfície"},
    {"texto": "cor-texto-suave", "fundo": "cor-superficie", "minimo": 4.5, "uso": "texto secundário"},
    {"texto": "cor-primaria-contraste", "fundo": "cor-primaria", "minimo": 4.5, "uso": "rótulo sobre botão primário"},
    {"texto": "cor-erro", "fundo": "cor-fundo", "minimo": 4.5, "uso": "mensagem de erro"},
    {"texto": "cor-sucesso", "fundo": "cor-fundo", "minimo": 4.5, "uso": "confirmação"},
    {"texto": "cor-alerta", "fundo": "cor-superficie", "minimo": 4.5, "uso": "aviso"},
    {"texto": "cor-primaria", "fundo": "cor-fundo", "minimo": 3.0, "uso": "limite de componente / foco"},
]

ESPACOS = {"esp-1": "4px", "esp-2": "8px", "esp-3": "12px", "esp-4": "16px", "esp-6": "24px", "esp-8": "32px"}
RAIOS = {"raio-sm": "4px", "raio-md": "8px", "raio-lg": "16px"}
TIPOS = {"fonte-base": "16px", "fonte-pequena": "14px", "fonte-titulo": "20px", "fonte-display": "28px"}


def _canal(valor: int) -> float:
    v = valor / 255
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def luminancia(hexadecimal: str) -> float:
    h = hexadecimal.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"cor inválida: {hexadecimal}")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _canal(r) + 0.7152 * _canal(g) + 0.0722 * _canal(b)


def contraste(a: str, b: str) -> float:
    la, lb = luminancia(a), luminancia(b)
    claro, escuro = max(la, lb), min(la, lb)
    return (claro + 0.05) / (escuro + 0.05)


def audita(paleta: dict | None = None) -> dict:
    paleta = paleta or PALETA
    resultados = []
    for par in PARES:
        razao = round(contraste(paleta[par["texto"]], paleta[par["fundo"]]), 2)
        resultados.append({
            "uso": par["uso"],
            "texto": par["texto"],
            "fundo": par["fundo"],
            "contraste": razao,
            "minimo": par["minimo"],
            "passa": razao >= par["minimo"],
        })
    return {"pares": resultados, "falhas": [r for r in resultados if not r["passa"]],
            "minimo_medido": min(r["contraste"] for r in resultados)}


def emite_css(paleta: dict) -> str:
    linhas = [":root {"]
    linhas += [f"  --{nome}: {valor};" for nome, valor in paleta.items()]
    linhas += [f"  --{nome}: {valor};" for nome, valor in ESPACOS.items()]
    linhas += [f"  --{nome}: {valor};" for nome, valor in RAIOS.items()]
    linhas += [f"  --{nome}: {valor};" for nome, valor in TIPOS.items()]
    linhas += ["}", "", "body {", "  background: var(--cor-fundo);", "  color: var(--cor-texto);",
               "  font-size: var(--fonte-base);", "}", "",
               ".botao-primario {", "  background: var(--cor-primaria);",
               "  color: var(--cor-primaria-contraste);", "  padding: var(--esp-2) var(--esp-4);",
               "  border-radius: var(--raio-md);", "}", ""]
    return "\n".join(linhas)


def gera() -> dict:
    DESTINO.mkdir(parents=True, exist_ok=True)
    auditoria = audita()
    doc = {"schema": 1, "paleta": PALETA, "espacos": ESPACOS, "raios": RAIOS, "tipografia": TIPOS,
           "contraste": auditoria}
    (DESTINO / "tokens.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (DESTINO / "tokens.css").write_text(emite_css(PALETA), encoding="utf-8")
    return auditoria


def autoteste() -> int:
    # valores conhecidos: branco/preto = 21:1; mesma cor = 1:1
    if abs(contraste("#FFFFFF", "#000000") - 21.0) > 0.05:
        print(f"FALHA: branco/preto deveria ser 21:1, deu {contraste('#FFFFFF', '#000000'):.2f}")
        return 1
    if abs(contraste("#123456", "#123456") - 1.0) > 0.001:
        print("FALHA: mesma cor deveria dar 1:1")
        return 1
    if contraste("#777777", "#666666") >= 4.5:
        print("FALHA: cinza sobre cinza passou do mínimo")
        return 1
    # a paleta declarada tem de passar inteira
    r = audita()
    if r["falhas"]:
        for f in r["falhas"]:
            print(f"FALHA: par abaixo do mínimo — {f['uso']}: {f['contraste']} < {f['minimo']}")
        return 1
    # e uma paleta ruim tem de reprovar
    ruim = dict(PALETA, **{"cor-texto": "#333333", "cor-fundo": "#222222"})
    if not audita(ruim)["falhas"]:
        print("FALHA: paleta de baixo contraste passou na auditoria")
        return 1
    print(f"OK: autoteste — 21:1 conferido, paleta passa (mínimo {r['minimo_medido']}), paleta ruim reprova")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="tokens de design com contraste medido")
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--auditar", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    if args.gerar:
        r = gera()
        print(f"tokens escritos em design/tokens.json e design/tokens.css · mínimo {r['minimo_medido']}:1")
        if r["falhas"]:
            for f in r["falhas"]:
                print(f"  FALHA: {f['uso']} = {f['contraste']} < {f['minimo']}")
            return 1
        return 0

    r = audita()
    for par in r["pares"]:
        marca = "OK " if par["passa"] else "NAO"
        print(f"{marca} {par['contraste']:>6}:1  (min {par['minimo']})  {par['uso']}")
    print(f"mínimo medido: {r['minimo_medido']}:1 · {len(r['falhas'])} falha(s)")
    return 0 if not r["falhas"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
