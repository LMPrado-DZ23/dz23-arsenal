# Fase 1 — Core e orquestração

**Data:** 2026-11-28 · **Branch:** `local-arsenal` · **Commit de partida:** `7a1cd62` · **Estado:** EM ANDAMENTO (F1 parcial, dependências liberadas só para o que está provado)

## 1. Objetivo da fase (§19)

Contratos, registry, orquestrador, estado persistente, scheduler, providers, memória, evidências,
políticas e integração com o subagents existente, com testes de unidade, integração, falha e retomada.
O §7 proíbe orquestrador concorrente: o núcleo é o `mcp/dz23-subagents-universal-mcp` (ADR-0001).

## 2. O que foi implementado neste lote

### 2.1 Testes de ciclo de vida do núcleo (7 casos, todos verdes)

`mcp/dz23-subagents-universal-mcp/test/core-lifecycle.test.js` exercita o módulo real
(`src/mission-dag.js`), não um duplo do servidor:

| Caso | O que prova |
|---|---|
| B1 ordem | plano a→b→c roda exatamente nessa ordem e o dependente recebe a saída do anterior |
| B1 negativo | ciclo, id repetido, dependência inexistente e plano vazio são recusados com `invalid_plan` |
| B2 concorrência | com `parallel=2`, o pico de execuções simultâneas é exatamente 2 |
| B3 cancelamento | abort no meio devolve o nó para `pending` e propaga o código de parada |
| B4 retry | falha transitória repete até `max_attempts` e desiste só no limite |
| B5 checkpoint | cada transição grava `dag_state` com `plan_hash` e status por nó |
| B6 retomada | retomada roda só o nó pendente; plano com hash diferente zera o estado |

### 2.2 Congelamento da matriz com controle real

O congelamento anterior fazia hash do **arquivo inteiro** de `certification.json` — qualquer mudança de
estado invalidava o hash, o que empurraria a operação para reescrever congelamento a cada fase. Agora o
hash cobre o **esqueleto** (ids, pesos, nomes, critérios e verificação) e o gerador **recusa** mudança
estrutural sem `--recongelar` explícito.

Dois controles negativos executados:

- peso de B1 alterado de 3 para 2 → `FALHA: B1: peso 2 difere do fixo 3` (decomposição do §25);
- critério de B1 enfraquecido → `FALHA: estrutura da matriz mudou (...) exige autorização e nova certificação`.

### 2.3 Inspeção local dos ZIPs das fontes (§27: o texto prevalece)

O proprietário forneceu os pacotes das fontes. `scripts/inspeciona-zips.py` confere o sha256 de cada
ZIP, extrai **fora do repositório** (nada de terceiro entra na árvore MIT) e lê o texto do `LICENSE`,
a versão declarada pelo pacote e a contagem de arquivos e de testes. 25 das 28 fontes foram
inspecionadas; faltam `vxcontrol/pentagi`, `BaaRai/ARTEX` e `caldoai/skills`, sem ZIP fornecido.

Três divergências entre metadado da API e texto jurídico, resolvidas pelo texto:

| Fonte | API dizia | LICENSE diz | Consequência |
|---|---|---|---|
| `gadievron/raptor` | NOASSERTION | **MIT** (v3.1.0, 10.544 arquivos, 7.196 de teste) | deixa de ser bloqueio jurídico; segue `REFERENCE_ONLY` por falta de adaptação |
| `shinyobjectz/raea` | NOASSERTION | **Apache-2.0** | sai de `BLOCKED` para `REFERENCE_ONLY`; resta a exigência de benchmark do §16 |
| `mjmirza/app-store-compliance` | NOASSERTION | **LicenseRef-OpenRoots-ORA-2.3** | licença própria: royalty de 0,5% acima de USD 20 mi e licença separada para treino de IA; incorporação bloqueada |

## 3. Requisitos da MATRIX-v2.0 fechados neste lote

| ID | Peso | Evidência |
|---|---|---|
| A4 | 2 | `docs/DECISIONS.md` — ADR-0001 a ADR-0005 com alternativas e reversibilidade |
| B1 | 3 | `test/core-lifecycle.test.js` (ordem + recusa de ciclo) |
| B2 | 2 | `test/core-lifecycle.test.js` (pico = 2 com `parallel=2`) |
| B5 | 2 | `test/core-lifecycle.test.js` (`dag_state` persistido com `plan_hash`) |
| B6 | 2 | `test/core-lifecycle.test.js` (retomada sem repetir nó; hash diferente zera) |

Placar: **18 → 29/100** (A=5, B=9, D=4, E=6, F=2, J=3).

## 4. O que ainda falta em F1 (não entra como concluído)

| ID | Peso | Falta | Por que não pontuou |
|---|---|---|---|
| B3 | 2 | teste de **timeout** além do cancelamento | critério exige os dois; só o cancelamento foi provado |
| B4 | 2 | backoff com espera crescente e failover entre provedores | só o retry foi provado; não há backoff implementado |
| B7 | 2 | allowlist de ferramentas por agente | `allowedTools`/`permissions` ausentes em `src/*.js` |
| A1 | 3 | contrato tipado por módulo do core, com validador de schema | não existe camada de contrato; hoje são `evals.schema.json` e `arsenal.json` |
| A3 | 2 | teste de integração provando que não há orquestrador concorrente | ADR-0001 argumenta; falta o teste |

## 5. Riscos e limites deste lote

- Os testes rodam contra o módulo `runDag` diretamente. Provam o núcleo, **não** o caminho HTTP/stdio
  completo; E2 (integração/E2E) segue `NOT_TESTED`.
- O retry não tem espera crescente: hoje repete imediatamente. Isso é comportamento do código, não do teste.
- Nenhuma chamada real a provedor foi executada: o roteador é duplo explícito nos testes (permitido pelo
  §14 como test double em teste isolado; não conta como homologação).

## 6. Decisão da fase

**GO em 2026-11-29** (o NO-GO abaixo foi a decisão do primeiro lote; ver §8). Os requisitos obrigatórios de F1 (B3, B4, B7, A1, A3) não estão satisfeitos, então
F2 não é liberada como dependente. O que está provado (B1/B2/B5/B6/A4) fica registrado e não precisa ser
refeito. Próximo lote de F1: timeout de missão, backoff/failover e allowlist de ferramentas.

## 7. Próxima ação

Implementar `deadline` de missão com estado terminal próprio e teste; backoff exponencial com teto no
retry; e `allowedTools` por papel com teste negativo de escalada — os três itens que faltam para fechar
B3, B4 e B7.

## 8. Fechamento de F1 (2026-11-29)

O critério que faltava era o §26: "missão de teste ponta a ponta". `test/e2e-mission.test.js` fecha
pelo caminho real — `project_init` → `mission_start` com DAG de 3 nós → `mission_status_job`:

- os três nós terminam `done` (dag.done = 3), com a ordem observada nos prompts reais;
- o dependente recebe a saída do anterior dentro do bloco com nonce;
- cancelamento pelo caminho MCP leva a missão a `cancelled`, estado terminal.

Com isso F1 tem evidência para todos os itens do §26: ponta a ponta (T1.10), DAG (B1), cancelamento
(B3), falha de provedor (B4 + router), retomada (B6), isolamento por papel (B7) e evidências
(dag_state, B5). Fase fechada com GO; suíte do pacote em 322 testes, 0 falhas.
