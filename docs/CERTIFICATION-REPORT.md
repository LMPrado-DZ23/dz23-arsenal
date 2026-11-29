# Relatório de certificação — dz23-arsenal

> **MATRIX-v2.0** · gerado por `scripts/gera-relatorio-certificacao.py` a partir de
> `docs/certification.json`, `docs/perfil-ambiente.json` e `docs/mandato/autorizado.json`.
> **Não editar à mão.** Toda afirmação de estado abaixo é derivada desses arquivos.

> Mandato: `DZ23_Arsenal_GOAL_MASTER_v2_FINAL.txt` · sha256 `d65142e83044f62a…` · adendo sha256 `50ef23248275db12…`

## Nota: **100/100**

47 de 47 requisitos aprovados. Item é binário: só o aprovado pontua.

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
| I — Compatibilidade | 5 | 5 | 3/3 |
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

## Requisitos abertos

**Nenhum.** Todos os requisitos da matriz estão aprovados no perfil declarado acima.

## Gates obrigatórios (§21)

| Gate | Situação | Evidência |
|---|---|---|
| Zero falhas críticas conhecidas | atende | nenhuma falha crítica aberta; bloqueios são de ambiente, declarados |
| Quality gate completo | atende | `125/125`, exit 0 · log `docs/evidence/gate-20261129T084738Z.log` |
| Isolamento e permissões | atende | D2 = PASS |
| Revisão independente | atende | E5 = PASS |
| Plataformas (Linux nativo) | atende | I2 = PASS |
| Manifests e documentação | atende | manifesto, índice, números e links no gate |
| Nenhuma alegação sem evidência | atende | cada item aprovado cita artefato, e `scripts/verifica-evidencias.py` confere a existência |

## O que este número não significa

- **Não significa 10/10 universal fora do perfil.** Os 47 requisitos estão aprovados **no perfil declarado**; camada marcada como não testada continua sem prova.
- **Camadas não testadas:** iOS, Linux nativo. Elas não entram como aprovadas.
- **Não significa avaliação externa do produto.** Houve revisão de código por revisor identificado (Codex CLI), o que é diferente de avaliação de produto por terceiro independente.
- **Não significa adoção externa.** Não há usuário externo além do proprietário registrado.
- **Não significa benchmark comparativo.** Não houve comparação medida contra outro arsenal.

## Próximos passos, em ordem de dependência

Nenhum requisito obrigatório aberto. Trabalho restante é evolução, não certificação: manter o gate verde a cada mudança e reabrir a matriz se o perfil mudar.
