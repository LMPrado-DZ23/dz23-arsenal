#!/usr/bin/env python3
"""gera-relatorio-certificacao.py -- o relatório final, derivado de dados, com validação semântica.

O §22 pede `CERTIFICATION-REPORT.md` com nota por requisito, evidência, falhas, limitações, perfil
homologado e próximos passos. Feito à mão, esse relatório diverge da matriz na primeira mudança de
estado — e foi exatamente o que a auditoria de 2026-11-29 pegou: relatório dizendo "faltam 17 pontos"
com nota 100/100 e perfil descrevendo Docker ausente depois de Docker aprovado.

Por isso **nada aqui é texto fixo sobre estado**: nota, faltantes, perfil, limites de perfil, gates e
próximos passos vêm de arquivos estruturados. O que continua autoral é só o mapa `COMO_PROVAR`
(instrução de como fechar cada item aberto), marcado como instrução e não como evidência.

Fontes lidas:
  docs/certification.json        -> requisitos, pesos, estados, evidências
  docs/perfil-ambiente.json      -> camadas do perfil medidas (com evidência por camada)
  docs/execution-state.json      -> baseline do gate (contagem, exit, log) e fases
  docs/mandato/autorizado.json   -> hashes do mandato e do adendo autorizados
  .gate-contagem                 -> denominador corrente do gate

Uso:
    python scripts/gera-relatorio-certificacao.py
    python scripts/gera-relatorio-certificacao.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "docs" / "certification.json"
ALVO = RAIZ / "docs" / "CERTIFICATION-REPORT.md"
PERFIL = RAIZ / "docs" / "perfil-ambiente.json"
ESTADO = RAIZ / "docs" / "execution-state.json"
MANDATO = RAIZ / "docs" / "mandato" / "autorizado.json"
CONTAGEM = RAIZ / ".gate-contagem"

COMO_PROVAR = {
    "E4": "Executar a suíte de evals com modelo real e registrar modelo, versão, commit e custo.",
    "E5": "Sessão de revisão com revisor identificado, achados classificados e resolução registrada em `docs/REVIEWS/`.",
    "C8": "Missão de infraestrutura com ambiente e rollback.",
    "D2": "Isolamento de processo comprovado, com execução hostil contida.",
    "I1": "Matriz harness x capacidade com execução por harness.",
    "I2": "Instalação limpa em Linux com estado final verificado.",
    "G3": "Degradação comprovada com o caminho escolhido registrado.",
    "H3": "Proposta versionada com diff de eval e rollback executado.",
}


def _ler(caminho: Path, padrao=None):
    if not caminho.is_file():
        return padrao
    return json.loads(caminho.read_text(encoding="utf-8"))


def carrega() -> dict:
    dados = _ler(FONTE)
    dados["_perfil"] = _ler(PERFIL, {"camadas": []})
    dados["_estado"] = _ler(ESTADO, {"baseline": {}})
    dados["_mandato"] = _ler(MANDATO, {})
    dados["_contagem"] = _ler(CONTAGEM, {"total": None})
    dados["_falhas"] = _ler(RAIZ / "docs" / "falhas-criticas.json", {"abertas": [], "encerradas": []})
    dados["_checks"] = _status_do_gate(dados)
    return dados


def _status_do_gate(dados: dict) -> dict:
    """Lê o último log do gate e devolve {nome_do_check: OK|FALHA}. Sem log, devolve vazio — e o
    relatório então não afirma que um gate passou."""
    log = ((dados.get("_estado") or {}).get("baseline") or {}).get("gate", {}).get("log")
    if not log:
        return {}
    caminho = RAIZ / log
    if not caminho.is_file():
        return {}
    import re
    status = {}
    for linha in caminho.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^([\w:.-]+)\s+(OK|FALHA)\b", linha.strip())
        if m:
            status[m.group(1)] = m.group(2)
    return status


def _todos_ok(checks: dict, prefixos: tuple[str, ...]) -> tuple[bool, int]:
    alvos = [v for k, v in checks.items() if any(k.startswith(p) for p in prefixos)]
    return (bool(alvos) and all(v == "OK" for v in alvos)), len(alvos)


def texto(dados: dict) -> str:
    dims = dados["dimensoes"]
    total = sum(r["peso"] for d in dims for r in d["requisitos"] if r["estado"] == "PASS")
    abertos = [(d, r) for d in dims for r in d["requisitos"] if r["estado"] != "PASS"]
    pontos_abertos = sum(r["peso"] for _, r in abertos)
    aprovados = sum(1 for d in dims for r in d["requisitos"] if r["estado"] == "PASS")
    n_requisitos = sum(len(d["requisitos"]) for d in dims)

    perfil = dados["_perfil"].get("camadas", [])
    baseline = dados["_estado"].get("baseline", {})
    gate = baseline.get("gate", {})
    mandato = dados["_mandato"]
    contagem_gate = dados["_contagem"].get("total")

    linhas = [
        "# Relatório de certificação — dz23-arsenal",
        "",
        "> **MATRIX-v2.0** · gerado por `scripts/gera-relatorio-certificacao.py` a partir de",
        "> `docs/certification.json`, `docs/perfil-ambiente.json` e `docs/mandato/autorizado.json`.",
        "> **Não editar à mão.** Toda afirmação de estado abaixo é derivada desses arquivos.",
        "",
        f"> Mandato: `{Path(mandato.get('mandato_autorizado', {}).get('arquivo', 'desconhecido')).name}` · "
        f"sha256 `{mandato.get('mandato_autorizado', {}).get('sha256', '?')[:16]}…` · "
        f"adendo sha256 `{mandato.get('adendo_autorizado', {}).get('sha256', '?')[:16]}…`",
        "",
        f"## Nota: **{total}/100**",
        "",
        f"{aprovados} de {n_requisitos} requisitos aprovados. Item é binário: só o aprovado pontua.",
        "",
        "| Dimensão | Peso | Pontos | Aprovados |",
        "|---|---|---|---|",
    ]
    for d in dims:
        pontos = sum(r["peso"] for r in d["requisitos"] if r["estado"] == "PASS")
        ok = sum(1 for r in d["requisitos"] if r["estado"] == "PASS")
        linhas.append(f"| {d['id']} — {d['nome']} | {d['peso']} | {pontos} | {ok}/{len(d['requisitos'])} |")

    linhas += ["", "## Perfil homologado", "",
               "O número vale **para este perfil**, e só para ele. Cada linha é um fato medido, com o",
               "artefato onde foi medido:", "",
               "| Camada | Medido | Situação | Evidência |", "|---|---|---|---|"]
    for c in perfil:
        situacao = "medido" if c.get("medido") else "**não testado**"
        linhas.append(f"| {c['camada']} | {c['valor']} | {situacao} | `{c.get('evidencia', '—')}` |")
    linhas += ["", "Declarar perfil não é reduzir escopo: requisito fora do perfil continua no denominador, "
               "em zero.", ""]

    if abertos:
        linhas += ["## Requisitos abertos, com o que os fecharia", "",
                   "| ID | Item | Peso | Estado | Como provar |", "|---|---|---|---|---|"]
        for _, r in sorted(abertos, key=lambda par: -par[1]["peso"]):
            linhas.append(f"| {r['id']} | {r['nome']} | {r['peso']} | {r['estado']} | "
                          f"{COMO_PROVAR.get(r['id'], 'ver critério na matriz')} |")
        linhas.append("")
    else:
        linhas += ["## Requisitos abertos", "",
                   "**Nenhum.** Todos os requisitos da matriz estão aprovados no perfil declarado acima.",
                   "",]

    linhas += ["## Gates obrigatórios (§21)", "",
               "| Gate | Situação | Evidência |", "|---|---|---|"]
    por_id = {r["id"]: r for d in dims for r in d["requisitos"]}
    gate_ok = bool(gate) and gate.get("passaram") == gate.get("checks") and gate.get("exit") == 0
    falhas_abertas = (dados.get("_falhas") or {}).get("abertas", [])
    encerradas = len((dados.get("_falhas") or {}).get("encerradas", []))
    linhas.append(f"| Zero falhas críticas conhecidas | "
                  f"{'atende' if not falhas_abertas else '**não atende**'} | "
                  f"{len(falhas_abertas)} aberta(s), {encerradas} encerrada(s) — `docs/falhas-criticas.json` |")
    if gate_ok:
        linhas.append(f"| Quality gate completo | atende | `{gate.get('passaram')}/{gate.get('checks')}`, exit {gate.get('exit')} · "
                      f"log `{gate.get('log', '—')}` |")
    else:
        linhas.append(f"| Quality gate completo | **não atende** | baseline registra "
                      f"{gate.get('passaram', '?')}/{gate.get('checks', '?')}, exit {gate.get('exit', '?')} |")
    if contagem_gate and gate.get("checks") and contagem_gate != gate.get("checks"):
        linhas.append(f"| Denominador do gate | **divergente** | `.gate-contagem` diz {contagem_gate}, baseline diz {gate.get('checks')} |")
    for rid, texto_gate in [
        ("D2", "Isolamento e permissões"),
        ("E5", "Revisão independente"),
        ("I2", "Plataformas (Linux nativo)"),
    ]:
        r = por_id.get(rid, {})
        situacao = "atende" if r.get("estado") == "PASS" else "**não atende**"
        linhas.append(f"| {texto_gate} | {situacao} | {rid} = {r.get('estado', '?')} |")
    checks = dados.get("_checks") or {}
    if checks:
        ok_doc, n_doc = _todos_ok(checks, ("manifesto:", "indice", "links", "docs", "numeros", "ancoras"))
        ok_ev, n_ev = _todos_ok(checks, ("evidencias:",))
        linhas.append(f"| Manifests e documentação | {'atende' if ok_doc else '**não atende**'} | "
                      f"{n_doc} check(s) no último log do gate |")
        linhas.append(f"| Nenhuma alegação sem evidência | {'atende' if ok_ev else '**não atende**'} | "
                      f"{n_ev} check(s) de evidência no último log do gate |")
    else:
        linhas.append("| Manifests e documentação | **não verificável** | sem log de gate registrado |")
        linhas.append("| Nenhuma alegação sem evidência | **não verificável** | sem log de gate registrado |")
    linhas.append("")

    linhas += ["## O que este número não significa", ""]
    if pontos_abertos:
        linhas.append(f"- **Não significa 10/10.** Faltam {pontos_abertos} pontos, listados acima com o "
                      "que fecharia cada um.")
    else:
        linhas.append("- **Não significa 10/10 universal fora do perfil.** Os 47 requisitos estão aprovados "
                      "**no perfil declarado**; camada marcada como não testada continua sem prova.")
    nao_medidas = [c["camada"] for c in perfil if not c.get("medido")]
    if nao_medidas:
        linhas.append(f"- **Camadas não testadas:** {', '.join(nao_medidas)}. Elas não entram como aprovadas.")
    fora = (dados.get("_perfil") or {}).get("fora_do_perfil", {})
    if fora:
        av = fora.get("avaliacao_externa_de_produto", {})
        ad = fora.get("adocao_externa", {})
        bm = fora.get("benchmark_comparativo", {})
        linhas.append(f"- **Avaliação externa de produto:** {'feita' if av.get('feita') else 'não feita'} — {av.get('motivo', '—')}.")
        linhas.append(f"- **Adoção externa:** {ad.get('usuarios_alem_do_proprietario', 0)} usuário(s) além do proprietário — {ad.get('motivo', '—')}.")
        linhas.append(f"- **Benchmark comparativo:** {'feito' if bm.get('feito') else 'não feito'} — {bm.get('motivo', '—')}.")
    linhas += [""
        "## Próximos passos, em ordem de dependência", "",
    ]
    if abertos:
        for i, (_, r) in enumerate(sorted(abertos, key=lambda par: -par[1]["peso"]), 1):
            linhas.append(f"{i}. **{r['id']} — {r['nome']}** (peso {r['peso']}): {COMO_PROVAR.get(r['id'], 'ver item')}")
    else:
        linhas.append("Nenhum requisito obrigatório aberto. Trabalho restante é evolução, não certificação: "
                      "manter o gate verde a cada mudança e reabrir a matriz se o perfil mudar.")
    linhas.append("")
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gera o relatório de certificação")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    gerado = texto(carrega())
    if args.check:
        atual = ALVO.read_text(encoding="utf-8") if ALVO.is_file() else ""
        if atual != gerado:
            print(f"FALHA: {ALVO.name} divergiu das fontes estruturadas")
            return 1
        print(f"OK: {ALVO.name} em dia")
        return 0
    ALVO.write_text(gerado, encoding="utf-8")
    print(f"relatório escrito em {ALVO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
