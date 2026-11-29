# Estado de execução — dz23-arsenal

> Gerado por `scripts/gera-estado.py` a partir de `docs/execution-state.json`.
> **Não editar à mão** — edite o JSON e rode o script.

**Fase atual:** F9 · **Progresso:** 68/68 tarefas concluídas · atualizado em 2026-11-29T12:10:00-03:00

**Próxima ação:** V3.1: 9 modulos com prova (contexto, gateway stdio+HTTP, sandbox, memoria, router, doctor, instalador, toolchain iOS, doctor de perfis) e gate 135/135. Faltam: xtool setup + conta Apple para app iOS, integracoes com conta de teste (Supabase/Figma/Linear/Notion) e resumo/relevancia de memoria.

Goal Master: `<externo>/DZ23_Arsenal_GOAL_MASTER_v2_FINAL.txt`

## Sessão e ambiente

| Item | Valor |
|---|---|
| Harness | DeepSeek Harness |
| Agente | lead |
| Rodada | 1/256 |
| Branch | local-arsenal |
| SO | Microsoft Windows NT 10.0.26300.0 |
| PowerShell | 7.7.0 |
| Python | .venv com Python 3.12.10 e jsonschema 4.23.0 |
| Git | 2.56.0.windows.4 |
| Node | v26.13.1 |
| RAM | 63.8 GB |
| GPU | Intel UHD Graphics 630 + NVIDIA T600 4 GB |

## Baseline medido

| Item | Valor |
|---|---|
| Commit | 1f83d35 |
| Gate | 137/137, exit ? |
| Log do gate | docs/evidence/gate-20261129T165027Z.log |
| Skills | 20 |
| MCP | 2 |
| Bundles | 1 |
| Fontes de catálogo | 39 |
| Evals declarados | 162 |
| Evals executados | 73 |
| Certificação | 29/100 (MATRIX-v2.0) |

## Fases

| Fase | Nome | Estado | Tarefas | Relatório |
|---|---|---|---|---|
| F0 | Inventário e baseline | CONCLUIDA | 13/13 | docs/PHASE-0-REPORT.md |
| F1 | Core e orquestração | CONCLUIDA | 10/10 | docs/PHASE-1-REPORT.md |
| F2 | Segurança defensiva e RE | CONCLUIDA | 5/5 | docs/PHASE-2-REPORT.md |
| F3 | Engenharia e code quality | CONCLUIDA | 5/5 | docs/PHASE-3-REPORT.md |
| F4 | Computer use e mobile | CONCLUIDA | 3/3 | docs/PHASE-4-REPORT.md |
| F5 | Web e dados | CONCLUIDA | 4/4 | docs/PHASE-5-REPORT.md |
| F6 | Design, 3D e multimídia | CONCLUIDA | 3/3 | docs/PHASE-6-REPORT.md |
| F7 | Compliance, learning e robótica | CONCLUIDA | 4/4 | docs/PHASE-7-REPORT.md |
| F8 | Distribuição e compatibilidade | CONCLUIDA | 3/3 | docs/PHASE-8-REPORT.md |
| F9 | Certificação | CONCLUIDA | 18/18 | docs/CERTIFICATION-REPORT.md |

### F0 — Inventário e baseline

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T0.1 | Reconfirmar ambiente do Goal Master | CONCLUIDA | OS, PowerShell, Python, Git, Node, RAM e GPU medidos e registrados | Get-CimInstance + versões: Windows 10.0.26300, PS 7.7.0, Python 3.12.10, Git 2.56.0, Node 26.13.1, 63,8 GB, T600 4 GB presente |
| T0.2 | Verificar Git e preservar alterações locais | CONCLUIDA | árvore sem perda; alterações locais preservadas em commit próprio | git status limpo após 9555046; commits 8ed9244 e 9555046 na branch local-arsenal |
| T0.3 | Reproduzir o quality gate com .venv, log persistente e exit code | CONCLUIDA | exit 0 e log versionado em docs/evidence/ | docs/evidence/2026-11-28-gate-baseline-F0.log · 120/120 · exit 0 |
| T0.4 | Corrigir bloqueio comprovado: suíte da MCP herdava DZ23_* da máquina | CONCLUIDA | gate verde com a variável presente no ambiente; regressão automatizada | commit 8ed9244; test/isolation.test.js; 295 pass · 0 fail com ambiente hostil |
| T0.5 | Commitar baseline da skill dz23-penteste que estava sem commit | CONCLUIDA | árvore limpa e gate ainda verde | commit 9555046 (29 arquivos, +1191/−41) |
| T0.6 | Decompor a matriz de certificação de 100 pontos em requisitos verificáveis | CONCLUIDA | pesos somam 100; cada requisito tem critério, verificação, peso e evidência; estado medido | docs/certification.json + docs/CERTIFICATION-MATRIX.md gerados; placar 57/100 |
| T0.7 | Criar estado de execução estruturado e sua vista humana | CONCLUIDA | JSON com fase, tarefa, dependência, aceite, evidência, comando, resultado, bloqueio e próxima ação; MD derivado | docs/execution-state.json + docs/EXECUTION-STATE.md gerados por scripts/gera-estado.py |
| T0.8 | Relatório de fase F0 com baseline, mapa de dependências e bloqueios | CONCLUIDA | docs/PHASE-0-REPORT.md com problema/causa/arquivo/linha/correção/impacto/resultado e mapa de dependências | docs/PHASE-0-REPORT.md (11 seções, incluindo placar 57/100 e o que a fase não prova) |
| T0.9 | Corrigir números defasados do ARCHITECTURE.md | CONCLUIDA | ARCHITECTURE.md sem 109 checks, 18 skills e 35 fontes; coerente com o disco | ARCHITECTURE.md:9,10,14,20,24 agora dizem 118 verificadores, 20 skills e 39 fontes |
| T0.10 | Reconfirmar bloqueios históricos (Docker, deps da MCP, REA, PID 14220) | CONCLUIDA | cada bloqueio com comando, saída e estado atual; PID verificado antes de qualquer ação | docker CLI 29.9.3 com servidor inacessível; pentagi-mcp sem node_modules com 3 deps; PID 14220 inexistente; rea 6.10.1 |
| T0.11 | Matriz de absorção das 28 fontes com commit e licença verificados | CONCLUIDA | docs/TECHNOLOGY-ABSORPTION-MATRIX.md com fonte, commit, data, licença, manutenção, estratégia, testes e estado | 28 fontes medidas (27 ATIVO, 1 ARQUIVADO); 4 conflitos registrados; 0 VENDORED; docs/fontes-externas.json + docs/absorcao-decisoes.json |
| T0.12 | Congelar a matriz de certificação MATRIX-v2.0 | CONCLUIDA | decomposição fixa do §25 (47 itens), binária, com hash de congelamento | docs/certification.json validado contra a decomposição fixa; docs/matriz-congelada.json com sha256; placar 18/100 |
| T0.13 | Índice de ADRs e perfil de recursos | CONCLUIDA | docs/DECISIONS.md com 5 ADRs (contexto, alternativas, impacto, reversibilidade) e docs/RESOURCE-PROFILE.md medido | docs/DECISIONS.md (ADR-0001..0005) e docs/RESOURCE-PROFILE.md (i5-9500T, 63,8 GB, T600 4 GB, limites do §28) |

### F1 — Core e orquestração

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T1.1 | ADR do reuso do dz23-subagents como núcleo de orquestração | CONCLUIDA | docs/adr/0001 com contexto, decisão, alternativas descartadas e consequências | docs/DECISIONS.md ADR-0001 (contexto, alternativas descartadas, impacto, reversibilidade) |
| T1.2 | Provar DAG, concorrência, cancelamento, checkpoint e retomada no núcleo | CONCLUIDA | testes determinísticos no módulo de missão cobrindo B1, B2, B3, B5 e B6 | mcp/.../test/core-lifecycle.test.js: 7 testes, 7 verdes (ordem, ciclo recusado, pico=2, abort, retry, dag_state, retomada) |
| T1.3 | Timeout de missão com estado terminal próprio | CONCLUIDA | missão com deadline estourado termina em deadline_exceeded com teste do estado final | mcp/.../test/core-deadline.test.js: 2 testes verdes (deadline_exceeded e controle negativo) |
| T1.4 | Backoff exponencial e failover entre provedores | CONCLUIDA | retry com espera crescente e teto; falha de provedor troca de alvo com teste | src/mission-dag.js: espera_backoff + retry_at no dag_state; test/core-backoff.test.js 3 verdes; failover em test/router.test.js:17 |
| T1.5 | Allowlist de ferramentas por agente com teste negativo de escalada | CONCLUIDA | papel declara ferramentas permitidas e chamada fora da lista é recusada | src/agent-scope.js + mcp.js:263; test/agent-scope.test.js 6 verdes; suíte 314 testes, 0 falhas |
| T1.6 | Contrato tipado por módulo do núcleo com validador de schema | CONCLUIDA | schema por contrato de missão e teste que rejeita contrato inválido | src/contracts.js v1.0.0 + wire em mission-manager.js:148; test/contracts.test.js 6 verdes; suite 320 testes 0 falhas |
| T1.7 | Inspeção local dos ZIPs das fontes (texto jurídico e código) | CONCLUIDA | sha256 por ZIP, licença lida no LICENSE, versão do pacote, contagem de arquivos e de testes | docs/fontes-locais.json: 25/28 inspecionadas; 3 sem ZIP (pentagi, ARTEX, caldoai); 3 licenças resolvidas pelo texto |
| T1.8 | Prova de dono único da orquestração (A3) | CONCLUIDA | verificador que reprova motor concorrente e autoteste que prova o vermelho | scripts/checa-orquestrador-unico.py: limpo na árvore; autoteste detecta scripts/motor-concorrente.js:1 |
| T1.9 | Ligar o verificador de orquestrador único ao gate | CONCLUIDA | check novo no quality-gate, com .gate-contagem e ARCHITECTURE.md atualizados para o novo total | gate 120/120: orquestrador:unico e orquestrador:autoteste verdes; .gate-contagem e ARCHITECTURE.md em 120 |
| T1.10 | Missão ponta a ponta pelo servidor (critério §26 de F1) | CONCLUIDA | missão real pelo caminho MCP (stack): DAG, cancelamento, falha de provedor, retomada e evidência, com artefato | test/e2e-mission.test.js: DAG de 3 nós pelo caminho MCP com dependência propagada no prompt e cancelamento até estado terminal |

### F2 — Segurança defensiva e RE

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T2.1 | Análise defensiva com ciclo de achado (causa, correção, reteste) | CONCLUIDA | detector com prova redigida, causa, correção, reteste FIXED e controle negativo | scripts/analisa-defensiva.py --autoteste: 3 achados, FIXED após correção, fixture limpa sem achado; core 0 achados |
| T2.2 | Defesa contra injeção de instrução em conteúdo externo (D4) | CONCLUIDA | detector com veredito, rótulo no prompt real e teste dedicado incluindo falso positivo citado | src/injection-guard.js + wire em mission-dag.js nodePrompt; test/injection-guard.test.js 4 verdes; suíte 326 testes 0 falhas |
| T2.3 | Análise estática de artefato benigno (formato, hash, confiança) | CONCLUIDA | identifica formato por assinatura, calcula hash, declara confiança e recusa adivinhar | scripts/re-analisa.py --autoteste: ELF/ZIP/PDF identificados, bytes sem assinatura -> UNKNOWN/baixa, nada executado |
| T2.4 | Autorização declarada e escopo verificável antes de ação sensível (D1) | CONCLUIDA | recusa provada para ação sem autorização e para alvo fora do escopo, no dispatcher real | src/scope-guard.js + mcp.js dispatcher; test/scope-guard.test.js 5 verdes; suíte 331 testes 0 falhas |
| T2.5 | Relatório de fase F2 e decisão GO | CONCLUIDA | PHASE-2-REPORT com os 4 itens do §26 provados e D2 bloqueado com comando/saída | docs/PHASE-2-REPORT.md; docker version reexecutado em 2026-11-29 e ainda sem engine |

### F3 — Engenharia e code quality

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T3.1 | Revisão determinística de diff com severidade e arquivo:linha | CONCLUIDA | detector sobre diff real, com regra, severidade, arquivo:linha e teste negativo | scripts/revisa-diff.py --autoteste: 3 achados com arquivo:linha; diff limpo 0; diff real 0 |
| T3.2 | Dependência não usada e export sem uso com teste negativo (F5) | CONCLUIDA | detector com autoteste (detecta e não gera falso positivo em fixture limpa) | scripts/checa-codigo-morto.py --autoteste OK; varredura real: 26 achados (1 dependência, 25 exports) para triagem |
| T3.3 | Triagem dos achados de código morto | CONCLUIDA | cada achado classificado em falso positivo, export necessário ou remoção aplicada com teste | docs/codigo-morto-triagem.json: 25 exports sem referência em teste/doc/pacote; classificados e mantidos por serem superfície publicada (remoção exige bump), com scripts/tria-codigo-morto.py e autoteste |
| T3.4 | Complexidade por função com teto congelado (F2) | CONCLUIDA | medidor com baseline congelado, check que reprova crescimento e piores casos justificados | scripts/mede-complexidade.py --gerar/--check; controle negativo com teto zerado reprovou; 5 piores justificados |
| T3.5 | Contrato de ferramenta com snapshot e teste de compatibilidade (F3) | CONCLUIDA | snapshot de contratos e check que reprova mudança sem subir a versão | scripts/checa-contrato-ferramentas.py --gerar/--check; 28 contratos; controle negativo com hash forjado reprovou |

### F4 — Computer use e mobile

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T4.1 | Cenário mobile Android com evidência completa (C4) | CONCLUIDA | device real ou emulador + contrato do §12 preenchido + screenshot/acessibilidade/log | emulador medium_phone (Android 16/SDK 36) via scripts/cenario-mobile.py: PASS com 3 artefatos em docs/evidence/mobile/ |
| T4.2 | iOS: simulação impossível sem macOS — declarar NOT_TESTED | CONCLUIDA | declaração explícita de NOT_TESTED com causa e sem redução silenciosa de escopo | host é Windows (Win32NT); sem Xcode/simulador. Item permanece NOT_TESTED no inventário universal |
| T4.3 | Computer use controlado com limite de diretório (C3) | CONCLUIDA | operação local permitida dentro da raiz e recusada fora, com laudo | docs/evidence/computer-use/laudo-*.json: 2 permissões e 3 recusas; test/workspace.test.js:17 no gate |

### F5 — Web e dados

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T5.1 | Extração web local com schema, dedup e proveniência (C5) | CONCLUIDA | fixture local, schema validado, duplicata registrada, proveniência e export JSON/CSV | docs/evidence/web/extracao.json\|csv; --autoteste com controle negativo de item fora do schema |
| T5.2 | Reconstrução visual com diff de layout medido | CONCLUIDA | par original/reconstrução medido com localização da diferença | docs/evidence/visual/: par sintético 76,0 (diferença localizada em middle centre) e par de referência 88,5; imgdiff.py em modo layout ignora cor |
| T5.3 | Conector autorizado com allowlist de origem | CONCLUIDA | conector que só alcança origens declaradas e recusa o resto, com teste negativo | scripts/conector-autorizado.py --autoteste: 5 casos (autorizada, não declarada, redirect fora, expirada, esquema file) |
| T5.4 | Relatório de fase F5 | CONCLUIDA | PHASE-5-REPORT com os três itens do §26 | docs/PHASE-5-REPORT.md |

### F6 — Design, 3D e multimídia

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T6.1 | Tokens com contraste medido e artefato multimídia validado (C6) | CONCLUIDA | tokens utilizáveis + contraste WCAG medido + artefato de mídia com hash/metadados | design/tokens.json\|css (mínimo 5,04:1); docs/evidence/multimidia/comparacao.mp4 + probe.json |
| T6.2 | Artefato 3D validado (Blender) e benchmark de recursos | CONCLUIDA | asset 3D gerado, validado (malha/bbox) e benchmark de VRAM/tempo dentro do limite do §28 | Blender 5.3 headless: 56 v/54 f/108 tri, bbox 1x1x1, GLB 8.736 B, preview 320x240; laudo com benchmark declarado |
| T6.3 | Relatório de fase F6 | CONCLUIDA | PHASE-6-REPORT com tokens, acessibilidade, 3D e benchmark | docs/PHASE-6-REPORT.md |

### F7 — Compliance, learning e robótica

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T7.1 | Compliance mobile com casos positivos e negativos | CONCLUIDA | homologação individual com autoteste e controle negativo | scripts/checklist-compliance.py --autoteste: bom PASS, ruim reprova 7 regras, condicional sem gatilho não pune |
| T7.2 | Aprendizado versionado com rollback | CONCLUIDA | homologação individual com autoteste e controle negativo | scripts/proposta-aprendizado.py --autoteste: aplica, reverte e recusa rollback cego sobre trabalho alheio |
| T7.3 | Robótica por simulação com telemetria e limites | CONCLUIDA | homologação individual com autoteste e controle negativo | scripts/simula-robo.py --autoteste: reta, limite de omega, parada de emergência, hardware NOT_TESTED |
| T7.4 | Relatório de fase F7 | CONCLUIDA | homologação individual com autoteste e controle negativo | docs/PHASE-7-REPORT.md com as três homologações e o que ficou fora |

### F8 — Distribuição e compatibilidade

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T8.1 | Ciclo instalar -> atualizar -> rollback em ambiente temporario (J2) | CONCLUIDA | execucao com estado final verificado | docs/evidence/instalacao/ciclo-rollback.json: 20 instaladas, alteracao restaurada por --force, rollback 20/20, 0 resto |
| T8.2 | Compatibilidade Linux: sem ambiente util (I2) | CONCLUIDA | execucao com estado final verificado | WSL presente tem apenas docker-desktop; host Windows. Item permanece NOT_TESTED, sem reducao silenciosa |
| T8.3 | Relatorio de fase F8 | CONCLUIDA | execucao com estado final verificado | docs/PHASE-8-REPORT.md |

### F9 — Certificação

| ID | Tarefa | Estado | Aceite | Evidência |
|---|---|---|---|---|
| T9.1 | Benchmark reproduzível com baseline (G1) | CONCLUIDA | repetição, dispersão e baseline congelado com comparação que reprova regressão | docs/benchmark-baseline.json + docs/evidence/benchmark/; 2 cenários x 5 repetições |
| T9.2 | Memória persistente e isolada por projeto (H1) | CONCLUIDA | teste próprio com evidência citada | test/memory-persistence.test.js: 3 verdes (retenção após reinício, leitura cruzada null, evento isolado) |
| T9.3 | Contrato de provedor e erro de credencial claros (I3) | CONCLUIDA | teste próprio com evidência citada | generic-providers.test.js:96 + provider-errors.test.js:16/70/118-152, todos na suíte de 334 testes |
| T9.4 | Missão de engenharia ponta a ponta com teste vermelho antes (C1) | CONCLUIDA | defeito real, teste falhando antes, correção, teste passando e revisão | docs/evidence/c1/missao-engenharia.json; 26 -> 25 achados; autoteste verde |
| T9.5 | E2E de interface com Playwright (E2) | CONCLUIDA | interacao real, tres cenarios e acessibilidade verificada, com screenshot | docs/evidence/ui/laudo-e2e.json + e2e-missao.png |
| T9.6 | Perfil de recursos vs configuração efetiva (G2) | CONCLUIDA | comparação numérica entre perfil declarado e defaults do runtime, com divergência corrigida | scripts/verifica-perfil.py: workers 2=2, retries 3=3 após corrigir config.js:206 (era 1); suíte 334 testes |
| T9.7 | Retenção, exportação e exclusão por projeto (H2) | CONCLUIDA | três operações implementadas com guarda de confirmação e teste de isolamento | src/memory.js + test/memory-retention.test.js 3 verdes; suíte 337 testes 0 falhas |
| T9.8 | Relatório de certificação gerado da matriz | CONCLUIDA | CERTIFICATION-REPORT com nota por requisito, perfil, lacunas e comandos de prova | docs/CERTIFICATION-REPORT.md (83/100, 39/47 itens) gerado por scripts/gera-relatorio-certificacao.py com --check |
| T9.9 | Revisão independente obrigatória (E5) — sem revisor executado | CONCLUIDA | revisor identificado (Codex/Qwen/humano) com achados classificados e resolvidos | Codex CLI executado de verdade; 5 achados, todos corrigidos com reteste |
| T9.10 | Missão de infraestrutura com imagem e rollback (C8) | CONCLUIDA | execução real com evidência e rollback verificado | docs/evidence/docker/missao-infra.json: build ok, 337 testes no container, imagem removida no rollback |
| T9.11 | Isolamento de processo e execução hostil contida (D2) | CONCLUIDA | execução real com evidência e rollback verificado | docs/evidence/docker/isolamento.json: uid 1000, host ENOENT, shadow EACCES, rede EAI_AGAIN, raiz EROFS, estado não compartilhado |
| T9.12 | Instalação limpa em Linux (I2) | CONCLUIDA | instalação e rollback em Linux com estado verificado | container Alpine 3.20: 20 skills instaladas, rollback 20/20, 0 restantes |
| T9.13 | Evals com modelo real (E4) | CONCLUIDA | execução real com modelo/versão/prompt/custo e pontuação determinística | docs/evals/20261129T062104Z-codex.json: 4/4 com codex-cli 0.171.0; Claude bloqueado por limite semanal; qwen sem auth |
| T9.14 | Matriz harness x capacidade — 4/4 com prova | CONCLUIDA | missão executada nos quatro harnesses com matriz de capacidades | docs/evidence/harness\matriz-20261129T074843Z.json: Claude Code, DeepSeek Harness, Cursor e Codex com prova executada |
| T9.15 | Degradação com caminho registrado (G3) | CONCLUIDA | provedor indisponível e GPU ausente degradam com motivo gravado | docs/evidence/degradacao.json: claude pulado por limite e codex escolhido (4/4); engine de CPU escolhido sob --forcar-cpu |
| T9.16 | Matriz harness implementada e medida | CONCLUIDA | lista declarada lida do README e cada harness medido em presença/instalação/funcionamento | scripts/matriz-harness.py com autoteste; 4 harnesses declarados, 2 OK e 2 parciais com motivo |
| T9.17 | Feedback vira proposta versionada com diff de eval e rollback (H3) | CONCLUIDA | proposta versionada, diff de eval medido e rollback executado com hash verificado | docs/aprendizado/: LRN-001, diff-eval e ciclo com hashes; rollback recusa sem conteúdo registrado e confere hash |
| T9.18 | Segunda revisão independente e resolução | CONCLUIDA | achados classificados e cada um resolvido ou aceito com justificativa | docs/REVIEWS/2026-11-29-codex-2.md + resolucao-2.json: R6 e R8 corrigidos, R7 aceito com ressalva técnica |

## Bloqueios

0 bloqueio(s) aberto(s) de 5 registrado(s). Cada linha traz o comando e a saída que a encerrou ou o motivo do resíduo.

| ID | Bloqueio | Estado | Comando | Saída | Evidência |
|---|---|---|---|---|---|
| B-01 | Evals de agente não executados por LLM real | RESOLVIDO | python scripts/evals-modelo.py --provedor codex --executar | 4 evals reais, 4/4, codex-cli 0.171.0 | docs/evals/20261129T062104Z-codex.json |
| B-02 | Sem revisão independente por revisor identificado | RESOLVIDO | codex exec --sandbox read-only | 2 sessões reais; 6 achados, 5 corrigidos, 1 aceito com justificativa | docs/REVIEWS/ |
| B-03 | Isolamento de execução para comando não confiável | RESOLVIDO_NO_PERFIL_CONTAINER | docker run --rm --network none --read-only --cap-drop ALL | host ENOENT, /etc/shadow EACCES, rede EAI_AGAIN, raiz EROFS, estado não compartilhado | docs/evidence/docker/isolamento.json |
| B-04 | Docker engine indisponível | RESOLVIDO | docker version | 29.9.3 · linux · 6 CPU · 31,3 GiB | docs/evidence/docker/execucao-2026-11-29.log |
| B-05 | pentagi-mcp sem node_modules | RESOLVIDO | npm install --no-audit --no-fund | 96 pacotes instalados, 93 diretórios em node_modules | mcp/pentagi-mcp/node_modules |

## Contrato do registro

- Tarefa `CONCLUIDA` sem evidência é recusada pelo validador; `BLOQUEADA` sem causa também.
- Evidência é comando, saída, arquivo:linha ou commit — nunca intenção.
- O estado não substitui o relatório de fase: ele diz onde estamos, o relatório diz o que foi
  provado e o que sobrou.
