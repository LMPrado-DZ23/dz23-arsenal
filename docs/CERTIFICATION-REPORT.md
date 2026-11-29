# Relatório de certificação — dz23-arsenal

> **MATRIX-v2.0** · gerado por `scripts/gera-relatorio-certificacao.py` a partir de
> `docs/certification.json`, `docs/perfil-ambiente.json` e `docs/mandato/autorizado.json`.
> **Não editar à mão.** Toda afirmação de estado abaixo é derivada desses arquivos.

> Mandato: `DZ23_Arsenal_GOAL_MASTER_v2_FINAL.txt` · sha256 `d65142e83044f62a…` · adendo sha256 `50ef23248275db12…`

## Nota: **98/100**

46 de 47 requisitos aprovados. Item é binário: só o aprovado pontua.

| Dimensão | Peso | Pontos | Aprovados |
|---|---|---|---|
| A — Arquitetura | 10 | 10 | 4/4 |
| B — Orquestração | 15 | 15 | 7/7 |
| C — Capacidades | 15 | 15 | 8/8 |
| D — Segurança e isolamento | 15 | 15 | 6/6 |
| E — Testes e revisão | 15 | 15 | 5/5 |
| F — Qualidade | 10 | 10 | 5/5 |
| G — Performance | 5 | 5 | 3/3 |
| H — Memória | 5 | 5 | 3/3 |
| I — Compatibilidade | 5 | 3 | 2/3 |
| J — Documentação e instalação | 5 | 5 | 3/3 |

## Perfil homologado

O número vale **para este perfil**, e só para ele. Cada linha é um fato medido, com o
artefato onde foi medido:

| Camada | Medido | Situação | Evidência |
|---|---|---|---|
| Sistema | Windows 10.0.26300 (x64) | medido | `docs/PHASE-0-REPORT.md` |
| Mobile | Android 16 / SDK 36 emulado (AVD medium_phone, x86_64) | medido | `docs/evidence/mobile/` |
| iOS | NOT_TESTED — host sem macOS/Xcode | **não testado** | `docs/PHASE-4-REPORT.md` |
| Contêiner | Docker 29.9.3, engine Linux ativa (6 CPU, 31,3 GiB) | medido | `docs/evidence/docker/execucao-2026-11-29.log` |
| Linux nativo | NOT_TESTED — só container Alpine 3.20, não host Linux | **não testado** | `docs/evidence/instalacao/ciclo-rollback.json` |
| GPU | NVIDIA T600 4 GB presente; render 3D em BLENDER_WORKBENCH (CPU) | medido | `docs/evidence/3d/laudo.json` |
| Browser | Playwright sobre fixture local (Chromium do MCP) | medido | `docs/evidence/ui/laudo-e2e.json` |
| Provedores | codex OK; claude sem crédito semanal; qwen sem autenticação | medido | `docs/evals/` |
| Harnesses | 4 de 4 declarados com prova (Claude Code, DSH, Cursor, Codex) | medido | `docs/evidence/harness/` |

Declarar perfil não é reduzir escopo: requisito fora do perfil continua no denominador, em zero.

## Requisitos abertos, com o que os fecharia

| ID | Item | Peso | Estado | Como provar |
|---|---|---|---|---|
| I2 | Plataformas e perfis | 2 | NOT_TESTED | Instalação limpa em Linux com estado final verificado. |

## Gates obrigatórios (§21)

| Gate | Situação | Evidência |
|---|---|---|
| Zero falhas críticas conhecidas | atende | 0 aberta(s), 1 encerrada(s) — `docs/falhas-criticas.json` |
| Quality gate completo | atende | `125/125`, exit 0 · log `docs/evidence/gate-20261129T084738Z.log` |
| Isolamento e permissões | atende | D2 = PASS |
| Revisão independente | atende | E5 = PASS |
| Plataformas (Linux nativo) | **não atende** | I2 = NOT_TESTED |
| Manifests e documentação | atende | 8 check(s) no último log do gate |
| Nenhuma alegação sem evidência | atende | 2 check(s) de evidência no último log do gate |

## O que este número não significa

- **Não significa 10/10.** Faltam 2 pontos, listados acima com o que fecharia cada um.
- **Camadas não testadas:** iOS, Linux nativo. Elas não entram como aprovadas.
- **Avaliação externa de produto:** não feita — revisão de código por agente identificado não é avaliação de produto por terceiro.
- **Adoção externa:** 0 usuário(s) além do proprietário — nenhum usuário externo registrado.
- **Benchmark comparativo:** não feito — não houve comparação medida contra outro arsenal.
## Próximos passos, em ordem de dependência

1. **I2 — Plataformas e perfis** (peso 2): Instalação limpa em Linux com estado final verificado.
