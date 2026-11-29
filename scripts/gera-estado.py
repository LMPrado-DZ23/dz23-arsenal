#!/usr/bin/env python3
"""gera-estado.py -- o estado de execucao do Goal Master, com uma fonte e uma vista.

O Goal Master exige um estado estruturado por tarefa (fase, dependencia, criterio de aceite,
evidencia, ultimo comando, resultado, bloqueio, proxima acao) e que ele seja atualizado a cada
lote. Mantido a mao em Markdown, esse estado mente por omissao: a tarefa muda de estado num
lugar e a tabela do outro continua dizendo o que era verdade na rodada anterior.

Aqui `docs/execution-state.json` e a fonte e `docs/EXECUTION-STATE.md` e gerado. O validador
recusa tarefa sem criterio de aceite, tarefa CONCLUIDA sem evidencia, tarefa BLOQUEADA sem
causa, fase inexistente e estado fora do contrato -- as quatro formas de o registro voltar a
ser narrativa em vez de prova.

Uso:
    python scripts/gera-estado.py            # regenera a vista e imprime o resumo
    python scripts/gera-estado.py --check    # falha se a vista no disco divergir
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "docs" / "execution-state.json"
ALVO = RAIZ / "docs" / "EXECUTION-STATE.md"

ESTADOS_FASE = {"PENDENTE", "EM_ANDAMENTO", "CONCLUIDA", "BLOQUEADA"}
ESTADOS_TAREFA = {"PENDENTE", "EM_ANDAMENTO", "CONCLUIDA", "BLOQUEADA", "CANCELADA"}


class Invalido(ValueError):
    pass


def carrega() -> dict:
    if not FONTE.is_file():
        raise Invalido(f"fonte ausente: {FONTE.relative_to(RAIZ)}")
    try:
        return json.loads(FONTE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise Invalido(f"{FONTE.name} nao e JSON valido: {exc}") from exc


def valida(d: dict) -> None:
    fases = {f.get("id") for f in d.get("fases") or []}
    if not fases:
        raise Invalido("nenhuma fase declarada")
    if d.get("fase_atual") not in fases:
        raise Invalido(f"fase_atual {d.get('fase_atual')!r} nao existe na lista de fases")
    ids: set[str] = set()
    for t in d.get("tarefas") or []:
        tid = t.get("id")
        if not tid or tid in ids:
            raise Invalido(f"id de tarefa ausente ou repetido: {tid!r}")
        ids.add(tid)
        if t.get("fase") not in fases:
            raise Invalido(f"{tid}: fase {t.get('fase')!r} inexistente")
        estado = t.get("estado")
        if estado not in ESTADOS_TAREFA:
            raise Invalido(f"{tid}: estado {estado!r} fora do contrato")
        if not (t.get("aceite") or "").strip():
            raise Invalido(f"{tid}: sem criterio de aceite")
        if estado == "CONCLUIDA" and not (t.get("evidencia") or "").strip():
            raise Invalido(f"{tid}: CONCLUIDA sem evidencia")
        if estado == "BLOQUEADA" and not (t.get("bloqueio") or "").strip():
            raise Invalido(f"{tid}: BLOQUEADA sem causa")
    for b in d.get("bloqueios") or []:
        if not (b.get("descricao") or "").strip() or not (b.get("estado") or "").strip():
            raise Invalido("bloqueio sem descricao ou estado")


def _celula(valor) -> str:
    if valor is None or str(valor).strip() == "":
        return "—"
    return str(valor).replace("|", "\\|").replace("\n", " ").strip()


def vista(d: dict) -> str:
    tarefas = d.get("tarefas") or []
    feitas = sum(1 for t in tarefas if t["estado"] == "CONCLUIDA")
    linhas = [
        "# Estado de execução — dz23-arsenal",
        "",
        "> Gerado por `scripts/gera-estado.py` a partir de `docs/execution-state.json`.",
        "> **Não editar à mão** — edite o JSON e rode o script.",
        "",
        f"**Fase atual:** {d.get('fase_atual')} · **Progresso:** {feitas}/{len(tarefas)} tarefas concluídas · "
        f"atualizado em {d.get('atualizado_em', '?')}",
        "",
        f"**Próxima ação:** {d.get('proxima_acao', '—')}",
        "",
        f"Goal Master: `{d.get('goal_master', '?')}`",
        "",
    ]

    sessao = d.get("sessao") or {}
    amb = d.get("ambiente") or {}
    base = d.get("baseline") or {}
    linhas += ["## Sessão e ambiente", "", "| Item | Valor |", "|---|---|"]
    for rotulo, valor in [
        ("Harness", sessao.get("harness")),
        ("Agente", sessao.get("agente")),
        ("Rodada", f"{sessao.get('rodada', '?')}/{sessao.get('limite_rodadas', '?')}"),
        ("Branch", sessao.get("branch")),
        ("SO", amb.get("os")),
        ("PowerShell", amb.get("powershell")),
        ("Python", amb.get("python")),
        ("Git", amb.get("git")),
        ("Node", amb.get("node")),
        ("RAM", f"{amb.get('ram_gb', '?')} GB"),
        ("GPU", " + ".join(amb.get("gpu") or []) or "—"),
    ]:
        linhas.append(f"| {rotulo} | {_celula(valor)} |")

    linhas += ["", "## Baseline medido", "", "| Item | Valor |", "|---|---|"]
    gate = base.get("gate") or {}
    for rotulo, valor in [
        ("Commit", base.get("commit")),
        ("Gate", f"{gate.get('passaram', '?')}/{gate.get('checks', '?')}, exit {gate.get('exit', '?')}"),
        ("Log do gate", gate.get("log")),
        ("Skills", base.get("skills")),
        ("MCP", base.get("mcp")),
        ("Bundles", base.get("bundles")),
        ("Fontes de catálogo", base.get("fontes_catalogo")),
        ("Evals declarados", base.get("evals_declarados")),
        ("Evals executados", base.get("evals_executados")),
        ("Certificação", base.get("certificacao")),
    ]:
        linhas.append(f"| {rotulo} | {_celula(valor)} |")

    linhas += ["", "## Fases", "", "| Fase | Nome | Estado | Tarefas | Relatório |", "|---|---|---|---|---|"]
    for f in d.get("fases") or []:
        dobra = [t for t in tarefas if t["fase"] == f["id"]]
        ok = sum(1 for t in dobra if t["estado"] == "CONCLUIDA")
        linhas.append(
            f"| {f['id']} | {f['nome']} | {f['estado']} | {ok}/{len(dobra)} | {_celula(f.get('relatorio'))} |"
        )

    for fase in d.get("fases") or []:
        dobra = [t for t in tarefas if t["fase"] == fase["id"]]
        if not dobra:
            continue
        linhas += ["", f"### {fase['id']} — {fase['nome']}", "",
                   "| ID | Tarefa | Estado | Aceite | Evidência |", "|---|---|---|---|---|"]
        for t in dobra:
            linhas.append(
                f"| {t['id']} | {_celula(t.get('titulo'))} | {t['estado']} | {_celula(t.get('aceite'))} | "
                f"{_celula(t.get('evidencia'))} |"
            )

    linhas += ["", "## Bloqueios", ""]
    bloqueios = d.get("bloqueios") or []
    abertos = [b for b in bloqueios if not str(b.get("estado", "")).startswith("RESOLVIDO")]
    if not bloqueios:
        linhas += ["Nenhum bloqueio registrado.", ""]
    else:
        linhas += [f"{len(abertos)} bloqueio(s) aberto(s) de {len(bloqueios)} registrado(s). "
                   "Cada linha traz o comando e a saída que a encerrou ou o motivo do resíduo.", "",
                   "| ID | Bloqueio | Estado | Comando | Saída | Evidência |", "|---|---|---|---|---|---|"]
        for b in bloqueios:
            linhas.append(
                f"| {_celula(b.get('id'))} | {_celula(b.get('descricao'))} | {_celula(b.get('estado'))} | "
                f"{_celula(b.get('comando') or b.get('causa_historica') or b.get('causa'))} | "
                f"{_celula(b.get('saida') or b.get('residuo'))} | {_celula(b.get('evidencia'))} |"
            )
    linhas += [
        "",
        "## Contrato do registro",
        "",
        "- Tarefa `CONCLUIDA` sem evidência é recusada pelo validador; `BLOQUEADA` sem causa também.",
        "- Evidência é comando, saída, arquivo:linha ou commit — nunca intenção.",
        "- O estado não substitui o relatório de fase: ele diz onde estamos, o relatório diz o que foi",
        "  provado e o que sobrou.",
        "",
    ]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gera/valida o estado de execucao")
    ap.add_argument("--check", action="store_true", help="falha se a vista no disco divergir do JSON")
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

    texto = vista(dados)
    tarefas = dados.get("tarefas") or []
    feitas = sum(1 for t in tarefas if t["estado"] == "CONCLUIDA")
    resumo = f"estado: fase {dados.get('fase_atual')} · {feitas}/{len(tarefas)} tarefas concluídas"

    if args.check:
        atual = ALVO.read_text(encoding="utf-8") if ALVO.is_file() else ""
        if atual != texto:
            print(f"FALHA: {ALVO.name} divergiu de {FONTE.name} — rode sem --check")
            return 1
        print(f"OK: {ALVO.name} em dia · {resumo}")
        return 0

    ALVO.write_text(texto, encoding="utf-8")
    print(f"vista escrita em {ALVO.relative_to(RAIZ)}")
    print(resumo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
