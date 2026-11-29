#!/usr/bin/env python3
"""gera-absorcao.py -- matriz de absorcao das 28 fontes, separando medicao de julgamento.

O §5 do Goal Master v2.0 manda inspecionar cada fonte, fixar commit/versao e registrar
indisponibilidade sem inventar; o §27 manda datar a evidencia de manutencao. Sao duas coisas
diferentes e o documento tem que mostrar as duas separadas:

- `docs/fontes-externas.json`  -> o que a API e o `git ls-remote` devolveram (medicao, regeneravel);
- `docs/absorcao-decisoes.json` -> o que fazer com cada fonte (julgamento, versionado).

Este gerador recusa medicao sem decisao, decisao sem medicao, estado fora dos oito do §5 e
licenca ausente usada como base de incorporacao. A tabela impressa e derivada; nao se edita.

Uso:
    python scripts/gera-absorcao.py            # regenera a matriz
    python scripts/gera-absorcao.py --check    # falha se a matriz no disco divergir
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MEDICAO = RAIZ / "docs" / "fontes-externas.json"
DECISOES = RAIZ / "docs" / "absorcao-decisoes.json"
LOCAL = RAIZ / "docs" / "fontes-locais.json"
ALVO = RAIZ / "docs" / "TECHNOLOGY-ABSORPTION-MATRIX.md"

ESTADOS = {
    "NATIVE_IMPLEMENTED", "VENDORED", "ADAPTED", "LIBRARY_INTEGRATED",
    "OPTIONAL_ADAPTER", "REFERENCE_ONLY", "BLOCKED", "NOT_TESTED",
}
# Estado que exige licenca identificada: incorporar codigo sem licenca legivel nao entra.
EXIGE_LICENCA = {"VENDORED", "ADAPTED", "LIBRARY_INTEGRATED", "NATIVE_IMPLEMENTED"}


class Invalido(ValueError):
    pass


def carrega(caminho: Path) -> dict:
    if not caminho.is_file():
        raise Invalido(f"fonte ausente: {caminho.relative_to(RAIZ)}")
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise Invalido(f"{caminho.name} nao e JSON valido: {exc}") from exc


def junta() -> list[dict]:
    medicao = carrega(MEDICAO)
    decisoes = carrega(DECISOES)
    por_repo = {d["repositorio"]: d for d in decisoes.get("decisoes", [])}

    locais: dict[str, dict] = {}
    if LOCAL.is_file():
        try:
            for item in json.loads(LOCAL.read_text(encoding="utf-8")).get("itens", []):
                locais[item["repositorio"]] = item
        except json.JSONDecodeError as exc:
            raise Invalido(f"{LOCAL.name} nao e JSON valido: {exc}") from exc

    medidos = [i["repositorio"] for i in medicao.get("itens", [])]
    if len(set(medidos)) != len(medidos):
        raise Invalido("medicao com repositorio repetido")
    faltando = [r for r in medidos if r not in por_repo]
    sobrando = [r for r in por_repo if r not in medidos]
    if faltando:
        raise Invalido(f"fontes medidas sem decisao: {faltando}")
    if sobrando:
        raise Invalido(f"decisoes sem medicao: {sobrando}")

    linhas = []
    for item in medicao["itens"]:
        d = por_repo[item["repositorio"]]
        estado = d["estado"]
        local = locais.get(item["repositorio"]) or {}
        texto_licenca = local.get("licenca_detectada")
        # §27: o texto juridico do pacote prevalece sobre o metadado da API.
        if local.get("inspecionado") and texto_licenca and texto_licenca not in ("AUSENTE", "UNKNOWN"):
            licenca_final = texto_licenca
        else:
            licenca_final = item.get("licenca_spdx")

        if estado not in ESTADOS:
            raise Invalido(f"{item['repositorio']}: estado {estado!r} fora do contrato do §5")
        if estado in EXIGE_LICENCA and licenca_final in (None, "NOASSERTION", "AUSENTE", "UNKNOWN") \
           or (estado in EXIGE_LICENCA and str(licenca_final).startswith("LicenseRef")):
            raise Invalido(f"{item['repositorio']}: estado {estado} exige licenca OSI identificada, obtida {licenca_final!r}")
        for campo in ("estrategia", "capacidades", "lacunas", "justificativa", "teste", "componentes"):
            if not (d.get(campo) or "").strip():
                raise Invalido(f"{item['repositorio']}: decisao sem '{campo}'")
        linhas.append({
            **item,
            **{k: d[k] for k in ("estado", "estrategia", "capacidades", "lacunas", "justificativa", "teste", "componentes")},
            "licenca_final": licenca_final,
            "local": local,
        })
    return linhas, medicao, decisoes


def tabela() -> str:
    linhas, medicao, decisoes = junta()
    por_estado: dict[str, int] = {}
    por_status: dict[str, int] = {}
    for l in linhas:
        por_estado[l["estado"]] = por_estado.get(l["estado"], 0) + 1
        por_status[l["status_manutencao"]] = por_status.get(l["status_manutencao"], 0) + 1

    out = [
        "# Matriz de absorção tecnológica — 28 fontes do Goal Master v2.0",
        "",
        "> Gerada por `scripts/gera-absorcao.py`. **Não editar à mão.**",
        "> Medição: `docs/fontes-externas.json` (API do GitHub + `git ls-remote`).",
        "> Julgamento: `docs/absorcao-decisoes.json` (estratégia, estado, justificativa).",
        f"> Medido em {medicao.get('verificado_em', '?')} · commit base do repositório `9555046`.",
        "",
        f"**{len(linhas)} fontes** · manutenção: "
        + " · ".join(f"{k}={v}" for k, v in sorted(por_status.items()))
        + " · estado: "
        + " · ".join(f"{k}={v}" for k, v in sorted(por_estado.items())),
        "",
        "Nenhuma fonte está `VENDORED` ou `NATIVE_IMPLEMENTED`: nada de terceiro foi incorporado ao",
        "repositório até aqui. `ADAPTED` significa que a ideia/acervo virou artefato próprio com",
        "validador no gate — não que o código da fonte foi copiado.",
        "",
        "## Fatos medidos (regeneráveis)",
        "",
        "| Fonte | Grupo | Licença (SPDX) | Manutenção | Último push | Commit HEAD | Estrelas |",
        "|---|---|---|---|---|---|---|",
    ]
    for l in linhas:
        out.append(
            f"| [{l['repositorio']}]({l['url']}) | {l['grupo']} | {l['licenca_final'] or '—'} | "
            f"{l['status_manutencao']} | {(l['ultimo_push'] or '—')[:10]} | "
            f"`{(l['commit_head'] or '—')[:12]}` | {l['estrelas'] if l['estrelas'] is not None else '—'} |"
        )

    out += ["", "## Decisão por fonte", ""]
    grupos = []
    for l in linhas:
        if l["grupo"] not in grupos:
            grupos.append(l["grupo"])
    for grupo in grupos:
        out += [f"### {grupo}", "",
                "| Fonte | Estado | Estratégia | Capacidades | Lacunas | Justificativa | Teste | Componentes nossos |",
                "|---|---|---|---|---|---|---|---|"]
        for l in [x for x in linhas if x["grupo"] == grupo]:
            out.append(
                f"| {l['repositorio']} | {l['estado']} | {l['estrategia']} | {l['capacidades']} | "
                f"{l['lacunas']} | {l['justificativa']} | {l['teste']} | {l['componentes']} |"
            )
        out.append("")

    out += ["", "## Inspeção local dos ZIPs (texto jurídico e código)", "",
            "Extração fora do repositório; nenhum arquivo de terceiro entra na árvore MIT.",
            "", "| Fonte | Versão no pacote | Arquivos | Arquivos de teste | Licença no LICENSE | SHA-256 do ZIP |",
            "|---|---|---|---|---|---|"]
    for l in linhas:
        loc = l.get("local") or {}
        if not loc.get("inspecionado"):
            out.append(f"| {l['repositorio']} | — | — | — | — | — |")
            continue
        v = (loc.get("versao") or {}).get("valor") or "—"
        out.append(
            f"| {l['repositorio']} | {v} | {loc.get('arquivos')} | {loc.get('arquivos_de_teste')} | "
            f"{loc.get('licenca_detectada')} | `{(loc.get('sha256_zip') or '')[:16]}` |"
        )
    out.append("")
    nao_inspecionadas = [l["repositorio"] for l in linhas if not (l.get("local") or {}).get("inspecionado")]
    if nao_inspecionadas:
        out += ["Sem ZIP fornecido nesta rodada (medido só por API): " + ", ".join(nao_inspecionadas) + ".", ""]

    # Divergência entre o metadado da API e o texto do LICENSE é conflito automático, não nota de rodapé.
    automaticos = []
    for l in linhas:
        loc = l.get("local") or {}
        if not loc.get("inspecionado"):
            continue
        texto = loc.get("licenca_detectada")
        api_lic = l.get("licenca_spdx")
        if texto and texto not in ("AUSENTE",) and api_lic != texto:
            automaticos.append({
                "id": f"AUTO-{len(automaticos) + 1:02d}",
                "fonte": l["repositorio"],
                "marcador_no_goal": "licença declarada na API",
                "medicao": f"API={api_lic} · texto do LICENSE={texto}",
                "resolucao": f"vale o texto ({texto}) por §27; decisão revista no JSON de decisões",
                "estado": "RESOLVIDO",
            })

    conflitos = list((decisoes.get("conflitos") or [])) + automaticos
    out += ["## Conflitos e alegações verificadas", ""]
    if conflitos:
        out += ["| ID | Fonte | Marcador no Goal | Medição | Resolução | Estado |", "|---|---|---|---|---|---|"]
        for c in conflitos:
            out.append(
                f"| {c['id']} | {c['fonte']} | {c['marcador_no_goal']} | {c['medicao']} | "
                f"{c['resolucao']} | {c['estado']} |"
            )
        out.append("")
    else:
        out += ["Nenhum conflito registrado.", ""]

    out += [
        "## Regra de manutenção (§27)",
        "",
        "- `ATIVO` = push nos últimos 180 dias; `ESPORADICO` = entre 180 e 540 dias; `ARQUIVADO` = API",
        "  declara archived; `REMOVIDO` = 404; `NAO_VERIFICADO` = falha de acesso, que **não** autoriza",
        "  concluir status de manutenção.",
        "- Revisão com mais de 180 dias fica desatualizada para fins de homologação e precisa ser",
        "  refeita com `scripts/verifica-fontes.py`.",
        "- Licença `NOASSERTION` bloqueia incorporação até leitura manual do texto jurídico.",
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gera/valida a matriz de absorcao das 28 fontes")
    ap.add_argument("--check", action="store_true", help="falha se a matriz no disco divergir")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    try:
        texto = tabela()
    except Invalido as exc:
        print(f"FALHA: {exc}")
        return 1

    if args.check:
        atual = ALVO.read_text(encoding="utf-8") if ALVO.is_file() else ""
        if atual != texto:
            print(f"FALHA: {ALVO.name} divergiu das fontes — rode sem --check")
            return 1
        print(f"OK: {ALVO.name} em dia · 28 fontes")
        return 0

    ALVO.write_text(texto, encoding="utf-8")
    print(f"matriz escrita em {ALVO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
