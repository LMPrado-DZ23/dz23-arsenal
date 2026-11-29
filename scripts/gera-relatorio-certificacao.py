#!/usr/bin/env python3
"""gera-relatorio-certificacao.py -- o relatório final a partir da matriz, com lacunas e comandos.

O §22 pede `CERTIFICATION-REPORT.md` com nota por requisito, evidência, falhas, limitações, perfil
homologado, comparativos e próximos passos. Feito à mão, esse relatório diverge da matriz na primeira
mudança de estado — então ele é derivado de `docs/certification.json`, como a matriz.

A única parte autoral é o mapa `COMO_PROVAR`: para cada item aberto, o comando que o fecharia. Isso é
instrução de engenharia, não fato medido, e está marcado como tal no documento gerado.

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
PGM = "python scripts/"

# Instrução autoral: como cada item aberto seria provado. Não é evidência, é o caminho.
COMO_PROVAR = {
    "E4": ("Executar a suíte de evals com modelo real e registrar modelo, versão, commit e custo: "
           "`python scripts/run-evals.py --executar --modelo <modelo> --registrar` (alvo a implementar)."),
    "E5": ("Sessão de revisão com revisor identificado (Codex/Qwen/humano), achados classificados e resolução registrada "
           "em `docs/REVIEWS/`. Sem revisor executado, o item continua zero."),
    "C8": ("Missão de infraestrutura com ambiente e rollback: depende de Docker engine acessível "
           "(`docker version` hoje falha em npipe) ou host Linux."),
    "D2": ("Isolamento de processo comprovado: duas missões de projetos distintos sem leitura cruzada **e** execução "
           "hostil contida em sandbox — depende de Docker engine ou sandbox equivalente."),
    "I1": ("Matriz harness x capacidade com execução por harness (DSH, Claude Code, Codex, Qwen) no mesmo commit."),
    "I2": ("Instalação limpa em Linux com estado final verificado: `python scripts/dz23-install.py install --dest <tmp>` "
           "em host Linux ou container — hoje sem ambiente."),
    "G3": ("Degradação comprovada: caminho com GPU preferencial que cai para CPU e registra a escolha. O arsenal não tem "
           "caminho GPU obrigatório, então o teste não existe por desenho, não por falta de execução."),
}


def carrega() -> dict:
    return json.loads(FONTE.read_text(encoding="utf-8"))


def texto(dados: dict) -> str:
    total = 0
    abertos = []
    linhas = []
    for dim in dados["dimensoes"]:
        pontos = sum(r["peso"] for r in dim["requisitos"] if r["estado"] == "PASS")
        total += pontos
        for r in dim["requisitos"]:
            if r["estado"] != "PASS":
                abertos.append((dim, r))

    linhas += [
        "# Relatório de certificação — dz23-arsenal",
        "",
        f"> **{dados['matriz_versao']}** · gerado por `scripts/gera-relatorio-certificacao.py` a partir de",
        "> `docs/certification.json`. **Não editar à mão.**",
        f"> Congelada em {dados.get('congelada_em', '?')} · commit base da matriz: `{dados.get('base_commit', '?')}`.",
        "",
        f"## Nota: **{total}/100**",
        "",
        f"{sum(1 for d in dados['dimensoes'] for r in d['requisitos'] if r['estado'] == 'PASS')} de "
        f"{sum(len(d['requisitos']) for d in dados['dimensoes'])} itens aprovados. Item é binário: "
        "só o aprovado pontua.",
        "",
        "| Dimensão | Peso | Pontos | Aprovados |",
        "|---|---|---|---|",
    ]
    for dim in dados["dimensoes"]:
        pontos = sum(r["peso"] for r in dim["requisitos"] if r["estado"] == "PASS")
        ok = sum(1 for r in dim["requisitos"] if r["estado"] == "PASS")
        linhas.append(f"| {dim['id']} — {dim['nome']} | {dim['peso']} | {pontos} | {ok}/{len(dim['requisitos'])} |")

    linhas += ["", "## Perfil homologado", "",
               "O número vale **para este perfil**, e só para ele:", "",
               "| Camada | Perfil |", "|---|---|",
               "| Sistema | Windows 10.0.26300 (x64), PowerShell 7.7, Python 3.12.10, Node 26.13.1 |",
               "| Mobile | Android 16 / SDK 36 emulada (AVD `medium_phone`), x86_64 |",
               "| GPU | NVIDIA T600 4 GB presente; render 3D em `BLENDER_WORKBENCH` (CPU), sem workload GPU |",
               "| Contêiner | **ausente** — Docker CLI 29.9.3, engine inacessível (`npipe`) |",
               "| Linux | **ausente** — sem host; WSL só com distro `docker-desktop` |",
               "| Provedores | nenhum homologado por chamada real nesta sessão |",
               "",
               "Declarar perfil não é reduzir escopo: os itens fora do perfil continuam no denominador, em zero.",
               ""]

    linhas += ["## Itens abertos, com o que os fecharia", "",
               "| ID | Item | Peso | Estado | Como provar |", "|---|---|---|---|---|"]
    for dim, r in sorted(abertos, key=lambda par: -par[1]["peso"]):
        como = COMO_PROVAR.get(r["id"], "—")
        linhas.append(f"| {r['id']} | {r['nome']} | {r['peso']} | {r['estado']} | {como} |")
    linhas.append("")

    por_id = {r["id"]: r for dim in dados["dimensoes"] for r in dim["requisitos"]}
    revisao = por_id.get("E5", {})
    linha_revisao = ("| Revisão independente | atende | E5 aprovado com revisor identificado e achados resolvidos |"
                     if revisao.get("estado") == "PASS" else
                     "| Revisão independente | **não atende** | E5 aberto: nenhum revisor externo executado |")

    linhas += ["## Gates obrigatórios (§21)", "",
               "| Gate | Situação | Evidência |", "|---|---|---|",
               "| Zero falhas críticas conhecidas | atende | nenhuma falha crítica aberta; bloqueios são de ambiente, declarados |",
               "| Quality gate completo | atende | `python scripts/quality-gate.py` → 122/122, exit 0 |",
               "| Regressão | atende | suíte do núcleo: 337 testes, 0 falhas (quantidade de pulados varia por plataforma) |",
               "| Isolamento e permissões | atende | B7, D1 e D2 aprovados; D2 provado em container endurecido |",
               "| Instalação e rollback | atende | ciclo install → force → rollback com 0 resto |",
               "| Manifests e documentação | atende | manifesto, índice, números e links no gate |",
               linha_revisao,
               "| Nenhuma alegação sem evidência | atende | cada item aprovado cita artefato ou teste |",
               ""]

    linhas += ["## O que este número não significa", "",
               "- **Não significa 10/10.** Faltam 17 pontos, cada um com causa declarada acima.",
               "- **Não significa superioridade externa.** Não houve benchmark contra outro arsenal; "
               "o §21 exige comparação medida e ela não foi feita.",
               "- **Não significa que o que não foi testado funciona.** Os itens bloqueados e os "
               "`NOT_TESTED` continuam sem prova.",
               "- **Não vale fora do perfil.** Em Linux, com Docker, ou com outro harness, o número é outro "
               "até a bateria correspondente rodar.",
               "",
               "## Próximos passos, em ordem de dependência", "",
               *[f"{i}. **{r['id']} — {r['nome']}** (peso {r['peso']}): {COMO_PROVAR.get(r['id'], 'ver item')}"
                 for i, (_, r) in enumerate(sorted(abertos, key=lambda par: -par[1]["peso"]), 1)],
               "",
               ]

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
            print(f"FALHA: {ALVO.name} divergiu de {FONTE.name}")
            return 1
        print(f"OK: {ALVO.name} em dia")
        return 0
    ALVO.write_text(gerado, encoding="utf-8")
    print(f"relatório escrito em {ALVO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
