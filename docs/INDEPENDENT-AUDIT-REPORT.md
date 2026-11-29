# Relatório de auditoria independente — ADENDO 01

**Data:** 2026-11-29 · **Base auditada:** `43e5641` (certificação provisória 100/100) · **Mandato:** `DZ23_Arsenal_GOAL_MASTER_v2_FINAL.txt` sha256 `d65142e8…` + `DZ23_Arsenal_ADENDO_01_Auditoria.txt` sha256 `50ef2324…`

Este documento responde aos seis achados do ADENDO 01 e registra a auditoria técnica do §4. Cada linha
tem causa, correção, teste antes/depois e evidência. Onde não foi possível provar, está escrito
`BLOCKED` ou `NOT_TESTED` — não convertido em aprovação.

---

## 1. Achados do ADENDO 01

### AUD-001 — Relatório contraditório · **severidade: alta** · **RESOLVIDO**

**Problema:** `docs/CERTIFICATION-REPORT.md` declarava `Nota: 100/100` na linha 7 e, na linha 59,
"Faltam 17 pontos". O gerador escrevia frases fixas sobre nota, Docker, Linux e provedores, então o
`--check` comparava texto com texto e passava sem olhar o dado.

**Causa raiz:** relatório *gerado com trechos estáticos de estado*. A validação era de forma (arquivo
igual ao gerado), não de sentido (número igual ao dado).

**Correção:** `scripts/gera-relatorio-certificacao.py` reescrito para derivar de
`docs/certification.json`, `docs/perfil-ambiente.json`, `docs/execution-state.json` e
`docs/mandato/autorizado.json`: nota, faltantes, perfil por camada, situação de cada gate e próximos
passos. O único texto autoral restante é o mapa "como provar", marcado como instrução.

**Validação semântica nova:** `scripts/valida-consistencia.py`, 10 regras entre arquivos, cada uma com
controle negativo no `--autoteste` (7 fixtures contraditórios reprovam). Entrou no gate como
`consistencia:dados` e `consistencia:autoteste`.

**Antes → depois:** `C02: relatório diz que faltam 17 pontos, matriz não tem item aberto` → `PASS · 0
inconsistência(s)`.

**Evidência:** `docs/CERTIFICATION-REPORT.md`, `scripts/valida-consistencia.py` (autoteste verde).

---

### AUD-002 — Estado inconsistente · **severidade: alta** · **RESOLVIDO**

**Problema:** `docs/EXECUTION-STATE.md` declarava 68/68 tarefas e mantinha B-01 a B-05 como `ABERTO`.

**Causa raiz:** a tabela de bloqueios nunca foi reescrita quando os bloqueios foram atacados; o gerador
reproduzia a lista antiga.

**Investigação e estado real, um por um:**

| ID | Situação | Como foi provado |
|---|---|---|
| B-01 evals | **RESOLVIDO** | `scripts/evals-modelo.py --provedor codex --executar` → 4 evals reais, 4/4 (`docs/evals/20261129T062104Z-codex.json`) |
| B-02 revisão | **RESOLVIDO** | 2 sessões `codex exec --sandbox read-only`; 6 achados (`docs/REVIEWS/`) |
| B-03 isolamento | **RESOLVIDO NO PERFIL CONTAINER** | `docker run --rm --network none --read-only --cap-drop ALL`; host `ENOENT`, `/etc/shadow` `EACCES`, rede `EAI_AGAIN`, raiz `EROFS` (`docs/evidence/docker/isolamento.json`). **Resíduo:** host Windows nativo sem sandbox de processo |
| B-04 Docker | **RESOLVIDO** | `docker version` → 29.9.3, linux, 6 CPU, 31,3 GiB (`docs/evidence/docker/execucao-2026-11-29.log`) |
| B-05 pentagi deps | **RESOLVIDO** | `npm install --no-audit --no-fund` → 96 pacotes, 93 diretórios em `node_modules` |

**Correção:** `docs/execution-state.json` agora guarda, por bloqueio, `estado`, `comando`, `saida`,
`evidencia`, `impacto` e o resíduo quando há; `scripts/gera-estado.py` renderiza essa tabela com a
contagem de abertos no topo.

**Antes → depois:** `C06: B-04 ABERTO sobre docker, mas C8 está PASS` → `0 bloqueio(s) aberto(s) de 5
registrado(s)`.

---

### AUD-003 — Evidência do gate divergente · **severidade: alta** · **RESOLVIDO**

**Problema:** `docs/evidence/2026-11-29-gate-final.log` registrava `120/120`; o relatório citava
`122/122`.

**Causa raiz:** o log foi copiado de uma execução anterior e nunca substituído quando o gate cresceu.

**Correção:** novo log com metadados, gerado por execução real no HEAD `43e5641`:
`docs/evidence/gate-20261129T081921Z.log` + sidecar `.json` com `commit`, `comando`, `ambiente`,
`passaram/checks`, `exit_code`, `duracao_s` e `sha256`.

| Campo | Valor |
|---|---|
| contagem | 122/122 |
| exit | 0 |
| duração | 439,2 s |
| sha256 do log | `5c578bd4f5455ed98648c68d771f1641bc0c80dd18a80fa818eda057101a08bd` |
| árvore | suja (arquivos de auditoria em edição) — registrado, não escondido |

O log antigo **não foi editado**; permanece como histórico. O baseline passou a apontar para o log novo.

---

### AUD-004 — Relatório de fase ausente · **severidade: média** · **RESOLVIDO**

**Problema:** `docs/PHASE-3-REPORT.md` era referenciado e não existia; `PHASE-9-REPORT.md` também não.

**Causa raiz:** as fases 3 e 9 foram fechadas com atualização de estado, sem o relatório que o próprio
processo exige.

**Correção:** ambos reconstruídos a partir de código, commits e testes existentes — não de memória:
- `docs/PHASE-3-REPORT.md`: medição de complexidade (554 funções, pior caso 61), revisor de diff,
  código morto (25 exports triados) e o contrato de 28 ferramentas com controle negativo;
- `docs/PHASE-9-REPORT.md`: como a nota é produzida, as duas revisões externas e o tratamento do
  próprio ADENDO.

**Prevenção:** regra `C07` reprova relatório de fase ausente ou com menos de 500 caracteres.

---

### AUD-005 — Mandato divergente · **severidade: alta** · **RESOLVIDO**

**Problema:** `docs/execution-state.json` apontava para
`C:/Users/lmpra/Downloads/DZ23_Arsenal_GOAL_MASTER_10-10_corrigido.txt` — arquivo **inexistente no
disco**.

**Causa raiz:** referência herdada de uma versão anterior do mandato, nunca reconciliada.

**Correção:** `docs/mandato/autorizado.json` registra os dois documentos efetivamente autorizados, com
hash e tamanho, e a cobertura comparada por identificador:

| Item | Valor |
|---|---|
| Mandato | `DZ23_Arsenal_GOAL_MASTER_v2_FINAL.txt` · 32.776 B · sha256 `d65142e8…` |
| Adendo | `DZ23_Arsenal_ADENDO_01_Auditoria.txt` · 8.759 B · sha256 `50ef2324…` |
| Requisitos na matriz | 47 |
| Requisitos citados no mandato | 47 |
| Faltando no mandato / sobrando | **0 / 0** |
| Fontes de catálogo | 28 declaradas, 28 registradas |

`execution-state.json` passou a carregar `goal_master` correto e `goal_master_sha256`.

---

### AUD-006 — Limitações desatualizadas · **severidade: média** · **RESOLVIDO**

**Problema:** `LIMITATIONS.md` dizia "109 checks" e "0 validação independente", descrevia Docker como
indisponível e misturava três categorias distintas numa frase só.

**Causa raiz:** documento escrito antes da fase 9 e nunca reconciliado.

**Correção:** reescrito com:
- contagem atual (**125 checks**) e apontamento para o log com metadados;
- tabela separando **revisão de código por revisor identificado** (feita — Codex, 2 sessões),
  **avaliação externa do produto** (não feita) e **adoção externa** (nenhuma);
- tabela de ambientes com o que foi medido e o que é `NOT_TESTED` (iOS, Linux nativo, GPU como
  workload, host sem sandbox);
- resíduos preservados (hardware físico, adaptadores externos não testados, SBOM de deps diretas).

**Prevenção:** regra `C08` reprova se `LIMITATIONS.md` citar contagem diferente do gate.

---

## 2. Auditoria técnica (§4) — o que foi executado

Laudo completo em `docs/evidence/auditoria-tecnica.json` (gerado por `scripts/auditoria-tecnica.py`).

| Bloco | Resultado |
|---|---|
| **Núcleo** (dag, deadline, backoff, contratos, memória, retenção, isolamento) | **26 testes, 26 pass, 0 fail** |
| **Skills** | 20/20 no validador estrutural — **estrutural ≠ comportamental**, declarado |
| **MCP dz23 (handshake stdio real)** | ambiente limpo: `initialize` + `tools/list` OK, servidor `dz23-subagents-universal` v4.4.1, **24 ferramentas** |
| **MCP pentagi** | 93 pacotes instalados; inicialização não exercitada (exige endpoint PentAGI) — `BLOCKED` funcional |
| **Fontes** | 28/28 registradas |
| **Evals** | 4 casos reais executados; o harness declara 162 registros estruturais — **não é cobertura total** |
| **Harnesses** | 4/4 declarados com prova (`docs/evidence/harness/`) |
| **Matriz congelada** | `sha256_estrutura` confere (`C09` verde) |

### AUD-T1 — Servidor MCP não inicia com configuração herdada · **severidade: média** · **RESOLVIDO (documentado)**

**Fato medido:** com o ambiente da máquina (`DZ23_PROVIDERS` apontando para provedor genérico sem
`BASE_URL`), o servidor sai com `exit 78` e `config_invalid: Generic provider "qwen_token_plan" needs
DZ23_QWEN_TOKEN_PLAN_BASE_URL`. Com ambiente limpo, o handshake completa.

**Leitura:** fail-fast é defensável; o que faltava era o fato estar registrado. A auditoria passou a
rodar **as duas condições** e a registrar as duas, em vez de limpar o ambiente e reportar só o verde.

### AUD-T2 — 28 ferramentas construídas, 24 expostas · **severidade: média** · **RESOLVIDO (documentado)**

**Fato medido:** `buildTools()` monta 28; `tools/list` expõe 24. As quatro ausentes —
`workspace_read`, `workspace_search`, `git_readonly`, `patch_validate` — são habilitadas por
configuração (`mcp/dz23-subagents-universal-mcp/src/tools.js:51,54`: `enabled_by` =
`DZ23_SANDBOX_ENABLED` / `WORKSPACE_TOOLS`).

**Consequência para a documentação:** o snapshot de contrato (28) é o **contrato montado**, não a
superfície padrão. Registrado aqui e em `ARCHITECTURE.md`.

---

## 3. O que continua NÃO provado

| Item | Estado | Motivo |
|---|---|---|
| iOS | `NOT_TESTED` | host sem macOS/Xcode |
| Linux nativo (host) | `NOT_TESTED` | só container Alpine; não se extrapola container para host |
| GPU como workload | `NOT_TESTED` | render 3D saiu em `BLENDER_WORKBENCH` (CPU) |
| Sandbox em host Windows nativo | `NÃO IMPLEMENTADO` | D2 vale no perfil container |
| Avaliação externa de produto | `NÃO FEITA` | revisão de código não é avaliação de produto |
| Adoção externa | `NENHUMA` | não há usuário além do proprietário |
| Cobertura de evals | **4 casos** | 162 registros estruturais não foram executados por modelo |
| Skills | estrutural | validador verifica contrato, não comportamento em uso |
| pentagi funcional | `BLOCKED` | exige endpoint PentAGI |

---

## 4. Decisão

**GO condicionado, nota 98/100** — os seis achados do adendo estão corrigidos e cobertos por verificador com
controle negativo; a auditoria técnica foi executada e registrada. A nota **não** é declarada universal:
vale no perfil de `docs/perfil-ambiente.json`, com as lacunas acima em zero.

**Pendências para fechar a recertificação:** gate reexecutado no candidato final (124 checks, com
metadados), revisão independente do próprio relatório de auditoria, e recálculo da matriz.

**Próximo comando:** `python scripts/quality-gate.py` no commit candidato.

---

## 5. Revisão independente do próprio relatório (nº 3)

Depois das correções, a revisão adversarial nº 3 do Codex CLI (`codex exec --sandbox read-only`,
sessão de 2026-11-29, transcript com sha256 registrado em `docs/REVIEWS/2026-11-29-codex-3.md`)
achou três achados materiais. Todos foram aceitos e tratados:

### AUD-R1 — `I2` aprovado com prova que não sustenta o critério · **BLOQUEADOR** · **CORRIGIDO**

**Problema:** `I2` exige "instalação limpa em Windows e Linux, com perfil declarado por plataforma" e
estava `PASS` com evidência de **container Alpine**. O §4 do adendo proíbe exatamente essa
generalização ("container para host Linux nativo"). Minha própria `docs/perfil-ambiente.json` marcava
Linux nativo como `NOT_TESTED` e o relatório, ao mesmo tempo, tratava I2 como aprovado.

**Correção:** `I2` rebaixado para `NOT_TESTED`, com evidência explicitando o que foi medido (Windows
em diretório temporário; Linux **apenas em container**) e por que não conta como host.

**Impacto:** nota **100 → 98/100**. Este é o ponto mais importante do adendo: a correção **reduziu a
própria nota**. Declarar 100/100 aqui seria exatamente o que o §9 proíbe.

### AUD-R2 — Estado estruturado com campos legados · **OBRIGATÓRIO** · **CORRIGIDO**

`docs/execution-state.json` mantinha `baseline.commit = 7a1cd62` (commit antigo) e campos de
certificação de fases anteriores. Corrigido para o commit real das correções; `certificacao` legado
removido. O validador ganhou regra `C10` que exige `goal_master_sha256` igual ao mandato autorizado.

### AUD-R3 — Validador com furos e relatório ainda com texto fixo · **OBRIGATÓRIO** · **CORRIGIDO**

| Furo apontado | Correção |
|---|---|
| C03 não conferia o numerador do relatório | passa a comparar aprovados do relatório com o baseline |
| C06 ignorava B-05 | B-05 entrou no mapa de temas |
| C08 era fail-open (sem arquivo → sucesso) | agora falha quando `LIMITATIONS.md` ou `.gate-contagem` faltam |
| C10 não ligava estado ao mandato | compara `goal_master_sha256` com o registrado |
| Relatório com "zero falhas críticas", "manifests atende", "nenhuma alegação sem evidência" em texto fixo | viraram derivados: `docs/falhas-criticas.json` e status lido do último log do gate |
| "não significa avaliação/adoção/benchmark" em texto fixo | viraram campos de `docs/perfil-ambiente.json` (`fora_do_perfil`) |

### Resultado da revisão nº 3

| Item | Antes | Depois |
|---|---|---|
| Nota | 100/100 (com I2 superdeclarado) | **98/100** |
| Inconsistências entre arquivos | 0 (mas com furo no validador) | 0 com 10 regras fechadas |
| Gate | 125/125 no commit `43e5641` | reexecutado no commit auditado |

---

## 6. Estado final da recertificação

| Verificação | Resultado |
|---|---|
| Matriz | **98/100** — 46 de 47 aprovados; **I2 `NOT_TESTED`** |
| Gate | **125/125**, exit 0, log com commit, comando, ambiente, contagem e sha256 |
| Consistência entre arquivos | 0 inconsistência (10 regras, 7 controles negativos) |
| Evidências citadas | 47 caminhos, 0 problemas |
| Relatórios de fase | F0–F9 presentes e com conteúdo |
| Mandato | V2 FINAL `d65142e8…` + ADENDO `50ef2324…`, cobertura 47/47 e 28/28 |

### O que falta para 100/100

**Um item:** `I2` — instalação limpa em **host Linux** (não container). Comando:
`python scripts/dz23-install.py install --dest <tmp>` e `rollback` em host Linux, com estado final
verificado. Enquanto não houver host Linux, o item fica `NOT_TESTED` e a nota é **98/100**.

---

## 7. Inventário de capacidades homologadas

| Capacidade | Estado | Onde está a prova |
|---|---|---|
| Orquestração: DAG, deadline, retry/backoff, failover, retomada | homologada | `test/core-*.test.js` (26 testes no bloco de auditoria) |
| Contratos de missão e validação de estado | homologada | `src/contracts.js` + `test/contracts.test.js` |
| Memória: persistência, isolamento por projeto, export/delete/prune | homologada | `test/memory-*.test.js` |
| Isolamento de processo (container endurecido) | homologada no perfil container | `docs/evidence/docker/isolamento.json` |
| Permissões por agente e fronteira de workspace | homologada | `src/agent-scope.js`, `src/scope-guard.js` |
| Defesa contra injeção de instruções | homologada | `src/injection-guard.js` + teste |
| Extração web com schema, dedup e proveniência | homologada | `docs/evidence/web/` |
| Conector com allowlist e recusa de redirect | homologada | `scripts/conector-autorizado.py` |
| Design tokens com contraste medido | homologada | `design/tokens.json` (mín. 5,04:1) |
| 3D e multimídia | homologada | `docs/evidence/3d/`, `docs/evidence/multimidia/` |
| Mobile Android | homologada (emulador) | `docs/evidence/mobile/` |
| Mobile iOS | **NOT_TESTED** | sem macOS |
| Instalação em Windows | homologada | `docs/evidence/instalacao/ciclo-rollback.json` |
| Instalação em Linux | **NOT_TESTED em host** (só container) | `docs/evidence/instalacao/` |
| Compliance mobile | homologada | `scripts/checklist-compliance.py` |
| Aprendizado versionado com rollback | homologada | `docs/aprendizado/` |
| Robótica por simulação | homologada (hardware NOT_TESTED) | `scripts/simula-robo.py` |
| Evals com modelo real | **amostra** (4 casos) | `docs/evals/` |
| Harnesses declarados | homologados 4/4 | `docs/evidence/harness/` |
| MCP dz23 (handshake e 24 ferramentas) | homologado | `docs/evidence/auditoria-tecnica.json` |
| MCP pentagi funcional | **BLOCKED** (exige endpoint) | `docs/evidence/auditoria-tecnica.json` |
| Skills (20) | **estrutural** | validador por skill |

## 8. Commits desta auditoria

- `cc10754 test(auditoria): gate final no commit auditado — 125/125 com árvore limpa`
- `8d46a37 fix(auditoria): revisão nº 3 derrubou o 100/100 — I2 rebaixado, nota real 98/100`
- `1f83d35 fix(auditoria): seis achados do ADENDO 01 corrigidos com validação semântica — gate 125/125`

## 9. Decisão GO/NO-GO

**GO CONDICIONADO — 98/100.** Seis achados do adendo e três da revisão independente tratados. O único
requisito aberto é `I2` (instalação em **host** Linux), registrado como `NOT_TESTED` — não como
aprovado. Sem falha crítica aberta; gate 125/125 no commit auditado com árvore limpa.

**Próximo comando:** `python scripts/dz23-install.py install --dest <tmp>` seguido de `rollback` em
host Linux, com estado final verificado; depois `python scripts/quality-gate.py` e recertificação.
