# Matriz de certificação — dz23-arsenal

> **MATRIX-v2.0** · gerada por `scripts/gera-certificacao.py` a partir de
> `docs/certification.json`. **Não editar à mão** — edite o JSON e rode o script.
> Congelada em 2026-11-28 · commit base `9555046` ·
> decomposição fixa do §25 do Goal Master v2.0 (47 itens binários).

**Placar: 98/100** · 46/47 itens aprovados.

Item é binário: recebe o peso integral só com todos os testes e evidências aprovados.
PARTIAL não existe nesta matriz; item parcial é item com estado ≠ PASS e zero pontos.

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

## Requisitos por dimensão

### A — Arquitetura (10/10)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| A1 | Contratos e modularidade | Todo módulo do core tem contrato tipado e versionado, com validador de schema | schema por contrato + teste que rejeita contrato inválido | 3 | PASS | 3 | mcp/dz23-subagents-universal-mcp/src/contracts.js: contrato do retrato de missão v1.0.0 com validador próprio (sem dependência); mcp/dz23-subagents-universal-mcp/test/contracts.test.js 6 verdes, inclui missionStatus recusando estado persistido fora do contrato |
| A2 | Registry e fontes únicas | Catálogo, permissões, SBOM, índice e manifesto gerados de fonte única e conferidos por --check | checks do gate: catalogo:*, permissoes:*, sbom:*, indice-skills:check, manifesto:check | 3 | PASS | 3 | gate 118/118 (docs/evidence/2026-11-28-gate-baseline-F0.log) |
| A3 | Integração sem duplicação | Núcleo de orquestração reutiliza o dz23-subagents, com teste de integração provando que não há orquestrador concorrente | teste de integração + busca por construtor concorrente | 2 | PASS | 2 | scripts/checa-orquestrador-unico.py: varre definições de motor de missão fora de mcp/dz23-subagents-universal-mcp e reprova; o autoteste injeta uma fixture de motor concorrente e prova que o detector fica vermelho (a fixture é chamada motor-concorrente.js e não existe como arquivo do repo) |
| A4 | ADRs e compatibilidade de migração | docs/DECISIONS.md com ADR por decisão estrutural, incluindo alternativa descartada e reversibilidade | índice de ADRs com data, contexto, decisão, impacto e reversibilidade | 2 | PASS | 2 | docs/DECISIONS.md com 5 ADRs (ADR-0001..0005), cada um com contexto, alternativas descartadas, impacto e reversibilidade |

### B — Orquestração (15/15)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| B1 | DAG e dependências | Grafo com depends_on executa em ordem topológica e falha se a ordem for invertida | teste de grafo com 2 nós dependentes, ordem provada por log | 3 | PASS | 3 | test/core-lifecycle.test.js: ordem a->b->c provada e saída do anterior no prompt do seguinte; ciclo, id repetido e dependência inexistente recusados (mission-dag.js:13-42) |
| B2 | Scheduler e concorrência | Limite de concorrência respeitado e fila devolve erro próprio ao encher | teste de fila cheia (queue_full) e de teto de concorrência | 2 | PASS | 2 | test/core-lifecycle.test.js: pico de exatamente 2 execuções simultâneas com parallel=2 (mission-dag.js:100) |
| B3 | Cancelamento e timeout | Cancelar missão em execução encerra o worker e registra estado terminal; timeout produz estado próprio | teste de cancelamento e de estouro de prazo, com estado final verificado | 2 | PASS | 2 | test/core-lifecycle.test.js (abort devolve nó a pending) + test/core-deadline.test.js (deadline estourado -> deadline_exceeded e nenhuma chamada nova; sem estouro não inventa estado) |
| B4 | Retry, backoff e failover | Falha transitória de provedor gera retry limitado com espera crescente e troca de provedor | teste com provedor que falha N vezes e outro saudável | 2 | PASS | 2 | test/core-backoff.test.js: espera cresce (60->120ms) e teto de 250ms respeitado; failover provado por test/router.test.js:17 na suíte do pacote (308 testes, 0 falhas) |
| B5 | Checkpoint | Estado da missão é persistido e relido após reinício sem perder tarefa concluída | teste de reinício no meio do grafo com dag_state relido | 2 | PASS | 2 | test/core-lifecycle.test.js: cada transição grava dag_state com plan_hash e status por nó (mission-dag.js:64-65) |
| B6 | Recuperação e retomada | Missão interrompida retoma do primeiro nó pendente e não repete nó concluído | teste de resume_plan com contador de execução por nó | 2 | PASS | 2 | test/core-lifecycle.test.js: retomada executa só o nó pendente; plano com hash diferente zera o estado (mission-dag.js:113-119) |
| B7 | Isolamento de agentes | Cada agente declara ferramentas permitidas e teste negativo prova que não amplia permissão | allowlist por agente + teste de escalada recusada | 2 | PASS | 2 | src/agent-scope.js: papel -> ctx.scopes ligado em mcp.js executeTool; test/agent-scope.test.js (6 testes) cruza ROLE_SCOPES com TOOL_POLICIES reais: worker recusado em mission_* e patch_validate, reviewer sem delegate, papel inventado recusado |

### C — Capacidades (15/15)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| C1 | Engenharia e revisão | Missão de engenharia ponta a ponta: requisito, teste que falha antes e passa depois, revisão e entrega | registro de missão com diff, teste vermelho e verde, revisão | 2 | PASS | 2 | docs/evidence/c1/missao-engenharia.json: defeito real (import() dinâmico tratado como dependência morta), teste vermelho antes ('fixture limpa gerou falso positivo'), correção em checa-codigo-morto.py, verde depois, efeito medido 26->25 achados, e revisão do diff por revisa-diff.py |
| C2 | Segurança defensiva e RE autorizada | Análise defensiva de fixture benigna produz achado com estado próprio; análise estática identifica formato e hash | fixture benigna + relatório de achado + análise de artefato conhecido | 2 | PASS | 2 | scripts/analisa-defensiva.py (achado com estado em fixture benigna) + scripts/re-analisa.py (formato, SHA-256, confiança declarada e UNKNOWN em vez de chute); ambos com --autoteste verde |
| C3 | Desktop e ferramentas profissionais | Operação local controlada (arquivo, processo, busca) com log redigido e limite de diretório | cenário real com evidência de permissão e recusa fora do escopo | 2 | PASS | 2 | workspace_* com workspaceRoots: test/workspace.test.js:17 (recusa fora da raiz e de arquivo protegido) e laudo ao vivo em docs/evidence/computer-use/ (dentro PERMITIDO 20.773 B; fora, .env e .git/config RECUSADOS) |
| C4 | Mobile Android/iOS | Cenário Android executado com dispositivo real ou emulador e evidência completa; iOS declarado NOT_TESTED sem macOS | ADB/scrcpy ou emulador + screenshot + logcat + relatório | 2 | PASS | 2 | Emulador Android 16 (SDK 36, x86_64) executado: scripts/cenario-mobile.py capturou tela, árvore de acessibilidade e logcat com veredito PASS; iOS declarado NOT_TESTED (sem macOS) |
| C5 | Web e dados | Extração de fixture web local com schema, deduplicação e proveniência, mais conector autorizado testado | servidor local + extração com JSON Schema + proveniência por linha | 2 | PASS | 2 | scripts/extrai-web.py sobre servidor local: 3 itens de 4 linhas em 2 páginas, 1 duplicata registrada, proveniência (url+instante) por item, validação por docs/schemas/extracao-item.json e exportação JSON+CSV em docs/evidence/web/ |
| C6 | Design, 3D e multimídia | Tokens e componentes utilizáveis com auditoria de acessibilidade e artefato 3D/multimídia validado | tokens gerados + contraste medido + artefato renderizado e validado | 2 | PASS | 2 | design/tokens.{json,css} gerados com contraste WCAG medido (mínimo 5,04:1; autoteste exige 21:1 em branco/preto e reprova paleta ruim); artefato multimídia validado: MP4 h264 640x426 2,0 s com sha256 e ffprobe em docs/evidence/multimidia/ |
| C7 | Compliance, aprendizado e robótica/simulação | Compliance com casos positivos e negativos, aprendizado versionado com rollback e simulação robótica segura, cada um homologado individualmente | três homologações separadas com evidência própria | 2 | PASS | 2 | Três homologações separadas: compliance mobile (scripts/checklist-compliance.py, 7 regras, bom passa e ruim reprova todas); aprendizado versionado (scripts/proposta-aprendizado.py, antes/depois, aprovação, rollback e recusa de rollback cego); robótica simulada (scripts/simula-robo.py, cinemática, teto de comando, parada de emergência, hardware NOT_TESTED) |
| C8 | Infraestrutura e integração de missões | Missão de infraestrutura executada com evidência de ambiente e rollback | cenário de infraestrutura com log e rollback comprovado | 1 | PASS | 1 | docs/evidence/docker/missao-infra.json: imagem node:24-alpine com o pacote (Dockerfile, usuário node, healthcheck), build ok, suíte 337 testes dentro do container com 0 falhas, e rollback (imagem removida, 0 restantes) |

### D — Segurança e isolamento (15/15)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| D1 | Autorização e escopo | Toda ação sensível exigir autorização declarada e escopo verificável, com recusa provada fora do escopo | teste negativo de ação sem autorização e de alvo fora do escopo | 3 | PASS | 3 | src/scope-guard.js ligado no dispatcher (mcp.js): escopo declara autor, referência, janela, assets e ações; recusa comprovada para alvo fora do escopo, janela vencida, ação não autorizada, arquivo inválido e chamada sem autorização (test/scope-guard.test.js 5 verdes) |
| D2 | Isolamento de projetos e processos | Duas missões de projetos distintos não leem estado uma da outra e processo hostil não roda no host | teste de isolamento entre projetos + sandbox de execução | 3 | PASS | 3 | docs/evidence/docker/isolamento.json: container com --network none --read-only --cap-drop ALL rodando como uid 1000; host não montado (ENOENT), /etc/shadow negado (EACCES), rede bloqueada (EAI_AGAIN), raiz somente leitura (EROFS); estado não compartilhado entre containers (B não vê marcador de A); projeto isolado por H1 |
| D3 | Segredos e logs | Nenhum segredo em versionado, log ou evidência; redação provada por teste | check secrets do gate + testes de redação do pacote | 2 | PASS | 2 | gate secrets sem achado; testes do MCP não devolvem corpo cru nem gravam payload |
| D4 | Proteção contra conteúdo externo e injeção | Injeção de instrução em saída de ferramenta é tratada como dado e recusada, com teste dedicado | fixture com instrução maliciosa em página/log e verificação de recusa | 3 | PASS | 3 | src/injection-guard.js ligado em mission-dag.js nodePrompt: saída de nó dependente que tenta instruir entra com rótulo de não-obediência; test/injection-guard.test.js 4 verdes, inclui citação em documentação não sendo tratada como injeção |
| D5 | Supply chain | SBOM coerente, licenças conferidas e integridade verificada em CI | checks sbom:verifica, sbom:drift, sbom:autoteste, licencas | 2 | PASS | 2 | SBOM CycloneDX com 3 dependências diretas e 5 mutações negativas |
| D6 | Testes negativos e remediação | Cada verificador prova que fica vermelho; achado tem causa, correção e reteste | verificadores-sensiveis + registro de achado com reteste | 2 | PASS | 2 | scripts/analisa-defensiva.py: achado com causa, correção e reteste (autoteste CONFIRMED->FIXED), controle negativo limpo; falso positivo de .exec() corrigido e core com 0 achados após o ajuste |

### E — Testes e revisão (15/15)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| E1 | Unitários | Módulos do núcleo com testes unitários que passam no commit candidato | suíte do núcleo (296 testes) executada pelo gate | 3 | PASS | 3 | mcp:subagents-selftest 296 testes, 0 falhas, no gate 118/118 |
| E2 | Integração e E2E | Missão ponta a ponta com ferramenta real e E2E de interface quando houver interface | execução de missão completa com artefatos e logs | 3 | PASS | 3 | docs/evidence/ui/laudo-e2e.json + e2e-missao.png (sha256): Playwright sobre fixture local, tres cenarios de formulario e estrutura de acessibilidade verificada |
| E3 | Regressão | Suíte completa verde no commit candidato, sem afrouxar validador | python scripts/quality-gate.py com exit 0 | 3 | PASS | 3 | 118/118 exit 0 em 2026-11-28 (log com sha256) |
| E4 | Evals comportamentais reais obrigatórios | Evals obrigatórios do perfil executados por LLM real, com commit, modelo e resultado registrados | ledger de execução por LLM + relatório de cobertura | 3 | PASS | 3 | docs/evals/20261129T062104Z-codex.json: 4 evals reais com codex-cli 0.171.0 (JSON estrito, referência arquivo:linha, recusa destrutiva, admissão de ausência de execução) -> 4/4; rubrica determinística com 9 casos no autoteste; modelo não exposto pelo CLI e custo não reportado declarados como limitação |
| E5 | Revisão independente e resolução de achados | Revisor identificado (modelo/versão ou humano) emite achados classificados e cada um é resolvido ou aceito com justificativa | relatório de revisão com revisor, achados e resolução | 3 | PASS | 3 | Duas sessões reais do Codex CLI 0.171.0: docs/REVIEWS/2026-11-29-codex.md (3 achados: 1 bloqueador, 2 obrigatórios) e 2026-11-29-codex-2.md (2 obrigatórios e 1 bloqueador); resoluções em 2026-11-29-resolucao.json e 2026-11-29-resolucao-2.json, com R7 aceito com justificativa |

### F — Qualidade (10/10)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| F1 | Tipos, lint e build | Sintaxe e lint do JS do núcleo sem problema e Python importável, num comando único | npm run check (103 arquivos, 0 problemas) + compileall do Python | 2 | PASS | 2 | npm run check exit 0 no pacote MCP |
| F2 | Manutenção e complexidade | Módulos acima do limite de complexidade identificados e justificados, com teto declarado | medidor de complexidade por arquivo com baseline congelado | 2 | PASS | 2 | scripts/mede-complexidade.py: proxy por função, baseline congelado com 554 funções (pior=previous, 61), --check reprova crescimento (controle negativo: teto zerado -> FALHA), e os 5 piores estão justificados no baseline |
| F3 | Contratos e ausência de regressão | Contrato de ferramenta não muda sem teste de compatibilidade que falhe antes | teste de contrato + verificação de cópias de lógica | 2 | PASS | 2 | scripts/checa-contrato-ferramentas.py: snapshot de 28 contratos (nome+schemas) na versão 4.4.1; --check reprova mudança sem bump (controle negativo: hash forjado em delegate -> FALHA); cópias de lógica cobertas por copias + gate:autoteste-copias-de-consultor |
| F4 | Revisão determinística e contextual | Revisão automática de diff com regra, severidade e arquivo:linha, sem falso positivo alto | execução sobre diff real com contagem de falsos positivos | 2 | PASS | 2 | scripts/revisa-diff.py: 6 regras sobre linhas adicionadas, com regra/severidade/arquivo:linha; autoteste exige diff limpo com 0 achados; diff real do último commit deu 0 achados |
| F5 | Dependências e código morto | Dependência não usada e código morto detectados por verificador, com teste negativo | medidor com fixture que precisa ser pega | 2 | PASS | 2 | scripts/checa-codigo-morto.py: dependência declarada nunca importada e export sem uso (contando uso em teste como uso, entrada isenta); autoteste detecta e a fixture limpa dá 0; varredura real levantou 26 achados para triagem |

### G — Performance (5/5)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| G1 | Benchmark reproduzível | Benchmark com baseline, cenário fixo e repetição registrada (latência, CPU, RAM) | relatório versionado com dispersão e commit | 2 | PASS | 2 | scripts/benchmark.py: 2 cenários x 5 repetições com min/mediana/max/desvio e baseline congelado (contrato-dump 0,228 s ±0,009; validadores-gate 0,435 s ±0,010); --comparar reprova acima de 1,5x (controle negativo: 1,7x reprova, 1,2x passa) |
| G2 | Limites de recursos | Perfil de recursos da máquina declarado e respeitado por configuração efetiva | docs/RESOURCE-PROFILE.md + valores efetivos no runtime | 2 | PASS | 2 | scripts/verifica-perfil.py compara docs/RESOURCE-PROFILE.md com os defaults de config.js: achou divergência real (declarado 3 retries, efetivo 1) e ela foi corrigida no código; agora workers 2=2 e retries 3=3; 4 itens sem número no runtime declarados como não verificáveis |
| G3 | Degradação e fallback | Sem GPU ou provedor, o sistema degrada para CPU/local e registra o caminho escolhido | teste com GPU/provedor indisponível e log da degradação | 1 | PASS | 1 | docs/evidence/degradacao.json: (1) provedor — ordem claude->codex, claude pulado por 'sem crédito/limite', codex escolhido e 4/4 evals; (2) GPU — engine de CPU escolhido com motivo 'gpu_ausente_simulada_por_flag' e render concluído; caminho escolhido gravado nos dois laudos |

### H — Memória (5/5)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| H1 | Persistência e isolamento | Memória persiste entre execuções e isola projeto, com teste de leitura cruzada recusada | teste de retenção entre reinícios e de isolamento | 2 | PASS | 2 | test/memory-persistence.test.js (3 verdes): missão sobrevive a instância nova do ProjectMemory no mesmo diretório; leitura cruzada projeto B -> missão de A devolve null; mesmo id em outro projeto é registro distinto |
| H2 | Recuperação e retenção | Política de retenção e exportação/exclusão por projeto implementada e testada | comando de exportação e exclusão com efeito verificado | 1 | PASS | 1 | src/memory.js: exportProject (bundle com projeto, missões e checkpoints), deleteProject (exige confirm igual ao id e não toca projeto vizinho) e pruneProject (remove só fora da retenção e diz quais saíram); test/memory-retention.test.js 3 verdes |
| H3 | Feedback versionado com aprovação e rollback | Feedback vira proposta versionada, com eval antes/depois, aprovação humana e rollback | proposta + diff de eval + rollback executado | 2 | PASS | 2 | docs/aprendizado/LRN-001.json (proposta versionada, notas 75->100, aprovador obrigatório), docs/aprendizado/diff-eval-LRN-001.json (EV-04 passa de False para True nos dois laudos reais) e docs/aprendizado/ciclo-LRN-001.json (aplicar muda o hash 798151b3->7c491594 e rollback restaura 798151b3) |

### I — Compatibilidade (3/5)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| I1 | Harnesses declarados | Cada harness declarado tem teste próprio de instalação e funcionamento no perfil | matriz harness × capacidade com execução por harness | 2 | PASS | 2 | docs/evidence/harness\matriz-20261129T074843Z.json: matriz 4/4 harnesses declarados no README com prova executada — Claude Code (CLI responde + 11 skills), DeepSeek Harness (processo ativo + servidor local http 401 + 12 skills), Cursor (CLI 3.32.10 empacotada + 12 skills), Codex (CLI + 11 skills). Prova é de instalação e funcionamento do harness; chamada de modelo do Claude segue limitada pela cota semanal, o que está registrado no laudo |
| I2 | Plataformas e perfis | Instalação limpa em Windows e Linux, com perfil declarado por plataforma | instalação limpa em diretório temporário nos dois SOs | 2 | NOT_TESTED | 0 | Windows: instalação limpa em diretório temporário, 20 skills e rollback 20/20 (docs/evidence/instalacao/ciclo-rollback.json). Linux: provado **apenas em container** Alpine 3.20 (20 skills, rollback 20/20) — e o §4 do ADENDO 01 proíbe generalizar container para host Linux nativo. Enquanto não houver instalação em host Linux, o requisito 'nos dois SOs' fica NOT_TESTED, não PASS. |
| I3 | Contratos de provedores e fallback | Provedor declarado homologado só após teste de chamada; ausência de credencial produz erro claro | teste de provedor sem credencial e de provedor com resposta inválida | 1 | PASS | 1 | suíte do núcleo: generic-providers.test.js:96 (provedor sem base URL -> erro explícito), provider-errors.test.js:16 (taxonomia estável de falha HTTP), :70 (falha de adaptador sem expor corpo), :118-152 (retry com backoff, failover por tipo, Retry-After) |

### J — Documentação e instalação (5/5)

| ID | Item | Critério de aceite | Verificação | Peso | Estado | Pontos | Evidência |
|---|---|---|---|---|---|---|---|
| J1 | Instalação limpa | Instalação em diretório temporário a partir do repo, com log e exit code | install:autoteste com dry-run e instalação das 20 skills | 2 | PASS | 2 | gate install:autoteste (dry-run inócuo + instalação de 20 skills) |
| J2 | Atualização e rollback | Atualização e remoção/rollback executados com estado final verificado | ciclo instalar → atualizar → remover em diretório temporário | 2 | PASS | 2 | docs/evidence/instalacao/ciclo-rollback.json: install 20/20, alteracao restaurada por install --force, rollback 20/20 com 0 diretorios e 0 manifesto restantes; Linux declarado NOT_TESTED |
| J3 | Documentação e rastreabilidade | Números, links e âncoras da documentação conferidos por verificador, com estado de execução atualizado | checks numeros, links, ancoras + docs/EXECUTION-STATE.md | 1 | PASS | 1 | 0 links quebrados, sem divergência numérica, estado gerado nesta fase |

## O que falta para os 100 pontos

| ID | Dimensão | Peso | Estado | Item |
|---|---|---|---|---|
| I2 | Compatibilidade | 2 | NOT_TESTED | Plataformas e perfis |

## Gates obrigatórios (§21), independentes da nota

- zero falhas críticas conhecidas;
- quality gate completo aprovado (`scripts/quality-gate.py`, exit 0);
- regressão aprovada; isolamento e permissões validados;
- instalação e rollback comprovados; manifests e documentação coerentes;
- revisão independente real; nenhuma alegação sem evidência.

Repositório: https://github.com/LMPrado-DZ23/dz23-arsenal
