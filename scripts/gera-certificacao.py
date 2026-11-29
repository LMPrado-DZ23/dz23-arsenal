#!/usr/bin/env python3
"""gera-certificacao.py -- a matriz de certificacao do Goal Master v2.0, com fonte unica.

O §25 do Goal Master fixa a decomposicao em 47 itens binarios: o item recebe o peso integral
somente com todos os testes e evidencias aprovados, caso contrario zero. Feito a mao, esse placar
apodrece: basta um item mudar de estado num relatorio e a tabela do outro ficar para tras.

Aqui `docs/certification.json` e a fonte e `docs/CERTIFICATION-MATRIX.md` e gerada. O validador
recusa peso fora da decomposicao fixa, item sem criterio ou sem evidencia, estado fora do contrato
e nota nao binaria. Ao escrever a tabela, o script grava `docs/matriz-congelada.json` com o sha256
do JSON -- e o registro de que pesos e criterios nao mudaram desde a data de congelamento.

Uso:
    python scripts/gera-certificacao.py            # imprime o placar e regenera a tabela
    python scripts/gera-certificacao.py --check    # falha se a tabela no disco divergir
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "docs" / "certification.json"
ALVO = RAIZ / "docs" / "CERTIFICATION-MATRIX.md"
CONGELAMENTO = RAIZ / "docs" / "matriz-congelada.json"
MAXIMO = 100

# Decomposicao fixa do §25: nenhuma dimensao fora daqui, nenhum peso diferente.
FIXO = {
    "A": {"peso": 10, "itens": {"A1": 3, "A2": 3, "A3": 2, "A4": 2}},
    "B": {"peso": 15, "itens": {"B1": 3, "B2": 2, "B3": 2, "B4": 2, "B5": 2, "B6": 2, "B7": 2}},
    "C": {"peso": 15, "itens": {"C1": 2, "C2": 2, "C3": 2, "C4": 2, "C5": 2, "C6": 2, "C7": 2, "C8": 1}},
    "D": {"peso": 15, "itens": {"D1": 3, "D2": 3, "D3": 2, "D4": 3, "D5": 2, "D6": 2}},
    "E": {"peso": 15, "itens": {"E1": 3, "E2": 3, "E3": 3, "E4": 3, "E5": 3}},
    "F": {"peso": 10, "itens": {"F1": 2, "F2": 2, "F3": 2, "F4": 2, "F5": 2}},
    "G": {"peso": 5, "itens": {"G1": 2, "G2": 2, "G3": 1}},
    "H": {"peso": 5, "itens": {"H1": 2, "H2": 1, "H3": 2}},
    "I": {"peso": 5, "itens": {"I1": 2, "I2": 2, "I3": 1}},
    "J": {"peso": 5, "itens": {"J1": 2, "J2": 2, "J3": 1}},
}

ESTADOS = {"PASS", "FAIL", "NOT_TESTED", "BLOCKED"}
VISAO_PADRAO = "https://github.com/LMPrado-DZ23/dz23-arsenal"


class Invalido(ValueError):
    pass


def carrega() -> dict:
    if not FONTE.is_file():
        raise Invalido(f"fonte ausente: {FONTE.relative_to(RAIZ)}")
    try:
        return json.loads(FONTE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise Invalido(f"{FONTE.name} nao e JSON valido: {exc}") from exc


def valida(dados: dict) -> None:
    if dados.get("matriz_versao") != "MATRIX-v2.0":
        raise Invalido(f"matriz_versao deve ser MATRIX-v2.0, veio {dados.get('matriz_versao')!r}")

    dimensoes = dados.get("dimensoes") or []
    if [d.get("id") for d in dimensoes] != list(FIXO):
        raise Invalido(f"dimensoes devem ser exatamente {list(FIXO)} nesta ordem")

    soma = 0
    for dim in dimensoes:
        esperado = FIXO[dim["id"]]
        if dim.get("peso") != esperado["peso"]:
            raise Invalido(f"dimensao {dim['id']}: peso {dim.get('peso')} difere da decomposicao fixa ({esperado['peso']})")
        reqs = dim.get("requisitos") or []
        if [r.get("id") for r in reqs] != list(esperado["itens"]):
            raise Invalido(f"dimensao {dim['id']}: itens fora da decomposicao fixa: {[r.get('id') for r in reqs]}")
        for req in reqs:
            if req.get("peso") != esperado["itens"][req["id"]]:
                raise Invalido(f"{req['id']}: peso {req.get('peso')} difere do fixo {esperado['itens'][req['id']]}")
            estado = req.get("estado")
            if estado not in ESTADOS:
                raise Invalido(f"{req['id']}: estado {estado!r} fora do contrato {sorted(ESTADOS)}")
            if not (req.get("nome") or "").strip():
                raise Invalido(f"{req['id']}: sem nome")
            if not (req.get("criterio") or "").strip():
                raise Invalido(f"{req['id']}: sem criterio verificavel")
            if not (req.get("verificacao") or "").strip():
                raise Invalido(f"{req['id']}: sem forma de verificacao")
            if not (req.get("evidencia") or "").strip():
                raise Invalido(f"{req['id']}: sem evidencia declarada")
        soma += esperado["peso"]

    if soma != MAXIMO:
        raise Invalido(f"pesos somam {soma}, exigido {MAXIMO}")


def nota(req: dict) -> int:
    return req["peso"] if req["estado"] == "PASS" else 0


def placar(dados: dict) -> dict:
    total = 0
    por_dim = []
    for dim in dados["dimensoes"]:
        pontos = sum(nota(r) for r in dim["requisitos"])
        total += pontos
        por_dim.append((dim, pontos))
    return {"total": total, "por_dim": por_dim}


def tabela(dados: dict) -> str:
    p = placar(dados)
    aprovados = sum(1 for d in dados["dimensoes"] for r in d["requisitos"] if r["estado"] == "PASS")
    total_itens = sum(len(d["requisitos"]) for d in dados["dimensoes"])
    linhas = [
        "# Matriz de certificação — dz23-arsenal",
        "",
        f"> **{dados['matriz_versao']}** · gerada por `scripts/gera-certificacao.py` a partir de",
        "> `docs/certification.json`. **Não editar à mão** — edite o JSON e rode o script.",
        f"> Congelada em {dados.get('congelada_em', '?')} · commit base `{dados.get('base_commit', '?')}` ·",
        f"> decomposição fixa do §25 do Goal Master v2.0 (47 itens binários).",
        "",
        f"**Placar: {p['total']}/100** · {aprovados}/{total_itens} itens aprovados.",
        "",
        "Item é binário: recebe o peso integral só com todos os testes e evidências aprovados.",
        "PARTIAL não existe nesta matriz; item parcial é item com estado ≠ PASS e zero pontos.",
        "",
        "| Dimensão | Peso | Pontos | Aprovados |",
        "|---|---|---|---|",
    ]
    for dim, pontos in p["por_dim"]:
        ok = sum(1 for r in dim["requisitos"] if r["estado"] == "PASS")
        linhas.append(f"| {dim['id']} — {dim['nome']} | {dim['peso']} | {pontos} | {ok}/{len(dim['requisitos'])} |")

    linhas += ["", "## Requisitos por dimensão", ""]
    for dim, pontos in p["por_dim"]:
        linhas += [
            f"### {dim['id']} — {dim['nome']} ({pontos}/{dim['peso']})",
            "",
            "| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for r in dim["requisitos"]:
            linhas.append(
                f"| {r['id']} | {r['nome']} | {r['criterio']} | {r['verificacao']} | {r['peso']} | "
                f"{r['estado']} | {nota(r)} | {r['evidencia']} |"
            )
        linhas.append("")

    gaps = [(d, r) for d, _ in p["por_dim"] for r in d["requisitos"] if r["estado"] != "PASS"]
    gaps.sort(key=lambda par: (-par[1]["peso"], par[1]["id"]))
    linhas += ["## O que falta para os 100 pontos", ""]
    if not gaps:
        linhas += ["Nenhum item pendente declarado.", ""]
    else:
        linhas += ["| ID | Dimensão | Peso | Estado | Item |", "|---|---|---|---|---|"]
        for dim, r in gaps:
            linhas.append(f"| {r['id']} | {dim['nome']} | {r['peso']} | {r['estado']} | {r['nome']} |")
        linhas.append("")

    linhas += [
        "## Gates obrigatórios (§21), independentes da nota",
        "",
        "- zero falhas críticas conhecidas;",
        "- quality gate completo aprovado (`scripts/quality-gate.py`, exit 0);",
        "- regressão aprovada; isolamento e permissões validados;",
        "- instalação e rollback comprovados; manifests e documentação coerentes;",
        "- revisão independente real; nenhuma alegação sem evidência.",
        "",
        f"Repositório: {VISAO_PADRAO}",
        "",
    ]
    return "\n".join(linhas)


def congela(dados: dict) -> None:
    bruto = FONTE.read_bytes()
    registro = {
        "matriz_versao": dados["matriz_versao"],
        "congelada_em": dados.get("congelada_em"),
        "base_commit": dados.get("base_commit"),
        "sha256_certification_json": hashlib.sha256(bruto).hexdigest(),
        "bytes": len(bruto),
        "itens": sum(len(d["requisitos"]) for d in dados["dimensoes"]),
        "placar_no_congelamento": placar(dados)["total"],
        "registrado_em": date.today().isoformat(),
    }
    CONGELAMENTO.write_text(json.dumps(registro, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gera/valida a matriz de certificacao v2.0")
    ap.add_argument("--check", action="store_true", help="falha se a tabela no disco divergir do JSON")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    try:
        dados = carrega()
        valida(dados)
    except Invalido as exc:
        print(f"FALHA: {exc}")
        return 1

    texto = tabela(dados)
    p = placar(dados)
    resumo = (f"{dados['matriz_versao']}: {p['total']}/{MAXIMO} pontos · "
              + " · ".join(f"{d['id']}={pt}/{d['peso']}" for d, pt in p["por_dim"]))

    if args.check:
        atual = ALVO.read_text(encoding="utf-8") if ALVO.is_file() else ""
        if atual != texto:
            print(f"FALHA: {ALVO.name} divergiu de {FONTE.name} — rode sem --check")
            return 1
        print(f"OK: {ALVO.name} em dia · {resumo}")
        return 0

    ALVO.write_text(texto, encoding="utf-8")
    congela(dados)
    print(f"tabela escrita em {ALVO.relative_to(RAIZ)} · congelamento em {CONGELAMENTO.relative_to(RAIZ)}")
    print(resumo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
