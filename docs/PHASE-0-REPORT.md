# Fase 0 — Inventário e baseline

**Data:** 2026-11-28 · **Branch:** `local-arsenal` · **Commit base:** `9555046` · **Agente:** DSH (`lead`)

Objetivo da fase (Goal Master §19 e §23): abrir o diretório real, verificar Git e preservar mudanças,
reproduzir o quality gate com a `.venv` e log persistente, auditar contratos antes de editar, gerar
baseline e plano rastreável. Nada nesta fase altera comportamento de skill instalada.

## 1. Ambiente reconfirmado

| Item | Medido | Como |
|---|---|---|
| SO | Microsoft Windows NT 10.0.26300.0 | `[System.Environment]::OSVersion` |
| PowerShell | 7.7.0 | `$PSVersionTable` |
| Python | 3.12.10 em `.venv` · jsonschema 4.23.0 | `.venv\Scripts\python.exe --version` |
| Git | 2.56.0.windows.4 | `git --version` |
| Node | v26.13.1 | `node --version` |
| RAM | 63,8 GB | `Win32_ComputerSystem.TotalPhysicalMemory` |
| GPU | Intel UHD 630 **e** NVIDIA T600 4 GB | `Win32_VideoController` |

O ambiente confere com o histórico do Goal Master. A T600 existe de fato — a primeira consulta a
`Win32_VideoController` devolveu só a Intel porque retornei `-First 1`; o campo de 4 GB é o da NVIDIA.

## 2. Git e preservação

Antes desta fase a árvore tinha 16 arquivos modificados e 2 caminhos não rastreados (skill
`dz23-penteste` v0.1.0 e sua doc de fase). Nada foi descartado.

| Commit | O que é |
|---|---|
| `8ed9244` | correção do isolamento de ambiente na suíte da MCP (bloqueio do gate) |
| `9555046` | baseline da skill `dz23-penteste` v0.1.0 + manifestos regenerados |

`git status` limpo depois de `9555046`. **Nenhum push, merge ou deploy.**

## 3. Quality gate

```
comando: .venv\Scripts\python.exe scripts/quality-gate.py
resultado: 118/118 checks, exit 0
duração: 22:36:52 → 22:42:50 (6 min, incluindo a prova cp1252 que roda o gate de novo por dentro)
log: docs/evidence/2026-11-28-gate-baseline-F0.log
sha256 registrado no fim do próprio log: 6b4c3658d5c2755aab979e46b2c46589e70a8ad876db6cb7836b23b6a0e0bb92
```

O hash é gravado dentro do log, então cobre o conteúdo anterior a essa linha — hash do arquivo
inteiro seria autorreferência. Para conferir o resto, basta recomputar sobre as linhas
acima da última.

O baseline histórico citado no Goal Master era 109/118 com 9 falhas. Duas continuavam abertas e
foram fechadas nesta fase.

### 3.1 Bloqueio corrigido — suíte da MCP media a máquina, não o pacote

- **Problema:** `mcp:subagents-selftest` com 9 testes vermelhos de 293; `gate:autoteste-encoding-cp1252`
  em cascata (aquela prova exige o gate verde e encontrava a falha real).
- **Causa raiz:** `DZ23_PROVIDERS` declarada no nível **User** do Windows injeta provedores do operador
  nos testes que montam registro a partir do processo — `test/account-providers-430.test.js:85`
  (`providerRegistry(process.env)`). O registro passa a exigir `DZ23_<NOME>_BASE_URL` e estoura na
  construção.
- **Correção:** `test/ambient-guard.js` remove `DZ23_*` antes dos testes, carregado por `--import` no
  `package.json` e em `scripts/selftest-subagents-mcp.py`, mais `test/isolation.test.js` como regressão.
- **Impacto medido:** 283 pass/9 fail → **295 pass/0 fail** com o ambiente hostil presente; gate
  116/118 → **118/118**.
- **Resultado:** commit `8ed9244`; `PUBLIC_FILES.json` regenerado (151 arquivos) porque o auditor de
  publicação compara git-tracked com a allowlist.

## 4. Inventário medido

| Item | Número | Fonte |
|---|---|---|
| Skills | 20 | `git ls-files skills/` · INDEX.md |
| MCP | 2 | `mcp/` |
| Bundle | 1 | `bundle/dz23-dsh-agency` (88 agentes) |
| Fontes de catálogo | 39 | `catalog/catalog.json` |
| Checks do gate | 118 | `.gate-contagem` |
| Evals declarados | 162 | INDEX.md · ledger |
| Evals executados | 73 | ledger |
| Scripts de skill exercitados | 27 | check `skills:scripts-executados` |

## 5. Mapa de dependências (fonte → artefato → verificador)

```
catalog/catalog.json ─┬→ catalog/CATALOG.md
                      ├→ THIRD-PARTY.md          (gera-catalog.py)
                      └→ LICENSE-MATRIX.md              │
security/permissoes.json ─→ security/PERMISSIONS.md     │ (gera-permissoes.py)
mcp/*/package.json ───────→ supply-chain/sbom.json + SBOM.md (gera-sbom.py)
skills/*/ ────────────────→ skills/README.md          (gera-indice-skills.py)
skills/*/ ────────────────→ INDEX.md, arsenal.json    (build-manifest.py)
docs/certification.json ──→ docs/CERTIFICATION-MATRIX.md (gera-certificacao.py)
docs/execution-state.json → docs/EXECUTION-STATE.md   (gera-estado.py)
```

Cada seta tem um `--check` no gate: editar o artefato à mão quebra o CI. O gate é o guarda-chuva
(validação por skill, evals, estrutura, links, higiene de docs, números, licenças, segredos, cópias,
SBOM, catálogo, permissões, instalador, replay e os autotestes negativos) e roda offline em Windows e
Ubuntu no CI.

## 6. Documentos defasados encontrados

| Documento | Defeito | Ação |
|---|---|---|
| `ARCHITECTURE.md` | dizia 109 verificadores, 18 skills, 35 fontes | corrigido para 118, 20 e 39; acrescentada a seção dos dois geradores novos |
| `matriz-de-requisitos.md` | tabela de mandato anterior (109/109, 18 skills), sem os requisitos do Goal Master atual | marcado como histórico; a régua vigente passa a ser `docs/CERTIFICATION-MATRIX.md` |
| `docs/quality-loop/state.md` | estado de execução de 2026-11-18, de outro plano | preservado como histórico; o estado corrente é `docs/EXECUTION-STATE.md` |

## 7. Bloqueios históricos reconfirmados

| Bloqueio | Verificação | Estado hoje |
|---|---|---|
| Docker engine indisponível | `docker version` → CLI 29.9.3, servidor falha em `npipe:////./pipe/dockerDesktopLinuxEngine` | **ABERTO** — bloqueia sandbox de contêiner e testes de instalação em imagem |
| Dependências MCP ausentes | `mcp/pentagi-mcp/package.json` declara `@modelcontextprotocol/sdk`, `undici`, `zod`; `node_modules` ausente | **ABERTO** — não afeta `dz23-subagents` (zero dependências, 296 testes passam) |
| PID 14220 | `Get-Process -Id 14220` | **ENCERRADO** — processo não existe; nada foi morto |
| REA | `rea --version` → 6.10.1 | **PARCIAL** — binário presente; engines (Ghidra/JADX) não verificados nesta rodada |
| Evals de agente | ledger: 73 de 162 | **ABERTO** — declarado não é executado |

## 8. Artefatos criados nesta fase

| Arquivo | Papel |
|---|---|
| `docs/execution-state.json` | fonte do estado: fase, tarefa, dependência, aceite, evidência, bloqueio, próxima ação |
| `docs/EXECUTION-STATE.md` | vista gerada por `scripts/gera-estado.py` |
| `docs/certification.json` | fonte dos 100 pontos em requisitos com peso fixo |
| `docs/CERTIFICATION-MATRIX.md` | vista gerada por `scripts/gera-certificacao.py` |
| `docs/evidence/2026-11-28-gate-baseline-F0.log` | log persistente do gate, com commit e exit code |
| `scripts/gera-estado.py`, `scripts/gera-certificacao.py` | geradores com `--check` e validação de contrato |
| `docs/fontes-externas.json` + `scripts/verifica-fontes.py` | medição das 28 fontes (licença, arquivamento, push, HEAD) |
| `docs/absorcao-decisoes.json` + `scripts/gera-absorcao.py` | julgamento por fonte e gerador da matriz de absorção |
| `docs/TECHNOLOGY-ABSORPTION-MATRIX.md` | matriz das 28 fontes: fato medido e decisão separados |
| `docs/matriz-congelada.json` | sha256 da matriz de certificação no congelamento |
| `docs/DECISIONS.md` | índice de ADRs (ADR-0001 a ADR-0005) |
| `docs/RESOURCE-PROFILE.md` | perfil medido da máquina e limites do §28 |

Os dois geradores recusam o documento inválido em vez de escrevê-lo: peso que não soma 100, nota
incompatível com o estado, tarefa concluída sem evidência, tarefa bloqueada sem causa.

## 9. Certificação inicial — MATRIX-v2.0

**18/100**, com a decomposição fixa do §25 (47 itens binários, pesos travados por validador e hash de
congelamento em `docs/matriz-congelada.json`). Item parcial não existe: estado ≠ PASS vale zero.

| Dimensão | Peso | Pontos | Itens aprovados |
|---|---|---|---|
| A Arquitetura | 10 | 3 | A2 |
| B Orquestração | 15 | 0 | — |
| C Capacidades | 15 | 0 | — |
| D Segurança e isolamento | 15 | 4 | D3, D5 |
| E Testes e revisão | 15 | 6 | E1, E3 |
| F Qualidade | 10 | 2 | F1 |
| G Performance | 5 | 0 | — |
| H Memória | 5 | 0 | — |
| I Compatibilidade | 5 | 0 | — |
| J Documentação e instalação | 5 | 3 | J1, J3 |

As 47 lacunas, com peso e critério, estão em `docs/CERTIFICATION-MATRIX.md`. Os maiores blocos em
aberto: orquestração (B, 15), capacidades (C, 15) e segurança de isolamento (D1, D2, D4, D6 = 11).

## 10. As 28 fontes externas (§5)

`docs/fontes-externas.json` mede cada uma pela API do GitHub e por `git ls-remote` (licença SPDX,
arquivamento, último push, commit HEAD); `docs/TECHNOLOGY-ABSORPTION-MATRIX.md` aplica o julgamento,
lido de `docs/absorcao-decisoes.json`. Resultado da medição de 2026-11-28:

- **27 ATIVO**, **1 ARQUIVADO** (`bytedance/UI-TARS-desktop`, confirmado pela API).
- **0 VENDORED / 0 NATIVE_IMPLEMENTED**: nada de terceiro foi incorporado ao repositório.
- 4 `ADAPTED` (acervo/ideia já virou artefato próprio com validador no gate), 4 `OPTIONAL_ADAPTER`,
  19 `REFERENCE_ONLY`, 1 `BLOCKED` (RAEA, licença `NOASSERTION`).

Conflitos verificados: **ARTEX não está removido** (push em 2026-11-28, AGPL-3.0) — a restrição real é
de licença, não de disponibilidade; **UI-TARS arquivado** confirmado; **três fontes** devolvem licença
`NOASSERTION` (raptor, raea, app-store-compliance), o que bloqueia incorporação até leitura do texto
jurídico.

## 11. O que esta fase não prova

- Nada sobre o CI remoto: o gate foi executado local. O CI do GitHub não foi disparado nem lido.
- Nada sobre os 89 evals não executados: seguem `NOT_TESTED`.
- Nada sobre isolamento de execução (D2) nem circuit breaker (B4): não existem no código hoje.
- Nada sobre comportamento das 28 fontes: a matriz mede metadados públicos (licença, arquivamento,
  push, HEAD), não o funcionamento de cada ferramenta. Nenhuma foi executada.

## 12. Decisões autônomas tomadas nesta fase

1. Commitar a skill `dz23-penteste` que estava na árvore sem commit — era o baseline real e deixá-la
   solta contaminaria qualquer diff posterior.
2. Gerar `CERTIFICATION-MATRIX.md` e `EXECUTION-STATE.md` por script em vez de escrever tabela à mão —
   documento de estado mantido a mão apodrece na primeira rodada.
3. Regenerar `PUBLIC_FILES.json` ao mexer no pacote MCP — sem isso o auditor de publicação reprova
   depois, com o commit já feito.
4. Substituir a decomposição própria (v1) pela decomposição fixa do §25 na chegada do Goal Master v2.0.
   A v1 pontuava `PARTIAL`; o §25 exige item binário, então a nota caiu de 57 para 18 — queda de régua,
   não de trabalho.
5. Não incorporar nenhuma das 28 fontes nesta fase (ADR-0004): licença ilegível e serviço copyleft não
   entram no repo MIT.

## 13. Definition of Done de F0 (§26)

| Critério de F0 | Evidência | Estado |
|---|---|---|
| Baseline datada | gate 118/118 com log, data e commit em `docs/evidence/` | PASS |
| Inventário das 28 fontes com status verificado ou indisponibilidade registrada | `docs/fontes-externas.json` + matriz | PASS |
| Matriz congelada | `docs/matriz-congelada.json` com sha256 e validador de pesos | PASS |
| Ambiente e gate reproduzíveis | ambiente medido; comando do gate documentado com exit code | PASS |
| Falhas existentes rastreadas | 47 itens da matriz com estado; 5 bloqueios no estado de execução | PASS |
| Bloqueios críticos de fundação resolvidos | os 2 bloqueios do gate corrigidos (`8ed9244`); Docker segue externo e registrado | PASS condicional |

O Docker engine fora do ar (B-04) não bloqueia F1 — bloqueia sandbox de contêiner e parte de F4/F8.
Está registrado com comando e saída, sem maquiar como resolvido.

## Próxima ação

F1: mapear os 11 estados do §7 sobre os estados reais do núcleo, implementar allowlist de ferramentas
por agente (B7) e escrever o teste de DAG com ordem provada (B1) — os três itens de maior peso que
dependem só de código nosso.

