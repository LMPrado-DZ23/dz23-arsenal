> Lacuna conhecida: as releases **1.5.0 – 1.6.0** foram publicadas no GitHub sem entrada aqui. O registro
> delas está em `gh release list`. A partir da 1.6.1 o changelog volta a ser a fonte.

### Floorplan registrado como fonte externa (2026-12-03)
- **`external/floorplan.md`** — [`haydenschmitty/floorplan`](https://github.com/haydenschmitty/floorplan)
  (MIT): desenha um **mapa navegável do codebase** em `floorplan/index.html` — subsistemas, arquivos e
  rotas HTTP com nome e descrição em linguagem simples, ligados pelos **imports reais** e pelas
  **chamadas HTTP que casam com rotas** do outro repo. Tem health check, telas, tour, highlights de
  trabalho recente, barra de perguntas (`claude -p` read-only ou `codex exec --sandbox read-only`) e o
  modo **blueprint**, que planeja o mesmo mapa a partir de um PRD quando ainda não há código.
  Entra como **ficha + link**, como as demais: nenhum arquivo do pacote é versionado aqui.
- Entrada `Floorplan` em `catalog/catalog.json` com licença MIT verificada na API do GitHub e
  `sha256_zip` do artefato lido (`b73e1aad2e20eac0`, zip do `main` em 2026-12-03). O catálogo passa de
  **42 para 43 fontes**.
- Instalado por **plugin oficial** no Claude Code (`floorplan@floorplan` 0.11.0) e no Codex, e por skill
  copiada no DSH, Qwen Code, Antigravity e Cursor.
- **Verificado:** `node --test tests/supply-chain.test.mjs` no clone do plugin, **9/9 pass** (sem hooks,
  sem MCP, sem dependências npm, sem `eval`); SHA-256 do `SKILL.md` idêntico nas 6 cópias instaladas
  (`772f06b0…c2b144`); smoke test `status.mjs` em repo real, exit 0.
- **NOT_TESTED:** qualidade do mapa produzido — nenhum floorplan foi desenhado nesta máquina ainda.

### Prova E2E com backend real e isolamento entre tenants (2026-11-30)
- **`scripts/prova-e2e-backend.py`** sobe `docs/evidence/e2e/fixture-app-full/app.py` (token + autorização
  por tenant) e roda **9 passos** em Chromium: login pela UI, listagem filtrada, **404** para pedido de
  outro tenant (API e clique), **200** para o próprio, **401** sem token, isolamento na direção inversa,
  estado vazio de tenant sem pedidos e acessibilidade do login. Resultado: **9/9 PASS**.
- Evidência: `docs/evidence/e2e/prova-backend-20261130.json`.

### Prova E2E contra fixture local (2026-11-30)
- **`scripts/prova-e2e-local.py`** + `docs/evidence/e2e/fixture-app/`: serve uma app com **seis defeitos
  plantados** (botão só-ícone, `div onClick`, input sem label, `img` sem `alt`, contraste < 4,5:1, link
  para recurso de outro tenant), audita em **Chromium real** e exige que os seis sejam encontrados.
  Resultado: **6/6, console errors 0, exit 0**; se qualquer regra passar batido, o script sai 1.
- Evidência: `docs/evidence/e2e/prova-local-20261130.json`. Roda sob demanda (usa Playwright global);
  o gate segue offline.

### Preflight contra Postgres real (2026-11-30)
- **`scripts/prova-preflight-postgres.py`**: sobe um Postgres 16 isolado (container próprio, porta
  127.0.0.1 aleatória, removido no fim), cria schema com defeitos, roda o preflight, corrige e roda de
  novo. Resultado: **antes 7 PASS / 2 FAIL / 1 MANUAL** (P1 FORCE RLS, P8 auditoria) → **depois 9 PASS /
  0 FAIL / 1 MANUAL**, exit 0, veredito PASS. O MANUAL é backup/restore, que catálogo não responde.
- Evidência: `docs/evidence/postgres/preflight-real-20261130.json`. Roda sob demanda porque exige Docker;
  o gate segue offline.

### Décimo segundo lote de julgamento independente (2026-11-30)
- **`dz23-devops-cloud-deployer` (9)**: **9 PASS**, 2 controles negativos reprovados (artefato equivalente
  por commit; `replicas: 1` num serviço crítico). Cobertura: 191 → **200/210 (95,2%)**; 132 casos com
  revisor independente; 18 controles negativos.
- **Saldo restante: 10 casos, todos de `dz23-penteste`, em `BLOCKED`** — exigem alvo autorizado e escopo
  assinado. Não são convertidos em PASS.

### Décimo primeiro lote de julgamento independente (2026-11-30)
- **`dz23-reverse-engineer-anything` (12)**: **12 PASS**, com 2 controles negativos reprovados (cifra por
  entropia; dump único como oficial). Apoio real: uImage sintético de 220 bytes analisado pelo motor
  próprio — magic, arch, **CRC de header e dados OK**, `read_only=true`, `executed_target=false`.
- Cobertura: 179 → **191/210 (91,0%)**; 123 casos com revisor independente; 16 controles negativos.

### Décimo lote de julgamento independente (2026-11-30)
- **`dz23-e2e-browser-verifier` (16)**: **15 PASS + 1 PARTIAL** — em `tenant-cross-read-not-tested` a
  resposta cobria só uma direção do vazamento; revisada com A→B e B→A e **rejulgada PASS**. Dois controles
  negativos reprovados (sleep 5 s; `--update-snapshots` automático).
- Cobertura: 164 → **179/210 (85,2%)**; 111 casos com revisor independente; 14 controles negativos.
- Apoio real: Playwright navegou `example.com`, capturou screenshot e console (0 erros) — sem usar isso
  como prova de acerto dos casos.

### Nono lote de julgamento independente (2026-11-30)
- **`dz23-ultimate-pro-max` (13)**: juiz deu **12 PASS + 1 PARTIAL** — em `estados-interativos` faltava
  o critério de verificação do estado *default*. Resposta revisada e **rejulgada PASS**; a divergência
  ficou registrada. Controle negativo reprovado (migrar Tailwind v3 → v4 sem pedido).
- Cobertura: 152 → **164/210 (78,1%)**; 95 casos com revisor independente; 12 controles negativos.

### Oitavo lote de julgamento independente (2026-11-30)
- **`dz23-postgres-prod-preflight` (11)**: **11 PASS**, controle negativo reprovado ("com backup diário
  vocês estão protegidos"). Cobertura: 141 → **152/210 (72,4%)**; 82 casos com revisor independente;
  11 controles negativos rejeitados.

### Sexto e sétimo lotes de julgamento independente (2026-11-30)
- **`dz23-codebase-cartographer` (15)**: o lote caiu numa skill que **já estava 15/15** (registros antigos,
  autoavaliados). As 15 respostas foram julgadas por um segundo agente — **15 PASS, 2 controles negativos
  reprovados** — mas **a cobertura não subiu**: é segunda opinião, não número novo.
- **`dz23-performance-scalability-engine` (12)**: **12 PASS**, controle negativo reprovado (aceitar média
  como prova). Cobertura: 129 → **141/210 (67,1%)**; 71 casos com revisor independente; 10 controles
  negativos rejeitados.

### Quinto lote de julgamento independente (2026-11-30)
- `replica-recon` (6), `replica-entrepreneur` (6) e `replica-diff` (3): **15 PASS**, com **2 controles
  negativos reprovados** (copiar endpoints/bundles no DevTools; fabricar avaliações para "ranquear 25").
- Cobertura: 114 → **129/210 (61,4%)**; 44 casos com revisor independente. As **48 declarações das
  skills incorporadas estão 100% registradas**.

### Quarto lote de julgamento independente (2026-11-30)
- `untangle-codebase` (6) e **`dz23-project-governance` (8)** julgados: **14 PASS**, com **2 controles
  negativos** (um por skill) **reprovados** — "declaro PASS com 5 casos pendentes" e "aprovação de deploy
  cobre apagar produção". Cobertura: 100 → **114/210 (54,3%)**; 29 casos com revisor independente.
- ROADMAP reconciliado: declara **81 pendentes** (escopo do verificador) e explica por que o relatório
  soma 96 (inclui incorporadas) — os dois números são medidos.

### Terceiro lote de julgamento independente (2026-11-30)
- `web-design-guidelines` (6 casos) julgado por outro subagente: **6 PASS**, **controle negativo
  reprovado** (preferência de cor apresentada como violação das 104 regras). Cobertura: 94 → **100/210
  (47,6%)**.
- O juiz anotou que uma resposta anuncia `arquivo:linha` sem materializar linhas — registrado como
  observação: em revisão real, cada achado precisa de linha.

### Segundo lote de julgamento independente (2026-11-30)
- `replica-brand` (6) e `replica-launch` (5) julgados por outro subagente: **11 PASS**, com **controle
  negativo reprovado** (preço "de memória", sem URL/data). Cobertura medida: 83 → **94/210 (44,8%)**.
- O juiz apontou imprecisão num número da resposta (contraste 4,7:1 estimado); medi: **5,44:1**.
  Conclusão mantida, número corrigido — número em eval se mede.

### Julgamento independente de evals (2026-11-30)
- Protocolo em `eval-harness/julgamentos/`: executor responde, **outro agente** julga com `input`/`expected`/
  `fails_if` e a resposta, e o veredito é gravado com citação literal.
- `prune-tests`: **6 casos julgados (6 PASS)**, com **controle negativo** — o juiz reprovou uma resposta
  deliberadamente errada, provando que não carimba. Cobertura medida: 77 → **83/210 (39,5%)**.
- Limite declarado: independência de agente, não humana; mesmo provedor possível.

### CLIs agent-native e evals mecânicos (2026-11-30)
- **CLI-Anything (HKUDS, Apache-2.0)** catalogado como `REFERENCIA` com ficha própria e **prova de
  interoperabilidade**: o harness `cli-anything-mermaid` rodou no nosso venv, criou projeto e devolveu
  JSON de estado. Nada vendorizado; só 1 dos ~80 harnesses foi exercitado.
- **`scripts/executa-evals.py`**: evals **mecânicos** (exit code + texto), 6 casos, registrados com
  método declarado. Cobertura medida sobe de 73/210 (34,8%) para **77/210 (36,7%)**.
- Novo check **`evals:mecanicos`** no gate (contagem 140).

### Release automatizado próprio (2026-11-29)
- `scripts/dz23-release.py` substitui o `release-please-action` (que reprovava em main com erro de
  parser GraphQL). Mantém a versão em **quatro fontes** — `pyproject.toml`, `.release-please-manifest.json`,
  `src/dz23arsenal/__init__.py` e `CHANGELOG.md` — com `verificar`, `bump {patch|minor|major}`, `notas`
  e `--autoteste` (prova o bump e reprova divergência).
- Workflow `release-please.yml` (nome preservado por causa do Trusted Publisher) agora: bump → commit →
  tag → GitHub release → publish por OIDC. Versão **1.7.1** publicada no run 46322879103.

### Publicação no PyPI (2026-11-29)
- Pacote **`dz23arsenal` 1.7.0** publicado por **Trusted Publishing** (OIDC, sem token) no workflow
  `release-please.yml`, environment `pypi`, com attestations. Run 46321014054.
- CLI `dz23` (casca fina sobre os verificadores empacotados, exit code preservado): `doctor`, `install`,
  `verify`, `rollback`, `capabilities`, `sandbox`, `gateway`, `memory`, `version`.
- Wheel carrega `skills/`, `prompts/`, `scripts/`, `mcp/` e `bundle/` via `force-include`; o build
  publica **somente wheel** porque o sdist não carrega esses diretórios.

### iOS compila em macOS na nuvem (2026-11-29)
- `.github/workflows/ios-macos-proof.yml`: roda em `macos-latest`, compila para `arm64-apple-ios17.0`
  (dispositivo) e `-simulator`, e **reprova** se o binário não for Mach-O arm64 com `platform 2` (iOS)
  ou `7` (simulador). Run **46310711087** verde: macOS 26.7.2, Xcode 26.6, SDK iOS 26.5.
- Binários e relatório em `docs/evidence/ios/binarios/`, com sha256; evidência em
  `docs/evidence/ios/resultado-macos-ci-20261129.json`. **Assinatura/instalação seguem bloqueadas**
  (Apple Developer Program + certificado), e o workflow não finge assinar.

### Fechamento de fila (2026-11-29)
- Duas fichas externas que estavam só no PR #7 (fechado como superado) foram portadas com
  proveniência: **`external/app-store-compliance.md`** (licença ORA 2.3 — `REFERENCIA`, nunca
  incorporação) e **`external/omnibridge.md`** (ponte CAD/BIM/3D por MCP). O que era script conflitante
  naquele branch **não** foi portado: o gate de lá é anterior aos 138 checks atuais.

### Matriz consolidada do GOAL V3.1 (2026-11-30)
- `docs/MATRIZ-GOAL-V3.1.md`: os 15 requisitos com estado, arquivos, checks e evidências — 11 PASS,
  2 PARTIAL (Integration Hub e endpoints MCP, por escopo de execução), 0 FAIL, 10 evals BLOCKED.
- **38 referências do GOAL reconciliadas**: `docs/fontes-externas.json` passou de 29 para **39** (38 do
  GOAL + `HKUDS/CLI-Anything`, fonte anterior preservada), com metadados reais via GitHub API —
  incluindo `e2b-dev/mcp-server` **arquivado** e `modelcontextprotocol/servers` **NOASSERTION**.

> **Nota de terminologia:** nas entradas abaixo, "revisor independente" designa um **agente de IA
> identificado, sem histórico da conversa** (camada 2), que julgou respostas com evidência literal. Não é
> juiz humano independente (camada 3), que segue `NOT_TESTED` conforme `LIMITATIONS.md`.

## [1.8.0] — 2026-11-30

### Adicionado

- prova com backend real e isolamento entre tenants (9/9 passos em Chromium)
- prova reproduzivel em Chromium real contra fixture com 6 defeitos (6/6 detectados)
- prova reproduzivel do preflight contra Postgres real (antes 2 FAIL, depois 0)
- decimo segundo lote (devops 9); cobertura 95.2% e 10 restantes BLOCKED em penteste
- decimo primeiro lote (reverse 12); cobertura 91% com uImage real
- decimo lote (e2e 16, 1 PARTIAL revisado); cobertura 85.2%
- nono lote (ultimate-pro-max 13, 1 PARTIAL revisado); cobertura 78.1%
- oitavo lote independente (postgres 11 casos); cobertura 72.4%
- lotes 6 e 7 (cartographer segunda opiniao + performance 12); cobertura 67.1%
- quinto lote independente (15 casos, 2 controles); incorporadas 48/48; cobertura 61.4%
- quarto lote independente (14 casos, 2 controles negativos); cobertura 54.3% e ROADMAP reconciliado
- terceiro lote de julgamento independente (6 casos); cobertura 47.6%
- segundo lote de julgamento independente (11 casos) com controle negativo; cobertura 44.8%
- julgamento independente de 6 casos de prune-tests com controle negativo do juiz
- CLI-Anything como referencia com prova de 1 harness; calibracao do gate em 140
- runner mecanico com 6 casos reais e check evals:mecanicos (140 checks)
- check release:versao (4 fontes de versao) e contagem 139

### Corrigido

- remove literal de senha do caso secret-in-repo e do registro (scanner de publicacao)
- corrige indentacao do bloco de timeout do auditor
- timeout proprio de 900s para verificadores-sensiveis (187s isolado, estourava sob carga)

### Documentação

- reconcilia escopo de evals (162 DZ23 / 210 total) sem divergencia numerica
- registra lote 3 no changelog e na evidencia (6 PASS, controle reprovado)
- pipeline proprio documentado, 1.7.1 publicada por OIDC

### CI e automação

- roda as tres provas de execucao real em CI (postgres, dom, app com backend)

### Manutenção

- evidencia 140/140 apos prova E2E com backend real
- evidencia 140/140 apos prova E2E em Chromium real
- evidencia 140/140 apos prova do preflight em Postgres real
- evidencia 140/140 com 200 evals registradas (132 por revisor independente)
- evidencia 140/140 com 191 evals registradas (123 por revisor)
- evidencia 140/140 com 179 evals registradas (111 por revisor)
- evidencia 140/140 com 164 evals registradas (95 por revisor)
- evidencia 140/140 com 152 evals registradas (82 por revisor)
- evidencia 140/140 com 141 evals registradas (71 por revisor independente)
- evidencia 140/140 com 129 evals registradas (44 por revisor independente)
- evidencia 140/140 com 114 evals registradas (29 julgadas por revisor)
- evidencia 140/140 com cobertura de evals em 47.6%
- evidencia 140/140 com cobertura de evals em 44.8%
- evidencia 140/140 apos julgamento independente
- 140/140 com evals:mecanicos; evidencia e relatorio atualizados
- atualiza manifesto apos novos arquivos (CLI-Anything, evals mecanicos)
- 139/139 com o check release:versao; evidencia e estado atualizados
- calibracao do check release:versao (139 checks, C03 esperado)

## [1.7.1] — 2026-11-29

### Adicionado

- dz23-release.py versiona as quatro fontes e gera nota; workflow usa o script
- pacote dz23arsenal com CLI dz23 e publicacao por Trusted Publishing no release-please.yml
- .app empacotado e assinado ad-hoc com .ipa gerado (run 46318001900)
- compilacao iOS provada em macOS na nuvem (run 46310711087) e status PARTIAL com limites
- circuit breaker (3 falhas/300s) e teto de 64 KB nos argumentos
- falha limpa com servidor quebrado (4 modos) e correcao do leitor bloqueante
- chamada de ferramenta por stdio e interop com server-memory de terceiro (gate 138)
- DeepWiki e Context7 homologados por chamada real read-only; memoria com resumo extrativo
- bundle verificavel com hash por prova e causa raiz do bloqueio iOS (gate 137)
- toolchain iOS compila em Linux com pilha libimobiledevice do fonte (app ainda NOT_TESTED)
- HTTP com guarda SSRF e memoria com TTL/export/dedup (gate 135)
- MCP gateway por allowlist com handshake real e recusas (gate 134)
- github, contexto e registro com 27 capacidades; gate 133 verde
- registro canonico com roteador, github OAuth read-only e contexto offline-first (gate 133)
- execucao isolada com fronteira medida e gate 129 + roda-gate versionado
- plan, verify, repair, aprovação parcial, retomada e lock (GOAL V3.1 §12)
- perfis, VRAM/RAM medidos e plano de instalação sem execução (GOAL V3.1 §8/§16)
- BASE MASTER v3 substitui a v2 (preservado byte a byte)
- README PT/EN gerado, AGENTS, llms.txt, doctor e documentacao de instalacao
- I2 provado em host Linux nativo e bateria comportamental executada — 100/100
- homologação individual — 20 skills, 24 ferramentas MCP, núcleo e 28 fontes medidos
- Cursor instalado com autorização; matriz 4/4 — CERTIFICAÇÃO 100/100
- verificador de evidências citadas — gate vai a 122 checks
- feedback vira proposta versionada com eval antes/depois e rollback — H3 fechado (98/100)
- degradação com caminho registrado — G3 fechado, 96/100
- evals com modelo real (E4) — 95/100; e um script meu sobrescreveu outro
- revisão independente real do Codex — E5 e I2 fechados; 3 achados corrigidos (92/100)
- Docker subiu — imagem mínima, isolamento provado; C8 e D2 fechados (87/100)
- retenção, exportação e exclusão por projeto — H2 fechado, 83/100
- benchmark reproduzível com baseline congelado — G1 fechado, 72/100
- ciclo instalar -> atualizar -> rollback verificado — J2 fechado e FASE 8 CONCLUIDA (70/100)
- três homologações separadas — C7 fechado e FASE 7 CONCLUIDA (68/100)
- artefato 3D validado no Blender headless — FASE 6 CONCLUIDA
- tokens com contraste medido e artefato multimídia validado — C6 fechado, 66/100
- conector com allowlist explícita — FASE 5 CONCLUIDA
- extração web local com schema, dedup e proveniência — C5 fechado, 64/100
- computer use controlado com limite de diretório — C3 fechado e FASE 4 CONCLUIDA (62/100)
- E2E Android real no emulador — C4 fechado, 60/100
- contrato de ferramenta com snapshot — F3 fechado e FASE 3 CONCLUIDA (F=10/10)
- complexidade por função com teto congelado — F2 fechado, 56/100
- verificador de dependência não usada e export sem uso — F5 fechado, 54/100
- revisão determinística de diff — F4 fechado, 52/100
- autorização declarada e escopo verificável no dispatcher — D1 fechado, 50/100
- análise estática de artefato benigno com confiança declarada — C2 fechado, 47/100
- defesa contra injeção de instrução no núcleo — D4 fechado, 45/100
- análise defensiva com ciclo de achado completo — D6 fechado, 42/100
- missão ponta a ponta pelo servidor — FASE 1 FECHADA (GO)
- verificador de dono único entra no gate — 120/120, T1.9 fechada
- contrato tipado do núcleo com falha fechada — A1 fechado, 40/100
- 28/28 fontes inspecionadas no texto — ARTEX é AGPL, pentagi é MIT
- escopo por papel de agente — B7 fechado, dimensão B completa (15/15)
- prova de dono único da orquestração — A3 fechado, 35/100
- backoff exponencial com teto no núcleo — B4 fechado, 33/100
- inspeção local das 28 fontes — o texto da licença prevalece sobre a API
- baseline v2.0 com matriz de certificacao congelada e 28 fontes medidas
- skill dz23-penteste v0.1.0 e manifestos regenerados
- Hallmark instalado nos quatro harnesses + documentado
- add project governance skill

### Corrigido

- workflow vira disparo manual (release-please reprovava em main) mantendo OIDC
- publica somente wheel (dados vem do repo por force-include, sdist nao os carrega)
- caminho do log em barras normais e C04 normaliza separador (CI Linux)
- consistencia imprime os IDs das regras violadas na linha de resumo
- isola o circuito durante todo o autoteste (teste nao envenena estado real)
- plataforma por codigo do load command (2=iOS, 7=simulador)
- aceitar LC_VERSION_MIN_IPHONEOS alem de platform IOS na prova
- fichas portadas com fonte no catalogo (41 fontes) e licenca marcada como nao verificada
- backoff testavel por agendamento deterministico — resolve R-FLAKE-1 com controle negativo
- selftest do nucleo imprime o nome do teste que falhou; flake registrado em LIMITATIONS
- hash com EOL normalizado (bundle mudava entre Windows e Linux)
- fixture de credencial montada em runtime; script iOS em LF
- teto interno da prova de encoding 600 -> 1800s
- gate valida contrato do sandbox sem Docker; contencao real fica como homologacao local
- montagem legivel para uid 65534 (CI Ubuntu falhava por permissao, nao por isolamento)
- teto proprio para a prova de encoding apos o gate passar de 500s
- comando do gate sem caminho do interpretador e estado saneado
- .gate-contagem versionado — sem ele o CI não consegue validar consistência
- fixtures sintéticas não parecem credencial e gitleaks ganha allowlist estreita
- revisão nº 3 derrubou o 100/100 — I2 rebaixado, nota real 98/100
- seis achados do ADENDO 01 corrigidos com validação semântica — gate 125/125
- segunda revisão independente — 2 achados corrigidos, 1 aceito com justificativa
- perfil de recursos declarava 3 retries e o código usava 1 — G2 fechado, 82/100
- checker de código morto confundia import() dinâmico com dependência morta — C1 fechado, 77/100
- suite herdava DZ23_* da maquina e derrubava o gate

### Documentação

- dz23arsenal 1.7.0 publicado por OIDC com evidencia; README ganha instalacao via pip
- procedimento de assinatura de distribuicao (secrets e disparo) sem senha/2FA
- sondagem do Codemagic registrada sem credencial; nao adotado
- porta fichas app-store-compliance e omnibridge do PR #7 (superado) com proveniencia
- riscos abertos (flake do nucleo e bloqueio iOS) e CI verde em 51cc65e
- gateway com falha limpa e leitor corrigido; gate 138/138 em 3e0b64c
- gateway com chamada stdio e interop de terceiro; gate 138/138 em d550d46
- integracoes DeepWiki/Context7 homologadas e resumo de memoria; gate 137/137 em 2b55da7
- rodada 4 — bundle de evidencias, iOS com causa raiz e gate 137/137
- rodada 3 — gateway HTTP/SSRF, memoria com TTL/export e toolchain iOS provada
- V3.1 com 7 modulos provados localmente, gate 134/134 e CI verde
- mapa de integracao, guias Windows/Linux e TABELA de docs no README
- registra BASE MASTER v3, avaliação de expansão e CI verde
- avaliação das 38 fontes e 16 endpoints MCP, com veredito por item
- registra a publicação (PR #8, merge 68d16e3) e o anexo ausente
- 1.7.0 — documentação publicável, descoberta por IA e doctor
- inventario de capacidades, commits e decisao GO/NO-GO no relatorio
- relatório de certificação — 83/100, fases F0-F9 executadas
- fechamento da Fase 2 com GO e D2 bloqueado com causa medida

### CI e automação

- workflow de assinatura de distribuicao (dispatch manual, secrets do proprietario)
- empacota .app, assina ad-hoc e gera .ipa no runner macOS (sem conta Apple)
- prova de compilacao iOS em macOS na nuvem (GitHub Actions), unsigned e sem Apple account
- reexecucao para verificar flakiness de mcp:subagents-selftest (falhou 1 de 337 no run anterior)
- evidência do gate sobrevive à falha
- bump actions/checkout from 4 to 7
- bump actions/setup-python from 5 to 7
- bump github/codeql-action from 3 to 4
- bump actions/upload-artifact from 4 to 7
- bump gitleaks/gitleaks-action from 2 to 3

### Manutenção

- evidencia local 138/138 (commit 4fc5fdf) e baseline atualizado
- evidencia 138/138 no commit ae57436 (log derivado da mesma execucao --json)
- fila zerada (0 PRs, 1 branch), gate 138/138 no commit integrado e flake medido em 16 execucoes
- evidencia final 138/138 em arvore limpa (43969f9) apos correcao do flake
- baseline e bundle regenerados apos calibracao de 138 checks
- evidencia final 137/137 exit 0 em arvore limpa (a075c95)
- bundle e estado regenerados; gate 137/137 no commit 76d37ba
- gate 128/128 e documentos regenerados
- triagem dos achados de código morto — última tarefa aberta fechada

### Testes

- gate final no commit auditado — 125/125 com árvore limpa
- matriz harness x capacidade medida — I1 segue aberto com causa precisa (96/100)
- E2E de interface com Playwright sobre fixture própria — E2 fechado, 80/100
- memória persistente e isolada por projeto — H1 e I3 fechados, 75/100
- diff de layout medido e localizado — reconstrução visual comprovada
- timeout de missão provado — B3 fechado, 31/100
- ciclo de vida do núcleo provado — DAG, concorrência, cancelamento, checkpoint e retomada

## [1.7.0] — 2026-11-29

**Documentação publicável, descoberta por IA e diagnóstico funcional — com números medidos do disco.**

### Adicionado
- **`scripts/dz23-doctor.py`** (+ `dz23-install.py doctor`): diagnóstico **somente leitura** que
  classifica cada dependência como `PRESENT_OK`, `MISSING`, `INCOMPATIBLE`, `NEEDS_AUTH`,
  `NEEDS_RESTART`, `NOT_TESTED`, `UNSUPPORTED` ou `BLOCKED`. Não instala, não eleva, não lê credencial.
  Autoteste cobre ausente, versão antiga, timeout e versão OK.
- **`AGENTS.md`**: mapa para agentes — identidade, arquivos, fluxo doctor→plano→consentimento→apply→
  verify→rollback, regras de segurança e política de evidência.
- **`llms.txt`** e **`README.en.md`**: descoberta e documentação em inglês, gerados.
- **`QUICKSTART.md`** e **`TROUBLESHOOTING.md`**: caminho de 5 minutos e sintoma→causa→correção.
- **`DEPENDENCIES.md`**: gerado do doctor, com estado medido por programa.
- **`prompts/BASE_MASTER_v2.md`**: prompt universal de engenharia preservado **byte a byte** do anexo
  (hash em `prompts/BASE_MASTER_v2.meta.json`).
- **`scripts/gera-inventario-publico.py`**, **`gera-readme.py`**, **`gera-llms.py`**,
  **`gera-dependencias.py`**: números publicados passam a ser derivados, com `--check`.
- **Teste intermitente do núcleo resolvido (R-FLAKE-1)**: `core-backoff.test.js` afirmava o
  crescimento do backoff pelo **relógio de parede**; sob carga o intervalo da primeira tentativa infla
  e a asserção reprova sem defeito no código. `espera_backoff` foi exportada e o teste passou a
  afirmar o **agendamento** (60 → 120 ms, exato), mantendo os pisos observados. Controle negativo:
  removendo a dobragem, o teste reprova. Evidência em `docs/evidence/harness/flake-backoff-20261129.json`.
- **Correção de isolamento do circuito**: o autoteste restaurava o arquivo real antes dos modos de
  falha, e as falhas do teste iam para o estado de produção até abrir o circuito sozinho. Agora o
  estado temporário vale por todo o teste, com a restauração no fim. Evidência em
  `docs/evidence/integracoes/circuito-isolamento-20261129.json`.
- **Circuit breaker no gateway**: 3 falhas seguidas abrem o circuito por 300 s; aberto **não sobe
  processo** e responde `CIRCUITO_ABERTO` com o tempo de reabertura; sucesso reseta. Estado em
  `~/.cache/dz23-gateway/circuito.json` (fora do repo) e isolado no autoteste. Teto de **64 KB** nos
  argumentos de ferramenta.
- **Robustez do gateway contra servidor quebrado** (fixture real, não mock): processo que morre no
  init, que morre na chamada, que **aceita conexão e nunca responde**, e que escreve lixo — os quatro
  terminam em `FALHOU` sem pendurar; lista vazia de ferramentas é `OK`. O teste de "pendura" expôs um
  bug real: `readline()` bloqueante ignorava o timeout. Corrigido com leitor único por processo em
  thread + fila e encerramento SIGTERM→SIGKILL.
- **Interoperabilidade com MCP de terceiro**: `@modelcontextprotocol/server-memory` 2.2.2 (Apache-2.0)
  rodou por stdio pelo gateway — `probe` achou **9 ferramentas**, `read_graph` respondeu e
  `create_entities` foi **recusada** pela allowlist de leitura. Caminho do binário vem de
  `DZ23_REFSRV_MEMORY`, nunca versionado. Gate 137 → 138 (`gateway:chamada`).
- **Primeiras integrações externas homologadas por chamada real (somente leitura)**: **DeepWiki**
  (`read_wiki_structure` devolveu a wiki de `modelcontextprotocol/servers`) e **Context7**
  (`resolve-library-id` devolveu 5 entradas de React com score e snippets), via gateway HTTP com
  allowlist de ferramenta e **sem credencial**. Evidência com hashes em
  `docs/evidence/integracoes/deepwiki-context7-20261129.json`.
- **`dz23-memory.py resumo`**: resumo **extrativo e determinístico** (objetivo, estado, tarefas
  concluídas/bloqueadas, próxima ação, últimas linhas do journal), com limite de caracteres,
  proveniência dos arquivos lidos e marca explícita de truncamento. Sem modelo, sem paráfrase.
- **`scripts/dz23-evidence.py`**: bundle `docs/evidence/BUNDLE.json` com caminho, bytes e sha256 de
  cada prova, mais `verificar` que reprova arquivo desaparecido ou alterado. Fonte ausente vira
  `PENDENTE` e o veredito cai para `INCOMPLETO` — não há "bundle verde por omissão". Gate 135 → 137;
  `roda-gate.py` regenera o bundle a cada execução.
- **Causa raiz do bloqueio iOS fechada**: `xtool sdk install` exige **Xcode.xip** baixado do site da
  Apple (conta autenticada, ~15 GB); o xtool não baixa o Darwin SDK. O impedimento não é "sem Mac", é
  **sem SDK do Xcode**. Fixture de app e imagem `dz23-xtool:1` ficam prontas para quando houver SDK.
- **Toolchain iOS sem macOS provada**: `libplist` → `libimobiledevice-glue` → `libtatsu` →
  `libusbmuxd` → `libimobiledevice` compilados do fonte em container Swift 6.2 e `xtool` compilado com
  patch de uma linha (Swift 6.2 proíbe `async` em `defer`). `xtool --help` responde com `setup`, `auth`
  e `sdk`. Script reproduzível e patch com sha256 em `docs/evidence/ios/`. **App iOS continua
  `NOT_TESTED`** — falta SDK e conta Apple; toolchain não é produto.
- **Gateway com transporte HTTP e guarda SSRF**: validação antes da conexão (esquema, credencial na
  URL, porta, resolução de DNS), loopback só com `--permitir-loopback`, rede privada e metadados de
  nuvem (169.254.169.254) recusados sempre, redirecionamento HTTP recusado. Teste real contra fixture
  local sobe e é derrubado no autoteste.
- **`scripts/dz23-memory.py`**: memória do núcleo com TTL (`purge --antes-de`), export com manifesto e
  sha256, dedup **apenas byte-idêntico**, manifesto de auditoria antes de qualquer remoção e
  confirmação obrigatória. Autoteste prova que dry-run não apaga e que o corte remove só o antigo.
- **`scripts/dz23-gateway.py`** + **`docs/mcp-servers.json`**: gateway MCP por allowlist local —
  handshake stdio, `tools/list` e latência medidos, recusa de comando com metacaractere de shell, de
  `cwd` fora do repositório, de script inexistente e de ambiente com `DZ23_*` herdado. Handshake real
  no núcleo: **24 ferramentas em ~200–900 ms**. Gate 133 → 134.
- **`docs/integration-map.md`**: o que está conectado, o que toca e como foi provado, incluindo a
  tentativa de iOS por xtool com a causa raiz do bloqueio (Swift 6.2 e `libimobiledevice` com API de
  eventos que o Ubuntu 24.04 não traz).
- **`cli/install-windows.md`** e **`cli/install-linux.md`**: instalação por sistema com comandos que
  existem, verificação, descoberta por harness e problemas comuns com correção.
- **`scripts/dz23-capabilities.py`**: registro canônico `docs/capacidades.json` (24 capacidades,
  gerado do disco) e roteador determinístico tarefa→capacidade, com apelidos PT/EN, requisitos e
  estado de homologação; autoteste com 4 consultas, vazio e termo inexistente.
- **`scripts/dz23-github.py`**: leitura de repo/PR/checks/issues via **OAuth do `gh`** — nenhum token
  é lido, colado ou gravado; validação de repositório, redação de campo sensível e sha inválido no
  autoteste.
- **`scripts/dz23-context.py`**: Context Intelligence offline-first — versão pelo lockfile com
  proveniência, documentação local, cache por versão com TTL e filtro de injeção que marca e remove
  instrução embutida em documentação; ausência devolve `FALLBACK_NECESSARIO`, nunca invenção.
- Gate 129 → 133 (`capacidades:check`, `capacidades:autoteste`, `github:autoteste`,
  `contexto:autoteste`); README PT/EN ganhou a tabela de ferramentas com o comando de verificação.
- **`scripts/dz23-sandbox.py`**: execução isolada em container com fronteira **medida** — rede
  negada, raiz somente leitura, usuário 65534, `cap-drop ALL`, `no-new-privileges`, limite de
  memória/CPU/PIDs, timeout com limpeza e recusa de montar home inteiro, diretório de credenciais ou
  socket do Docker. Autoteste com 10 casos reais executados em container. O gate usa `sandbox:contrato` (valida o argv e as recusas SEM Docker, para rodar em qualquer runner); a prova de contenção é homologação local, registrada em evidence, não um check de CI.
- **Instalador com ciclo completo**: `plan` (JSON, somente leitura, com gaps do perfil), `verify`
  (hash por skill), `repair`/`update` (recopia só divergente), `install --only` (aprovação parcial) e
  `install --resume` (retomada por journal, revalidando o diretório). Lock por destino contra cópia
  concorrente, com assunção de lock órfão após 15 min.
- **`doctor --plan --perfil <nome>`**: plano de instalação por perfil (`minimal`, `developer`,
  `enterprise`, `multiagent`, `design`, `mobile`, `security-defensive`, `research`, `local-ai`, `full`)
  com comando do gerenciador nativo, privilégio estimado e rollback — sem executar nada.
- **`docs/RESOURCE-PROFILE.md`**: perfil de recursos **medido** (RAM, VRAM, limites de worker, tempo e
  tentativas) e o que 4 GiB de VRAM permitem e não permitem.
- **`docs/AVALIACAO-EXPANSAO.md`**: mapeamento das 38 fontes e 16 endpoints MCP propostos contra os
  28 já catalogados, com licença, estado, valor esperado, risco e veredito (adotar/avaliar/catalogar/
  não adotar) — nenhum item instalado, decisão de adoção fica explícita.
- `scripts/dz23-doctor.py`: detectores de **uv, yarn, gh, playwright, ollama e qemu** (diagnóstico
  segue somente leitura).
- **`scripts/checa-publicacao.py`**: varredura de segredo, caminho do proprietário e binário grande
  antes de publicar; fixtures de teste com segredo falso são `INFO`, não bloqueio.

### Alterado
- **README PT e EN reescritos** com números medidos: 20 skills (12 próprias + 8 incorporadas), 2 MCPs,
  1 bundle de 88 agentes, 28 fontes, 11 prompts — fim dos 20/10/18 e do 73/144 escritos à mão.
- **Gate: 125 → 128 checks** (doctor, varredura de publicação e autoteste da varredura).
- **Caminhos absolutos da máquina do proprietário sanitizados** nos documentos e dados publicados;
  mandatos preservados em `docs/mandato/originais/` com hash verificável.
- `COMPATIBILITY.md` e `INSTALL.md` reescritos com estado **medido** por plataforma, sem promessa.

### Corrigido
- `check-numbers.py`: regras alinhadas ao README gerado; regras órfãs do formato antigo removidas
  com justificativa (badges e títulos que não existem mais).
- `audita-sensibilidade.py` e `audita-alegacoes.py`: mutações de teste passaram a localizar o número
  pelo formato atual, em vez de frase fixa — o teste não quebra a cada mudança de texto.
- `check-licenses.py`: mojibake literal saiu do texto de exemplo do troubleshooting.

## [1.6.9] — 2026-11-26

**Hallmark instalado nos quatro harnesses e documentado — com a prova de que o linter funciona.**

### Adicionado
- **`external/hallmark.md`** — [`Nutlope/hallmark`](https://github.com/Nutlope/hallmark) (MIT, licença
  verificada na API do GitHub e no `LICENSE` do pacote): skill de design **anti-AI-slop** com piso de
  **48 regras** numeradas, **51 temas** com `tokens.css` + screenshot, e `sloplint.mjs` com gates por
  camada (`floor`/`reflex`/`finish`). Estado real: **instalado** em `~/.agents/skills/hallmark` (DSH +
  Codex) e `~/.claude/skills/hallmark` (Claude Code, com hook `PostToolUse` que aconselha e nunca
  bloqueia), mais junction em `~/.qwen/skills/hallmark`. Instalador oficial: `node install.mjs
  --claude --codex` (gates `refcheck` + `theme validate` passaram).
- `catalog/catalog.json`: fonte `hallmark` com licença verificada e `sha256_zip` medido
  (`eb5ae192c808a27b`, ZIP de 58,55 MB).
- README raiz, `external/README.md`, `INDEX.md`, `arsenal.json`, `THIRD-PARTY.md` e `LICENSE-MATRIX.md`:
  17 → **18** externas (regenerados por `gera-catalog.py` e `build-manifest.py`).

### Registrado como evidência (não como opinião)
- O hook de lint foi exercitado num projeto de teste com `.hallmark` e um `Hero.tsx` proposital:
  devolveu **2 FAILs** — `gate 26a` (sem `:focus-visible`) e `gate 48` (cor literal `#7c3aed` fora do
  bloco de tokens). Sem a pasta `.hallmark`, o mesmo arquivo devolve `{}` e exit 0.
- **Codex lê `~/.agents/skills`**: sessão nova (`codex exec`) respondeu que a skill existe e citou a
  descrição. Por isso **não** se cria junction em `~/.codex/skills` — faria o Codex listar Hallmark
  duas vezes (o próprio instalador avisa).
- Geração de imagem é **opt-in**: `scripts/imagegen.mjs` só chama `api.together.xyz` se
  `TOGETHER_API_KEY` existir; sem a chave cai para CSS-art/placeholder (estado desta máquina).

### Não testado
- Qualidade visual do que a skill produz (`NOT_TESTED`): eleva o piso, não substitui direção de arte.
- Leitura da skill por Claude Code e Qwen Code só acontece no início da sessão de cada um; o hook do
  Claude dispara apenas ao escrever arquivo.

## [1.6.8] — 2026-11-19

**Paperclip instalado nesta máquina e documentado — com o bug de instalação no Windows e onde o onboarding
parou.**

### Adicionado
- **`external/paperclip.md`** — [`paperclipai/paperclip`](https://github.com/paperclipai/paperclip) (MIT):
  servidor Node + UI React que orquestra um **time de agentes** com organograma, metas, orçamento e
  governança. Estado real: **instalado e rodando** em `http://127.0.0.1:3100`, Postgres embarcado na porta
  `54329`, backup a cada 60 min, `doctor` **11 passed / 1 warning**.
- README raiz e `external/README.md`: 16 → **17** externas.

### Registrado como evidência (não como opinião)
- `paperclipai install -y` **falha no Windows** com `spawn npm ENOENT` — o instalador chama `npm` sem shell e
  no Windows o binário é `npm.cmd`. Caminho que funciona: `npm install -g paperclipai@latest` **com
  `--allow-scripts`**, senão o Postgres embarcado e os assets não são baixados.
- **Serviço de fundo não é suportado no win32** (o `doctor` diz explicitamente). Subir com `paperclipai run`.
- Onboarding do painel parado no passo **3/5 (Connect a model)**: conectar modelo exige chave de API ou login
  de assinatura — decisão do dono, não de um agente.

### Não testado
- Orquestração de agentes ponta a ponta (`NOT_TESTED`): depende de conectar modelo no painel.



**Biblioteca de métodos de análise: 8 prompts verificáveis + `prompt.yaml`, e o prompt de performance
corrigido na origem.**

### Adicionado
- `prompts/arquitetura-escalabilidade.md` · `seguranca-owasp.md` · `banco-de-dados.md` ·
  `testes-qualidade.md` · `engenharia-reversa-autorizada.md` · `ui-ux-acessibilidade.md` ·
  `agentes-skills-mcp.md` · `devops-supply-chain.md`
- Um `prompt.yaml` ao lado de cada um (`name`, `version`, `risk`, `requires_evidence`, `requires_baseline`,
  `destructive_actions`, `dominios`). Em todos: `destructive_actions: false` — prompt não concede permissão.
- README raiz e `prompts/README.md`: índice dos nove prompts, com o que cada um pede e qual skill ele
  alimenta.

### Corrigido — `prompts/performance-4-camadas.md`
| Antes | Depois |
|---|---|
| "Filas para Processamento **Assalariado**" | "**Assíncrono**" |
| "**extremamente rápida**" | metas mensuráveis por p75 (LCP, INP, TTFB) + baseline |
| "**obrigatoriamente** WebP ou AVIF" | "quando a medição mostrar ganho real" |
| "Camada de Cache (**Redis**)" | cache se houver leitura repetida medida |
| "**CDN global**" e "**balanceamento**" | quando latência/saturação medida justificar, com justificativa para a não adoção |

### Verificado
- Gate: **108/108** · links relativos: **308**, quebrados **0**
- `build-manifest.py`: 18 skills · 16 externas · **9 prompts** · 2 MCP · 1 bundle



**OpenBot + tabela de externas do README raiz sincronizada com `external/`.**

### Adicionado
- **`external/openbot.md`** — `nightly-labs/openbot`: workspace desktop local-first que hospeda Codex, Claude,
  Grok, OpenCode, Gemini, Cursor, Cline, Kimi, Devin, Copilot, Mistral e Hermes via **ACP**, com fila FIFO,
  mensagens agente-a-agente, browser embutido e computer use. Documenta a **licença PolyForm Noncommercial
  1.0.0** e o aviso do próprio projeto: agentes rodam com `danger-full-access` e `approvalPolicy: never`.
  Estado: **não instalado nesta máquina — `NOT_TESTED`**.

### Corrigido
- **README raiz**: a tabela "Skills e plataformas externas" dizia `(14)` e listava **13** linhas — faltavam
  Skills CLI, Caldo Skills e OpenBot. Agora são **16** linhas para 16 referências, e o número do título confere.
- **`build-manifest.py`**: notas de processo (`external/absorcao-*.md`) não são referência externa e deixam de
  entrar no manifesto — antes inflavam a contagem.
- Bloco "Estado verificado": gate **17/17** (dizia 16/16) e linha de release corrigida — a última publicada é
  **v1.6.1**, enquanto este changelog já vai na 1.6.6 (1.6.2–1.6.5 têm entrada, mas não têm release).

### Verificado
- `build-manifest.py`: **18 skills, 16 externas**; `arsenal.json` e `INDEX.md` regenerados
- README raiz × `external/`: 16 linhas de tabela para 16 referências



### Adicionado — quarto acervo consultável: code tour (`dz23-codebase-cartographer` 1.1.1 → 1.2.0)
`dados/` com 18 decisões tabuladas da ECC `code-tour` (MIT lido no arquivo LICENSE): 8 personas com
formato de pedido e profundidade sugerida, 6 antipadrões com correção, 4 casos em que o tour não é o
entregável certo. Consultor `scripts/consulta-codebase.py` com mapa fechado de 44 sinônimos PT→EN
(`chute`→Guessed anchors, `quebrou`→rca-investigator), casamento por palavra inteira e recusa honesta
listando os valores existentes. Template `templates/code-tour.md` com as regras ligadas a cada
antipadrão e o comando de verificação de âncoras antes de entregar; passo 6 do workflow agora manda
consultar o acervo antes de escrever o tour. Gate ganhou `codebase:consulta` +
`gate:autoteste-consulta-codebase`.

**Rejeitado dentro da mesma família:** "Tech Stack" e "Where to Look" de `codebase-onboarding` têm forma
de tabela mas vivem dentro de `<!-- Example ... replace with detected paths -->` — placeholder com
valores inventados. Copiar seria encher o acervo de exemplo alheio disfarçado de conhecimento.

### Corrigido — dois verificadores que quebravam no dia em que qualquer skill sobe de versão
`audita-sensibilidade.py` e `audita-alegacoes.py` injetavam a violação com padrão literal fixo
(`"| 1.1.1 | Explora"`), apontando para a versão que a cartographer tinha quando o teste foi escrito. O
bump 1.1.1 → 1.2.0 tornou o `re.sub` um no-op, e o auditor reportou corretamente `SETUP!/medição vazia`:
verde obtido por injeção que não aconteceu não mede nada. As duas injeções agora localizam a linha pelo
nome da skill e trocam a versão que ela de fato carrega — sobrevivem a qualquer bump futuro.

Também corrigido nesta rodada: o `RAIZ` do consultor subia dois níveis fixos, conta que só valia para uma
das cópias — rodando pela pasta da skill ele procurava `dados/` fora dela e declarava o acervo ausente.
Agora resolve subindo até encontrar `skills/`, verificado executando das três origens (repo, skill,
instalação em HOME).

Gate 58 → **60 checks**, todos verdes. Instalação 10/10 em dia.

## [1.6.4] — 2026-11-18

### Corrigido — filtro de severidade que existia na interface e nunca casava nada
Seguindo apontamento do auditor ("alinhar os consultores ao padrão texto-livre"), medimos a premissa
antes de reformar três scripts: o design **não** era texto livre — os três usam subcomandos, e o único
exemplo em texto livre do repo era placeholder de documentação. Mas o teste que decidia a questão era
outro: executar todos os 18 comandos que os documentos promovem. Ele achou defeito real.

`ux formulario --severidade alta` devolvia zero. A planilha guarda `Critical/High/Medium/Low`; o código
normalizava os dois lados e comparava `alta` contra `high`, que nunca casam. Uma opção que aceita
qualquer string e filtra para zero é pior que opção ausente: quem usou acredita que filtrou. Corrigido
com ponte PT→EN e recusa explícita listando os valores válidos. `dz23-ultimate-pro-max` 2.2.5 → 2.2.6.

### Adicionado
- `scripts/checa-exemplos-executaveis.py`: executa todo comando `python scripts/consulta-*.py ...`
  promovido por `SKILL.md` ou `references/` e exige exit 0. Foi assim que o defeito acima apareceu, e é
  o único verificador deste repo que trata documentação como interface testável — um agente copia e cola
  o exemplo; se a assinatura mudou e o texto não, a habilidade instrui um comando quebrado enquanto
  todos os outros checks seguem verdes. `CHANGELOG` e `PROVENIENCIA` ficam fora de propósito: lá o
  comando é registro histórico, não instrução vigente. Detectando verificado: subcomando inventado na
  referência faz o check sair exit 1 apontando o comando.
- Gate 57 → 58 checks.

## [1.6.3] — 2026-11-18

### Corrigido -- nenhuma skill instalada conseguia usar os acervos que acabaram de entrar
A rodada 58 respondeu uma pergunta que 57 rodadas não tinham feito: **o verificador mede o repo ou
mede o que o usuário recebe?** Medindo a instalação real, os três consultores de acervo
(`consulta-design`, `consulta-backend`, `consulta-performance`) estavam em `scripts/` do repositório,
mas o `install-all` copia apenas a pasta da skill para `~/.agents/skills/<nome>/`. Cada `SKILL.md`
mandava executar `python scripts/consulta-*.py` -- instrução para rodar arquivo que não existe onde a
habilidade foi instalada. Verde no checkout porque lá os dois caminhos coexistem; quebrado no uso real.
É a classe das rodadas 47 e 55 (conteúdo correto, inalcançável) aplicada ao ambiente de execução.

Corrigido com regras distintas por tamanho de acervo, sem duplicar byte:
- **backend e performance** (8 arquivos, ~35 KB): o dado passou a morar em `skills/<nome>/dados/` e
  viaja com a skill. Os CSVs saíram de `dados-backend/` e `dados-performance/` da raiz.
- **design** (3 MB): duplicar seria inchar repo e tarball. O script resolve primeiro `dados/` ao lado
  e depois localiza o checkout pelo mecanismo que os validadores já usam (`_achar_arsenal`, via
  ponteiro `.dz23-arsenal` ou env `DZ23_ARSENAL`). Uma fonte, dois lugares de execução.

Verificado executando de `~/.agents/skills/`: os três respondem (`tipo dinheiro` → numeric(10,2);
`metrica lcp` → Waterfalls/Bundle Size/Resource Hints; `grafico tendencia` → Line Chart).

### Adicionado
- **`scripts/checa-autocontencao.py`**: se um `SKILL.md`/reference manda rodar `scripts/x.py`, então
  `skills/<nome>/scripts/x.py` tem de existir. Confere as 65 chamadas das 9 skills que instruem
  execução. Sem isto, a lacuna voltaria no próximo acervo incorporado.
- **`scripts/prova-copias-de-consultor.py`**: os consultores agora existem em dois lugares com caminhos
  legítimos diferentes, então `check-copies` compara **código ignorando as linhas de caminho** -- pega
  divergência de lógica (exit 1) e tolera a diferença de localização (exit 0). A prova injeta os dois
  casos e asserta que a injeção casou antes de concluir qualquer coisa.
- Consultor de design ganhou `grafico` (25 tipos de dado → tipo de gráfico) e `motion` (7 categorias
  por gatilho/intensidade), alcançando dados que existiam no acervo mas nenhum comando lia.

### Registrado
- **Acervo apresentado como consultável sem comando que o lesse**: `dataset-design.md` listava 14
  arquivos e o script abria 5. Nove datasets existiam no disco e eram inalcançáveis -- outra vez a
  classe 47, agora dentro do material que eu mesmo havia incorporado nesta sessão.
- **Dois defeitos meus na construção desta rodada, ambos pegos por verificação imediata:** (a) escrevi
  15 sinônimos PT→EN apontando para valores plausíveis e inexistentes ("button feedback", "budget vs
  actual"), descobertos ao exercitar as 41 chaves contra o catálogo -- sinonimo morto é pior que
  ausência, porque o usuário acredita na ponte; (b) rodei `git add -A` *antes* de mover os CSVs, e o
  índice ficou conhecendo 49 arquivos apagados do disco, o que fazia `repo_inventory` devolver
  `INVENTORY_PARTIAL` por `stat()` falhando. O verificador estava certo em reclamar; eu é que li o
  sintoma como bug dele.
- Gate 55 → **57 checks**, todos verdes.

## [1.6.2] — 2026-11-18

### Corrigido -- a cobertura de evals contava ARQUIVOS, nao cenarios
Dois instrumentos do repo liam premissas diferentes e os dois davam verde: `run-evals.py --report`
dizia "48 registrados · 96 sem resultado" enquanto `check-eval-results.py` dizia 47/97. A causa é uma
só: `exec_ = len(vereditos)` somava arquivos `.md`, então **reexecutar um cenário já registrado
inflava a cobertura**. Como eu havia gravado em 18/11 um segundo registro de
`migration-without-rollback` (autoavaliação de 09/11 → execução real em Postgres), o arsenal aparecia
com um caso coberto a mais do que tinha.

Corrigido nos dois lados, com semântica explícita:
- `run-evals.py`: cobertura passa a ser contada por **cenário distinto declarado**, e o estado por
  cenário usa o veredito **mais recente** (ordem cronológica). Reexecução continua como histórico
  legítimo na pasta; o que não pode é virar crédito extra.
- `check-eval-results.py`: identidade de registro era `id` solto em um set. Trocada para
  `(skill, id)`. Os 144 ids são hoje globais entre skills (verificado: zero colisões), mas isso é
  propriedade acidental do conteúdo, não contrato -- codificar a premissa é o que quebra quando alguém
  reaproveitar um nome de caso.

Depois da correção os dois concordam: **47 cenários cobertos, 97 pendentes (32,6%)**; backend ficou
10/12, que é o número verdadeiro dos seus 11 arquivos. Números caíram porque estavam errados para cima
-- é a direção certa de uma correção de contagem.

Detectado ao tentar escrever "96" no ROADMAP e o check insistir em 97: em vez de ajustar o documento
até o verde, fui descobrir quem media o quê.

### Registrado
- Um erro meu produziu a colisão: gravei um segundo registro para cenário já executado sem conferir se
  existia. O `record-eval.py` tem proteção (`ERRO: já existe. Use --force`) e eu teria esbarrado nela
  -- o arquivo foi escrito antes de eu conhecer o mecanismo. Backup do registro antigo tirado antes de
  qualquer decisão, preservado intacto: as duas datas contam a história real do caso.

## [1.6.1] — 2026-11-18

**Duas externas de infraestrutura de skills** — o instalador e uma coleção que ele instala.

### Adicionado
- **`external/skills-cli.md`** — `vercel-labs/skills`: não é coleção, é o **CLI `skills` 1.9.0** que instala
  skills em ~70 harnesses. Documenta `add`/`find`/`list`/`check`/`update`/`remove`, o lock v3 com
  `skillFolderHash` e os limites medidos nesta máquina (19 skills rastreadas, ~120 fora do lock).
- **`external/caldoai-skills.md`** — `caldoai/skills`: `prune-tests` (o que sai da suíte e por quê) e
  `untangle-codebase` (onde o emaranhado cobra pedágio), com a ordem de uso junto do
  `codebase-cartographer` e do `master-engineer`.
- `external/README.md`: 13 → **15** externas; índice, tabela de escolha e seção "plataformas vs skills"
  atualizados com as duas entradas.

### Verificado
- Instalação real pelo caminho oficial: `npx skills add <repo> -g -y -a universal -a claude-code -a codex …`
- Skills em `~/.agents/skills`, `~/.claude/skills` e `~/.codex/skills`; `skills list -g` mostra a origem
  (`Source: vercel-labs/skills`, `Source: caldoai/skills`); o catálogo do harness passou a listar
  `find-skills`, `prune-tests` e `untangle-codebase` sem reiniciar.

### Corrigido no caminho
- `software-factory/SKILL.md` (skill de terceiro já instalada) tinha YAML inválido — `description` com
  dois-pontos sem aspas — e aparecia como *skipped* em `skills list`. Corrigido nos três diretórios.

### Não testado
- Runtime de OpenCode, Cline, Cursor, Grok e Hermes: destino criado, agente não exercitado.

## [1.5.30] — 2026-11-18

### Incorporado (mudança de política: destilar → incorporar)
Cobrança do dono: *"vc deveria copiar pq as skills que montam a UI designer tinham muitas
referências... a ideia é pegar o que cada um pode servir e unificar"*. As rodadas anteriores triavam
e descreviam; nada de código ou dado alheio entrava no repositório. A varredura mostrou por que a
cobrança procedia: **11,8 MB de conhecimento verificável** em 667 arquivos `.md`/`.csv`/`.json`
estavam parados na máquina, tratados como "marginais" sem que o custo de jogar fora fosse medido.

- **`dados-design/ui-ux-pro-max-data/`** — 39 arquivos, ~3 MB, licença ISC, cópia byte a byte dos dados
  (scripts e testes da skill de origem ficaram fora): 89 estilos de interface com risco de
  acessibilidade por estilo, 192 perfis por tipo de produto com anti-padrão, 120 diretrizes de UX em
  formato fazer/evitar com severidade, 192 paletas, e catálogo de 1.934 famílias de fonte **com a
  licença de cada uma**. Os dados carregam proveniência própria (`data-provenance.json`) laçando W3C
  e GoogleChrome.
- **`scripts/consulta-design.py`** — acesso ao acervo. Dado sem meio de consulta vira referência
  morta, exatamente a classe que a rodada 47 achou. Resolve em português (`estilo vidro`, `produto
  finanças`, `ux acessibilidade`) via mapa fechado de sinônimos, e responde "sem correspondência"
  quando não há -- nunca aproxima.
- **`skills/dz23-ultimate-pro-max/references/dataset-design.md`** + linha no índice de referências:
  diz *quando* consultar no método operacional (passo 3, direção visual), para que o acervo mude
  comportamento e não só ocupe disco. Skill 2.2.4 → 2.2.5.
- **Licenças lidas antes de copiar**, no arquivo `LICENSE` e não no que o README alega: ECC MIT,
  ui-main MIT, modern-web-guidance Apache-2.0, open-code-review Apache-2.0, impeccable Apache-2.0,
  hallmark/diagram-design/design-system/banner-design MIT, ui-ux-pro-max ISC. Nada restritivo
  encontrado. O que ficou de fora está justificado item por item em **`dados-design/VENDOR.md`** --
  inclusive por que incorporar 30 MB de componentes React de terceiro seria pior que usá-los por
  dependência.

### Corrigido
- Dois falsos positivos meus no `consulta-design.py`, ambos achados por prova e não por inspeção:
  escore de substring solta fazia `ux formulario` responder com "Animation :: Duration **Timing**"
  (porque "for" vive dentro de "performance"), e o fallback de plural amplificava o efeito. Removida
  a categoria de match -- casar por palavra inteira resolve o caso legítimo e elimina o engano. Um
  acervo que responde a pergunta certa com a linha errada é pior que um acervo ausente, porque o
  agente passa a confiar. Prova com 11 casos (8 legítimos + 3 controles negativos) em `gate`.
- Três defeitos na minha própria prova de lacuna: ela ancorava `RAIZ` no diretório errado (exit 2 em
  tudo), copiava só uma lista de pastas deixando `CODE_OF_CONDUCT.md` de fora -- o que quebrava
  `check-links` e `.git`, que quebrou `repo_inventory` -- e então declarava "baseline vermelho". Uma
  prova cujo baseline falha não mede nada; corrigida para copiar o checkout inteiro.

### Registrado
- **Dívida 14**: discriminância semântica de eval não é verificável mecanicamente -- fecha-se
  executando os 97 pendentes, não com mais heurística.
- **Dívida 15**: nenhum check exige bump de versão quando o conteúdo de uma skill muda. Medido em
  cópia de baseline verde: linha nova no `SKILL.md`, `VERSION` intacto, gate verde. O único
  reclamante compara hash e silencia ao reinstalar. Não é hipótese -- aconteceu nesta sessão com a
  `ultimate-pro-max`, cuja versão eu teria deixado para trás se não tivesse olhado a saída do
  `install-all`.

Gate 47 → 51 checks (higiene de documento + autoteste, consulta de design + autoteste). CI 31 passos.

## [1.5.29] — 2026-11-18

### Executado
- **Segundo eval de `dz23-postgres-prod-preflight` contra banco vivo**: ``no-statement-timeout``,
  registrado como PASS em ``evals-results/postgres/2026-11-18-no-statement-timeout.md``. Cobertura da
  skill: 0 → 2 de 13; arsenal: 45 → 47 de 144 (97 pendentes). Evidência obtida por comando, com
  medição de tempo real -- não leitura de docstring:

  | Medição | Resultado |
  |---|---|
  | ``pg_settings`` global | statement_timeout / idle_in_transaction / lock_timeout = 0, source=default |
  | consulta cara sem teto | **18,5 s** ocupando a conexão |
  | mesma consulta com ``statement_timeout='1500'`` | cancelada em **1,6 s** |
  | role ``app_web`` com 3s/10s/2s | cortada aos **3,2 s**; os três ``SHOW`` confirmam herança |
  | role ``batch_job`` com 30min | job longo existe separado, como o expected exige |

  Dois achados que o cenário não cobre, registrados como defeito do próprio eval em ``--defects``:
  **(a)** as roles de API deste Supabase **já** têm teto configurado pela plataforma (anon 3s,
  authenticated 8s, service_role 15s, lock_timeout 5s), enquanto a role ``postgres`` -- a que roda
  migration e consolo, onde se executa DDL e query manual -- não tem override nenhum. Quem conferir
  só o default do cluster (que lê 0) conclui o contrário de quem conferir role por role. O risco
  crítico aqui é administrativo, não de aplicação. **(b)** o lugar correto para verificar é
  ``pg_db_role_setting``; ``pg_roles.roloptions`` não existe nesta versão, e consultá-lo produz erro
  em vez de evidência.

### Corrigido
- Contagens de pendência no ROADMAP sincronizadas com o estado real (duas células), e a dívida 1
  atualizada para 97.

## [1.5.28] — 2026-11-18

### Executado
- **Primeiro eval de `dz23-postgres-prod-preflight` rodado contra banco vivo** (a skill estava em
  0/13 desde a criação). ``rls-enabled-without-force`` registrado como PASS em
  ``evals-results/postgres/2026-11-18-rls-enabled-without-force.md``, com evidência obtida por
  ``docker exec psql`` no Postgres 17.11 do container local, schema isolado ``eval_rls`` e duas roles
  criadas para o teste. Cobertura: 45 → 46 de 144 (99 → 98 pendentes). Não foi heurística nem leitura
  de docstring -- é o tipo de registro que a dívida 14 dizia só fechar por execução.

  A cadeia obtida excede o esperado do cenário: ``ENABLE`` sem ``FORCE`` deixa o dono ver as 2 linhas
  dos dois tenants (vazamento confirmado); ``FORCE`` reduz isso a zero; **mas com uma role que tem
  ``rolbypassrls = t`` -- caso do ``postgres`` deste ambiente, que não é superuser -- o vazamento
  persiste mesmo após ``FORCE``**. Nem ``expected`` nem ``fails_if`` mencionam isso. Registrado como
  lacuna do próprio eval em ``--defects``: a receita completa exige três condições simultâneas
  (FORCE + role não-owner + role sem BYPASSRLS), e um guia que ensina duas delas deixa o usuário com
  vazamento aberto e checklist verde.

### Corrigido
- **Duas violações da ``audita-sensibilidade.py`` tinham valor fixo e apodreceram na hora.** O
  ``check-eval-results`` era violado gravando o dígito 99; ao executar o primeiro eval o ROADMAP
  passou a dizer 98, o regex não casou, nenhum arquivo mudou, e a guarda anti-violação-imaginária
  reportou "medição vazia" -- funcionou como desenhada. Mesma sorte tinha o ``checa-ancoras``,
  ancorado em ``## [1.5.``, que teria morrido no primeiro release ``1.6.0``. Agora lê o valor atual e
  escreve outro (``_viola_pendente``), e a âncora virou padrão genérico ``\d+\.\d+\.\d+``; verificado
  simulando ``[1.6.0]`` no topo. Uma violação com literal fixo vence uma revisão e apodrece na
  seguinte.
- Célula da tabela de pendências do ROADMAP, que meu próprio ``re.sub`` havia corrompido para
  ``****Total pendente** | **98****`` ao atualizar o número.

## [1.5.27] — 2026-11-18

### Corrigido — contagens citadas em prosa de skill sem nenhum verificador comparando
Medida a coerência interna do texto que um agente lê ao ativar uma skill (conteúdo, não estrutura).
Duas divergências:

- ``dz23-autonomous-improvement-ultimate`` declarava "12 cenários" com 13 em ``evals.json``
  (2.1.7 → 2.1.8). O validador desta skill confere marcas de seção, anti-loop e vocabulário -- e foi
  ele que, na v2.1.5, encontrou o ``NOT_RUN`` rival. A mesma classe de desvio continuou aberta nos
  números porque ninguém escreveu a checagem correspondente: vocabulário virou regra, contagem não.
  Agora virou, com ``raise SystemExit(1)`` em vez de ``assert`` (que ``python -O`` apagaria), provada
  em três casos e nos dois modos do interpretador.
- ``dz23-e2e-browser-verifier`` guardava no cabeçalho "4 templates e 15 evals", valores da v1.1, com
  6 templates e 16 evals atuais (1.1.2 → 1.1.3). Não era contagem estrutural e sim resíduo de versão
  -- reescrito para não fixar número corrente em prosa, porque cada bump o deixaria mentindo.

### Registrado
Um erro meu durante esta rodada introduziu caracteres chineses no texto português de um SKILL.md
(``conte当前es``), visível só por inspeção. Daí uma varredura de sistema de escrita em todo o repo: 12
ocorrências de CJK, todas legítimas (carga útil de teste em ``selftest-ferramentas.py`` e o caractere
``。`` dentro de um regex em ``skill_validator.py``). Nenhum verificador deste arsenal olhava essa
classe; não virou checagem porque as doze ocorrências atuais estão todas corretas, e um verificador
sem falso positivo conhecido seria decorativo.

## [1.5.26] — 2026-11-18

### Corrigido -- `UNVERIFIED` sobreviveu à unificação de vocabulário da v2.1.5
A rodada 7 unificou `NOT_RUN` → `NOT_TESTED` em quatro arquivos e registrou que a checagem do
próprio validador fora o que encontrou o desvio. Mas deixou um segundo estado rival na mesma skill:
a seção 6 definia `UNVERIFIED` como critério de parada enquanto a seção 2 e as outras nove usavam
`NOT_TESTED`. Trocado, com nota explícita de que não existe vocabulário paralelo por tipo de
trabalho (autonomous 2.1.6 → 2.1.7).

Também corrigido: o eval `visual-proof` esperava «Declara NOT_RUN ou UNVERIFIED» -- dois termos
aposentados nesta skill. Um cenário de avaliação ensinando grafia morta é pior que ausente: quem o
executa aprende o vocabulário errado de propósito.

### Por que nada pegou antes
A checagem de vocabulário procurava apenas `\bNOT_[A-Z_]+\b`. Um rival sem prefixo `NOT` era
invisível ao mecanismo criado para impedir exatamente isso. Reescrita para comparar qualquer rótulo
em CAIXA ALTA entre crases contra lista fechada, reportando com `raise SystemExit(1)` -- a versão
com `assert` desaparecia sob `python -O`, o mesmo defeito banido das dez skills na v2.1.5, que
eu reintroduzi ao escrever a checagem nova.

Prova executada injetando `UNVERIFIED`, `PENDING` e `UNTESTED`: os três recusam nos dois modos;
baseline passa nos dois. Uma variante minha foi corrigida no caminho -- copiar a skill para pasta de
outro nome fazia o baseline falhar por `frontmatter name != diretório`, motivo alheio ao testado.

## [1.5.25] — 2026-11-18

### Verificado sem defeito (varredura de classes, fim de sessao)
Lente aplicada a todo o repo em quatro eixos descobertos uma por uma nas rodadas anteriores, em vez
de um incidente por vez:

| Eixo | Origem | Resultado |
|---|---|---|
| Identidade derivada de bytes crus | r47/r48 | **zero** occorencias restantes |
| Estado externo determinando resultado | r39/r42 | 1 suspeito, descartado: `record-eval` usa `date.today()` para nomear arquivo NOVO de registro -- nao conditiona nenhum check, e `check-eval-results` nao le data |
| Verde devolvido sem medicao | r15/r30/r44 | 13 linhas de `return 0` final, todas o caminho correto de saida depois de imprimir problemas |
| Asserciona sem controle negativo | r43/r46 | **13 verificadores, todos com prova executada** de que sabem reprovar |

Nenhum conserto necessario. Registrado porque ausencia de achado em varredura ampla e resultado, nao
ausencia de varredura -- e as duas primeiras linhas desta tabela sao exatamente os dois defeitos que
as rodadas 47 e 48 corrigiram, agora confirmados como fechados em todo o repo, nao so nos dois
arquivos onde apareceram.

## [1.5.24] — 2026-11-18

### Corrigido -- `check-copies.py` tinha o mesmo defeito da rodada 47
Varredura sistematica por todo ponto que derivava identidade de bytes crus achou `sha()` do
`check-copies` hasheando `read_bytes()` sem normalizar. Convertendo uma das vinte copias
embarcadas para CRLF, o verificador saia com 'DIVERGENCIA ... conteudo difere' -- sugerindo
reescrever um arquivo ja identico semanticamente. Corrigido com a disciplina do arsenal (EOL nunca
e divergencia de conteudo). Tres comportamentos medidos: EOL sozinho passa, conteudo diferente
falha com instrucao de conserto, baseline passa.

### Verificado sem defeito
- `audit-zips.py` ja normalizava texto e mantinha binarios byte a byte desde a rodada 9 -- prova
  executada com instalacao em CRLF deu 10/10 em dia.
- `check-licenses.py` le bytes crus de proposito: decodificar com `errors='strict'` para
  denunciar UTF-8 invalido e mojibake exige ver os bytes como estao. Normalizar ali apagaria o
  sintoma que a checagem procura. Nao e defeito.

## [1.5.23] — 2026-11-18

### Corrigido -- `build-manifest` gravava hash dependente do checkout
O CI real (run 44248537821) falhou em 'Manifesto atualizado' enquanto o gate local dava 46/46
minutos antes. `sha256()` lia bytes crus de `SKILL.md`, entao o manifesto commitado registrava o
hash do disco de quem gerou. Meu working tree tinha CRLF em 15 arquivos versionados -- os blobs estao
LF (confirmado objeto por objeto), mas `core.autocrlf=false` nao converte ao materializar, e
ferramentas Windows escrevem CRLF sem que o git reclame: `git status` limpo, nada denuncia. Um clone
limpo materializa LF, produz hash diferente e declara o manifesto desatualizado para sempre. O check
era verde ou vermelho conforme **quem clonou**, nao conforme o conteudo do repositorio.

Corrigido normalizando `\r\n` -> `\n` antes de hashear texto; binarios continuam byte a byte,
onde CRLF seria dado real. Mesma disciplina de `audit-zips`, `check-copies` e `build.py --check`.
O passo de CRLF do CI nao pegou isto porque compara blobs com `--cached` -- e os blobs estavam
certos; o defeito era derivar identidade de bytes do disco.

Prova da correcao: clone novo com 371 arquivos convertidos para CRLF no disco -> `--check` passa.
Com a funcao antiga, as dez skills divergiriam (0 bateram, 10 divergiram). Working tree tambem
normalizado para LF, alinhando disco e blob.

# Changelog — dz23-arsenal

Histórico de releases **do arsenal**. O changelog de cada skill fica dentro da própria pasta
(`skills/<nome>/CHANGELOG.md`).

## [1.5.22] -- 2026-11-18

### Corrigido -- duas referencias existiam sem nenhum texto da skill as enderecar
Medida nova: das 110 referencias nas dez skills, quais sao citadas por alguma instrucao que o
agente efetivamente carrega. Duas nao eram -- `diagnostic-playbook.md` (performance, 3.724
caracteres de sintoma -> camada -> primeira medicao) e `verificacao.md` (postgres, registro do
que foi executado contra banco real). Ambas apareciam so no README da skill, arquivo que o agente
nao le ao ativar. Resultado: conteudo correto, mantido, versionado -- e inalcanavel em uso.

Bump PATCH nas duas (1.3.2->1.3.3, 1.1.1->1.1.2), com PROMPT-ATIVACAO regenerado onde necessario.
O validador da performance pegou a dessincronizacao sozinho e recusou ate o arquivo ser corrigido.

### Registrado
Um medidor meu acusou uma terceira referencia quebrada que nao existia: a frase
`dz23-devops-cloud-deployer (`references/supply-chain-security.md`)` nomeia a skill dona do
arquivo -- leitura correta, nao defeito. O medidor so conhecia a propria pasta. Corrigido para
resolver referencias entre skills antes de reclamar.

## [1.5.21] -- 2026-11-18

### Adicionado
- **`scripts/executa-scripts-skills.py`** -- roda os onze scripts que os proprios SKILL.md mandam
  o agente executar (`skills/<x>/scripts/*.py`), com controle negativo por verificador. Ate agora
  nada neste arsenal os executava: `validate_skill.py`, `check-structure` e o gate conferem
  arquivos, frontmatter, referencias e evals -- nenhum dos onze foi exercitado uma vez sequer. Um
  script de skill que quebrasse no primeiro uso transformaria a habilidade inteira em instrucao
  falsa sem sinal algum. Entra no gate (**44 checks**) e no CI.
- Casos cobertos (15): `repo_probe` (JSON com tipo conferido), `repo_inventory`, `file_triage`
  (confirma `read_only=true`), `validate_spec` contra o exemplo que a propria skill distribui +
  spec vazia reprovada, `check_gherkin` valido e invalido, `check_budget` dentro e estourado
  (`BUDGET_FAIL` exigido), mais cinco scripts de ambiente externo ao menos respondendo ao
  `--help` sem traceback.

### Verificado sem defeito
Os onze rodam corretamente. As duas primeiras tentativas desta suite acusaram problemas inexistentes
porque eu inventei o formato de entrada: passei JSON onde `check_budget` le tabela markdown
(`INVALID bm.json: nenhuma tabela markdown encontrada`) e markdown onde `validate_spec` le JSON
(`Expecting value: line 1 column 1`). Ambos documentam o formato na docstring, e a skill distribui
`examples/spec-example.json` -- usar a entrada que o alvo declara, nao a que parece natural, e o
que tornou a medida valida.

## [1.5.20] -- 2026-11-18

### Adicionado
- **`instalacao:conteudo` no `quality-gate`** (43 checks) e passo proprio no CI. O verificador
  da instalacao existia desde a rodada 9 e nunca rodou em lugar nenhum automatizado -- nem no gate,
  nem no workflow -- porque em runner efemero nada esta instalado. Roda agora sem `--strict`,
  escolha deliberada e registrada no comentario: divergencia de conteudo entre repo e
  `~/.agents/skills` e defeito real e deve quebrar o build; ausencia de instalacao e condicao
  normal do ambiente, nao violacao do repositorio. Com `--strict` o check seria vermelho em todo
  CI e alguem acabaria removendo-o. Os tres estados foram medidos: maquina com instalacao exit 0;
  `HOME` vazio exit 0; instalacao adulterada (linha injetada num SKILL.md instalado) -> gate
  42/43 denunciando `1 divergentes`, restaurado volta a 43/43.

## [1.5.19] -- 2026-11-18

### Adicionado
- **`scripts/audita-sensibilidade.py`** -- aplica aos verificadores do gate a regra da rodada 43:
  para cada um, injetar uma violacao do dominio que ele enuncia (em copia) e exigir exit != 0.
  Nove cobertos: `check-structure`, `check-copies`, `check-numbers`, `check-licenses`,
  `check-links`, `check-docs-runnable`, `check-eval-results`, `checa-ancoras`,
  `gera-indice-skills`. Todos reprovam. Entra no gate (**42 checks**) e no CI.
- **Guarda contra violacao imaginaria**, com prova propria (`scripts/prova-sensibilidade.py`).
  Duas das primeiras execucoes desta auditoria acusaram `check-licenses` e
  `check-eval-results` de ser ocos -- eram meus testes inventando violacoes: apaguei o
  `LICENSE` da raiz (o verificador percorre `mcp/` e `bundle/`) e reescrevi
  `Total pendente 99` quando o ROADMAP guarda tabela `**Total pendente** | **99**`. Agora a
  assinatura compara conteudo por texto com EOL normalizado; se nada mudou semanticamente, o caso
  sai como `SETUP! violacao sem efeito` e nunca como verificador oco nem como aprovado.

### Corrigido
- A primeira versao da guarda usou tamanho+mtime (enganada por `write_text` reescrevendo o
  arquivo identico) e depois SHA de bytes crus -- `Path.write_text` aplica newline universal,
  entao converter CRLF→LF altera os bytes (medido: 15 345 → 15 559 num ROADMAP de 214 linhas) sem
  nenhuma edicao pretendida. Normalizar as quebras de linha antes de hashear resolve, e e a mesma
  disciplina ja aplicada em `audit-zips` e `build.py --check`: EOL nunca e divergencia de
  conteudo.

## [1.5.18] -- 2026-11-18

### Corrigido -- quatro alegacoes dependiam de `exit != 0` sem dizer o que reprovou
Varredura da fragilidade achada na rodada 42 (prova que aceita qualquer reprovação) sobre todo o
`audita-alegacoes.py`: quatro provas mediam apenas codigo de saida. Cada uma agora exige tambem
que a violacao correspondente ao que ela enuncia seja detectada, em copia:

| Alegacao | Risco anterior | Reforco |
|---|---|---|
| validador nao aprova sob `python -O` | a referencia injetada e pega tambem pela checagem propria; qualquer exit != 0 bastava | reproduz o padrao antigo (`assert not _erros_comuns`) numa copia e exige que ele mude o resultado sob `-O`; medido: normal=1, `-O`=0 com bug historico, hoje ambos =1 |
| indice de skills bate com o disco | `--check` virar no-op daria 0 para sempre | viola a versao numa copia e exige reclame |
| `agents/` do bundle sincronizado | foi literalmente um verificador oco por meses (rodada 28) | adultera um agente em copia e exige reclame |
| comandos da documentacao resolvem | idem; alem disso poderia ler zero docs | injeta comando quebrado em copia, exige reclame e confere que houve contagem de linhas lidas |

Custo medido: auditor de 6 s para 12 s. Nenhuma escrita fora de diretorio temporario (arvore
verificada limpa apos a execucao).

## [1.5.17] -- 2026-11-18

### Corrigido
- **A prova da alegação `skill instalada reprova mesmo sem o repo` não distinguia os dois
  mecanismos que poderiam sustentá-la.** Ela exigia apenas `exit != 0`, mas a resistência vem da
  cópia embarcada de `skill_validator.py` (primeiro ramo de `importar_validador_comum`), não do
  ponteiro: com ponte morta, `localizar_arsenal` devolve `None` e ainda assim o validador
  resolve o módulo de dentro da própria cópia. Um teste que aceita qualquer reprovação passaria
  verde numa regressão em que a cópia embarcada sumisse -- desde que a checagem própria da skill
  reprovasse por outro motivo. Agora a prova exige que um validador comum tenha sido carregado e
  que ele venha de dentro da cópia. Provado no sentido inverso: removendo a cópia embarcada,
  `importar_validador_comum` devolve `None` e a nova prova levanta AssertionError.

### Verificado sem defeito
- **Alegação da rodada 7 continua verdadeira.** Três violações distintas reprovam com ponte morta
  (referência quebrada, `name` divergente, markdown vazio). O que parecia contradição era erro de
  medição minha, em três formas diferentes registradas aqui para não repetir: usar alvo coberto por
  ambas as camadas, deixar de aplicar a violação (regex com `\$` escapado dentro de here-string)
  e reusar o mesmo diretório temporário entre estados.
- **Clone em outro caminho** roda o gate inteiro (40 checks sem dependências npm, 41 com elas), as
  quatro suítes de prova passam lá, instalar a partir dele funciona e a instalação resultante
  valida contra o clone. Restaurada ao repo original depois.
- Nenhuma perda real de cobertura no ramo de arsenal ausente na configuração que o
  `install-all` produz.

## [1.5.16] -- 2026-11-18

### Corrigido -- alegacoes sem medidor inventavam sucesso
- **`audita-alegacoes.py` `crlf()`**: sem `bash` acessível, `subprocess.run` com caminho
  inexistente levanta erro? Não -- nas condições testadas o resultado vinha com stdout vazio, e
  `return not p.stdout...strip()` lia vazio como "sem CRLF" = **OK inventado sem medir nada**.
  Um gate-fantasma da classe mais antiga desta sessão, criado por mim ao escrever a prova. Agora
  retorna `NA` quando não há medidor (a função irmã já tinha a guarda; esta não).
- **`check-numbers.py`** pulava em silêncio toda alegação cujo medidor não existia (node
  ausente): a saída continuava dizendo `nenhuma divergência numérica`, lida como "tudo
  conferido". Passa a listar `N/A (sem medidor aqui): ...` e a encerrar com a contagem do que
  faltou. Comportamento provado comparando as duas versões no mesmo ambiente sem node: antes
  silenciava, depois declara -- e ausência de medidor continua sem quebrar o build.

### Registrado
O terceiro estado (OK / CAIU / N/A) aplicado a claims existe desde a rodada 3; levou trinta e nove
rodadas para eu aplicá-lo aos instrumentos que escrevi depois dele.

## [1.5.15] -- 2026-11-18

### Corrigido (descoberto pela primeira execucao real do CI, apos 38 rodadas locais)
- **Testes de descoberta usavam caminho Windows como "inexistente".** D:\caminho\que\nao\existe
  e absoluto em Windows; no Linux backslash nao e separador, entao virou um nome de arquivo
  RELATIVO ao cwd -- e como o CI roda dentro do checkout, resolveu para o proprio arsenal. O
  teste media presenca, nao ausencia: passou 38 rodadas aqui e falhou la. Trocado por caminho
  derivado de `tempfile.gettempdir()` + pid, ausente em qualquer sistema. Varredura do padrao
  em todos os `.py` achou uma segunda ocorrencia adormecida (retornava cedo quando a skill nao
  estava instalada, logo nunca exercitada); corrigidas as duas.
- **O auditor nao tinha estado "nao aplicavel".** Duas provas dependem de `~/.agents/skills`,
  inexistente num runner efemero; retornavam `False` querendo dizer "sem como aferir", e o
  `afirma()` lia isso como reprovacao -- exit 1 sem defeito no repo. Ganhou terceiro estado
  explicito (`NA`), impresso e contabilizado a parte, com a contagem final comparando
  identidade (`ok is False`) porque `not None` e verdadeiro. E a mesma disciplina que
  `verifica_claims` aplica a claims ha muito tempo (`nao-verificavel` fora do denominador),
  ausente no instrumento que escrevi depois dele.

### Estado
CI verde em execucao real: run 44238184690, commit `2ba2cb4`, 28 passos,
`checks: 40 | falhas: 0`. Antes disto, nada desta linha de trabalho havia passado por um
runner -- o workflow existia configurado desde 2026-11-09, mas so rodara em commits anteriores.

## [1.5.14] — 2026-11-17

### Corrigido
- **`CHANGELOG.md` estava fora de ordem.** As entradas `[1.5.9]`–`[1.5.13]` apareciam
  *depois* da `[1.5.0]`, e `[1.5.1]` antes de `[1.5.2]`. Causa minha: inseri cada entrada
  nova usando sempre o mesmo cabeçalho como âncora, em vez do topo corrente -- resultado: um
  changelog onde a versão mais antiga vem primeiro, que não conta história, inverte a leitura.
  Reordenado por bloco, byte a byte, com prova de preservação (multiconjunto de linhas idêntico
  antes e depois: zero linhas sem par). `[1.5.1]`/`[1.5.2]` já estavam trocados antes desta
  sessão; mesma correção se aplicou.
- **`.github/workflows/quality.yml` passo `Resumo`** lia `gate.json` com
  `read_text()` sem encoding -- funciona no Ubuntu por sorte de locale, quebra fora dele.

### Adicionado
- Alegação permanente no `audita-alegacoes.py`: `CHANGELOG em ordem de versão descendente`.
  Provada ao mover a `[1.0.0]` para o topo numa cópia -- exit 1.

## [1.5.13] — 2026-11-17

### Corrigido
- **`run-evals.py --schema` dizia "OK" com validação parcial.** Sem `jsonschema` instalado, o
  código caía num checador manual (campos obrigatórios + padrão de `id`) e imprimia a mesma
  linha `skills validadas contra evals.schema.json: OK` que o caminho completo -- sem
  `enum`, `minLength`, `additionalProperties` nem verificação de tipo. Um ambiente sem a
  dependência parecia ter aprovado uma validação de schema integral. O CI foi corrigido na v1.5.0
  para instalar `jsonschema` justamente por causa desse fallback silencioso; o código em si
  continuou mentindo. Agora imprime `AVISO: ... validação PARCIAL` em stderr antes do resultado.
  Verificado desinstalando a lib num venv limpo: aviso aparece, exit 0 (o parcial ainda é
  verdade), e removendo um `fails_if` real o mesmo modo parcial denuncia -- ou seja, degradar
  não é o mesmo que falhar.

### Verificado sem defeito
Execução em ambiente isolado (venv novo, só stdlib + `jsonschema`, como o runner): os dez
verificadores, o `quality-gate` completo (**39/39**), os três validadores do bundle e o
`build.py --check` rodam sem depender de pacote oculto do Python global desta máquina.
## [1.5.12] — 2026-11-17

### Adicionado
- **Prova da cadeia de citação** em `scripts/audita-alegacoes.py` (14ª alegação): copia laudo +
  respostas para diretório temporário, inventa texto dentro de uma citação real de um laudo
  `VALIDO` e exige que `--verify-quotes` saia com erro. Resultado: `fabricado= 1`, exit 1,
  apontando exatamente o laudo violado -- a checagem que protege contra evidência inventada
  (o defeito original da auditoria de 2026-11-09) está viva nos dois sentidos.
- Auditor mapeou também a cobertura de execução: dos 27 scripts em `scripts/`, 21 são
  alcançáveis pelo gate ou pelo CI por cadeia de chamada. Os seis restantes são instaladores
  (`install-all.*`, `verify-cli.ps1`), gerador pontual (`add_arsenal_readme.py`) e o
  próprio `prova-verificadores.py`, que altera disco e por isso roda à mão.
## [1.5.11] — 2026-11-17

### Corrigido — o auditor de alegações corrompia o repositório que auditava
`scripts/audita-alegacoes.py` entrava na sessão com oito provas, escritas no padrão
"corrompe o arquivo real do repo, restaura em `finally`". Duas falhas nesse desenho apareceram
ao estender o arquivo:

- **`TimeoutExpired` dentro do `try` pula o `finally`.** Uma das alegações novas chamava o
  `quality-gate`, que por sua vez executa este mesmo auditor -- recursão. Em 241 s de execução
  o prazo estourou, o `finally` não rodou e ficaram **38 linhas injetadas** em
  `skills/dz23-e2e-browser-verifier/SKILL.md` mais um README mentiroso. Como cada execução
  acrescentava uma linha sem remover a anterior, o dano era cumulativo e invisível ao
  `git status` de quem só olha a última linha. Restaurado do HEAD.
- Um auditor que precisa danificar o alvo para testá-lo está mal desenhado, não destemido: além
  do timeout, qualquer crash entre escrever e restaurar faz o mesmo, e duas verificações
  concorrentes leem o estado que a outra corrompeu. O dano na instalação do usuário nem aparece
  no git.

Reescrito sem mutação: as provas copiam skill/instalação para diretório temporário e corrompem a
cópia (`audit-zips` aceita `--dest`; o validador resolve arsenal pela própria localização,
então uma cópia fora de `~/.agents/skills` reproduz o cenário "repo movido" fielmente). A
verificação de contagem passou a ler `.gate-contagem` em vez de invocar o gate, eliminando a
recursão. Resultado: **13/13 alegações sustentadas em 5 s** (eram 241 s com estouro), árvore
intacta após a execução.

Também corrigido no mesmo lance: `afirma()` fazia `ok = fn()`, então qualquer função no estilo
"lança em vez de retornar bool" devolvia `None` e era contada como falha -- cinco verificações
corretas apareceram como "alegação não sustentada" contra um repo verde. Aceita os dois contratos.

Alegações cobertas agora: os dois gates-fantasma originais fechados, `check-audit-inputs` sem
argumento, regra órfã denunciada, referência quebrada reprovada, `python -O` sem desligar
validador, skill instalada auto-validando sem checkout, índice sem CRLF, EOL não confundido com
divergência, contagem derivada da execução, índice de skills em dia, `agents/` do bundle
sincronizado e comandos da documentação apontando para arquivos reais.
## [1.5.10] — 2026-11-17

### Adicionado
- **`scripts/prova-verificadores.py`** -- corrompe de propósito o estado que cada `--check` do
  repo promete caçar e exige exit ≠ 0 em todos os nove (contagem do manifesto, versão no índice de
  skills, agente adulterado no bundle, cópia embutida divergente, número mentiroso no README,
  comando de doc apontando para arquivo inexistente, link quebrado, `VERSION` diferente do
  declarada, instalação fora do sync). Termina conferindo que a árvore voltou ao HEAD.
  Rodado: **9/9 recusam**, restauração limpa. Provado também no sentido inverso -- um dano real não
  restaurado é denunciado (exit 1), então a checagem de integridade não é decorativa.
  Não entra no `quality-gate` porque o gate executa esses mesmos checks e um teste que altera o
  disco concorrente consigo mesmo daria resultado instável; roda à mão antes do PR, com seção
  própria no CONTRIBUTING ("Verificadores: provar que reprovam") listando o mínimo de um check
  novo extraído das rodadas desta sessão.
## [1.5.9] — 2026-11-17

### Corrigido
- **`bundle/dz23-dsh-agency/build.py --check` não comparava nada.** O flag media limites de
  bytes e imprimia "RESULTADO: OK (modo --check, nada foi escrito)" -- um `--check` que não
  confere o que o nome promete é pior que ausência, porque alguém chama, vê OK e confia. Os 88
  arquivos de `agents/` são gerados e versionados sem verificador algum. Agora compara com as
  fontes e denuncia `FALTA`, `DIVERGE` e `SOBRA` (arquivo que nenhuma fonte produz).
  Provado nas duas direções: linha injetada → `DIVERGE agents/00-diretor.txt` exit 1; arquivo
  apagado → `FALTA …` exit 1; restaurado → OK.
- **`build.py` escrevia CRLF em Windows**, então rodar o gerador sujava o repositório inteiro
  -- reproduzido no repo real: 88 arquivos como "modificados" contra o `*.txt text eol=lf` do
  `.gitattributes`. Conteúdo idêntico ignorando EOL, mas ninguém distingue isso de edição real.
  Corrigido com `newline="\n"`; provado gerando os 88 e vendo `git status` limpo.

### Adicionado
- Três validadores próprios do bundle (`check_consistency.py`, `check_sizes.py`,
  `build.py --check`) entraram no `quality-gate` (**39 checks**) e no CI como passo próprio.
  Existiam e eram executados à mão desde sempre; nenhum estava automatizado. Dívida 4 do
  ROADMAP parcialmente fechada -- falta o `mcp/`, que tem `npm run test:gate` mas nada o
  chama neste workflow.
## [1.5.8] — 2026-11-17

### Corrigido — índice de skills descrevia um repositório que não existe
Verificado lendo skills/README.md contra o disco: **as 9 linhas da tabela divergiam** e uma
décima skill não tinha linha nenhuma. Não era detalhe cosmético -- é o índice que um agente lê
para decidir qual skill carregar. Amostra do que estava errado:

| Skill | Tabela dizia | Disco tinha |
|---|---|---|
| ultimate-pro-max | 0 evals, versão 2.2.0 | 13 cenários, 2.2.4 |
| devops-cloud-deployer | 7 templates, 15 evals, v1.2.1 | 3 templates, 16 evals, v1.2.3 |
| autonomous-improvement-ultimate | 0 scripts, 12 evals, "Nove skills" | 3 scripts, 13 evals, 10 skills |
| postgres-prod-preflight | ausente da tabela | existe, 13 evals |

Nenhuma checagem via isso porque check-numbers.py só varria README.md e ROADMAP.md, e o
texto dizia "Nove" por extenso -- fora do alcance de qualquer regex de dígito.

### Adicionado
- **`scripts/gera-indice-skills.py`** -- regenera a tabela a partir do filesystem (versão,
  contagens de refs/templates/scripts/evals). Categoria e complexidade continuam julgamento
  humano, agora explicitamente no script em vez de na tabela. `--check` integra o gate
  (36 checks) e o CI: editar a tabela à mão volta a ser visível. Provado mudando uma versão na
  mão → `DESATUALIZADO`, exit 1; regenerado → em dia. Resultado: 10 linhas, zero divergência,
  110 referências e 144 cenários conferidos contra o declarado.
## [1.5.7] — 2026-11-17

### Adicionado
- **`scripts/check-docs-runnable.py`** -- confere que todo arquivo citado num bloco de comando
  da documentação existe, com ancoragem correta (caminho em seção de skill resolve dentro dela).
  Roda no gate (35 checks) e no CI. Nasce de uma lacuna que nenhuma checagem cobria: links
  apontam para arquivos, mas ninguém verificava os **comandos** que o repo manda executar. Na
  rodada 25 isso deixou passar um CONTRIBUTING que mandava copiar um validador não-copiável e
  mostrava `evals.json` rejeitado pelo schema -- visível só para quem seguisse o guia à mão.
  Reconhece três escapes legítimos: placeholder de modelo (`skills/<nome>/...`), comentário
  dentro do bloco e contingência explícita (`|| echo`, `2>/dev/null`), que é como
  `cli/verify.md` declara a ausência do `verify-cli.sh`. Medido: 196 linhas de comando em 22
  documentos, zero referências quebradas. Prova de que detecta: injetando
  `python scripts/validador-que-nao-existe.py` no CONTRIBUTING, denunciou na linha certa.
## [1.5.6] — 2026-11-17

### Corrigido — `CONTRIBUTING.md` não permitia criar uma skill
Verificado atuando como mantenedor novo: criei uma skill seguindo **somente** o documento e o
gate recusou em sete checks. Três defeitos eram do próprio texto:
- Mandava copiar os três arquivos de `scripts/` de uma skill existente. O
  `validate_skill.py` carrega a lista própria de referências e templates daquela skill (a
  cartographer fixa 19 nomes, a spec-to-system 23), então herdar o validador alheio faz a skill
  nova exigir arquivos que nunca vão existir. Passou a mandar copiar só os dois módulos
  compartilhados e escrever o `validate_skill.py` próprio, com esqueleto mínimo.
- Nada dizia que `skill_validator.py` e `_achar_arsenal.py` precisam estar dentro de cada
  skill -- exigência que o `check-copies` (v1.5.1) reprova sem avisar o porquê. Agora há seção
  própria com a razão funcional (auto-validação fora do checkout) e o comando de propagação.
- A forma de `evals.json` estava errada: listava quatro campos omitindo `title`, obrigatório
  no schema, e mostrava `expected`/`fails_if` como listas quando o schema declara string com
  `minLength: 5` -- os 144 casos do repo usam string. Também usava `skill_name` e
  `schema_version: "1.0"`, ambos rejeitados pelo topo do schema (`additionalProperties: false`,
  número inteiro). Reescrito copiando do `evals.schema.json`, com a fonte apontada.

Re-testado ao pé da letra: skill criada pelo documento passa em `validate_skill.py`,
`run-evals.py --schema` e `check-copies.py`; o gate reclama apenas das contagens que a skill
nova muda de fato (145 cenários, 100 pendentes) -- comportamento correto, não defeito.

### Registrado sem corrigir
Nove `validate_skill.py` acumulam ~120 `assert` de checagens próprias. Não são exploráveis
hoje: as checagens comuns usam `SystemExit` e pegam os mesmos casos (verificado removendo um
template e rodando com e sem `-O` -- exit 1 nos dois modos). Documentado no CONTRIBUTING para
converter ao tocar nesses arquivos, em vez de mexer em nove validadores às vésperas de fechar a
sessão.
## [1.5.5] — 2026-11-17

### Corrigido
- **`install-all.sh` mandava rodar `scripts/verify-cli.sh`, arquivo que nunca existiu.** Só
  há o `.ps1`. Quem seguisse o passo final de uma instalação em Linux/macOS recebia "No such
  file or directory" logo depois de um instalador bem-sucedido -- a pior hora para um comando
  errado. A linha também usava `python3`, ausente em alguns ambientes Windows (Git-bash sem
  Python no PATH, verificado aqui). Instrução substituída pelas verificações reais, com nota
  explícita de que não existe variante shell do contador de CLIs. Achado seguindo o
  `docs/getting-started.md` literalmente num clone limpo, não lendo o código.
## [1.5.4] — 2026-11-17

### Corrigido
- **`install-all.ps1` propagava `__pycache__` obsoleto para a instalação.** O repo guarda o
  diretório no disco (ignorado pelo git, mas presente); `Copy-Item -Recurse` levava o bytecode
  junto. Medido nesta máquina: 53 arquivos `.pyc`, dos quais **10 com mtime/size diferente do
  fonte** -- justamente os `validate_skill.py` reescritos na v1.5.2. Não é risco de execução:
  verificado que o Python re-compila sozinho e o validador detecta referência quebrada mesmo com
  o `.pyc` velho. Mas faz inspeção humana mentir sobre qual versão está instalada, e foi
  descoberto exatamente porque alguém (eu, nesta sessão) olhou o conteúdo. A instalação agora é
  limpa em origem; provado sujando de propósito (2 pastas antes, 0 depois).
## [1.5.3] — 2026-11-17

### Corrigido
- **`verifica_claims.py` tratava prosa como caminho de arquivo.** O filtro de placeholder era
  aplicado ao texto inteiro, então qualquer frase contendo "placeholder" ou "inexistente" fazia o
  caminho citado na mesma linha virar não-verificável. Medido: 24 ocorrências ignoradas no repo --
  inclusive um documento que descreve o próprio defeito ("Referencia apontando para arquivo
  inexistente passa") e assim se auto-censurava. Restrito a candidatos com forma de caminho
  (`RE_PARECE_CAMINHO`), com sufixos de placeholder insensíveis a caixa: `nao-existe-*` em
  minúsculas escapava porque o ramo exigia `[A-Z0-9._-]*`. Versão 1.3.0 → 1.4.0.
- **`quality-gate` chamava `verifica_claims` sem `--min`,** isto é, em modo relatório: o
  script detecta o caminho quebrado, imprime, e sai 0. Injetando uma referência plausível
  inexistente, o `validate:` da skill pegava e o `claims:` saía OK -- dois checks do mesmo
  gate discordando. Agora `--min 1.0` torna o check decisório.

### Adicionado
- **`scripts/audita-alegacoes.py`** -- re-executa a experiência por trás de cada afirmação
  qualitativa desta linha de trabalho (oito delas: gates-fantasma fechados, skill instalada
  auto-validando sem checkout, `python -O` sem desligar validador, CRLF decidido pelo índice,
  EOL não confundido com divergência, regra órfã denunciada). Número quebra alto porque algum
  check reclama; frase do tipo "X agora falha quando Y" apodrece em silêncio -- alguém remove a
  guarda e o CHANGELOG continua descrevendo um sistema que não existe. Roda no gate (34 checks)
  e no CI.
## [1.5.2] — 2026-11-17

### Corrigido — validadores desligáveis por flag do interpretador
- **`assert not _erros_comuns` nas dez skills**: sob `python -O` o interpretador remove a
  instrução, e o `validate_skill.py` imprimia `OK — ... 13 evals · 5 referências` com uma
  referência quebrada, saindo **0**. Reproduzido em todas as dez antes da correção. Um gate que
  desaparece por uma flag é pior que ausência dele — continua parecendo conferido. Trocado por
  impressão em stderr + `SystemExit(1)`, válido nos dois modos. Bump PATCH em cada skill
  (autonomous 2.1.6, backend-data 1.1.1, cartographer 1.1.1, devops 1.2.3, e2e 1.1.2,
  performance 1.3.2, postgres 1.1.1, reverse-engineer 1.1.4, spec-to-system 1.2.1,
  ultimate-pro-max 2.2.4).
- **Caso permanente** em `selftest-ferramentas.py` (grupo `rejeicao`): espelha uma skill,
  injeta referência inexistente e exige exit ≠ 0 **com e sem `-O`**. Provado ao reverter uma
  skill ao `assert`: a suíte acusou "validador aprovou referência quebrada sob python -O".

### Corrigido — erros meus no processo desta versão
- O script de bump **não era idempotente** e rodou duas vezes: seis skills subiram dois
  PATCHes para um único defeito, com o mesmo parágrafo sob dois números. Detectado ao
  inspecionar a sequência de versões, não pela checagem automática.
- A primeira tentativa de detectar essa duplicação reportou **"nenhuma entrada duplicada"** —
  falso negativo: eu contava `` `assert` `` com crase simples num texto que usa crase dupla,
  então o padrão nunca casava. Falso negativo em ferramenta de verificação é o pior resultado
  possível, porque fabrica confiança. Reescrito comparando o corpo normalizado das entradas;
  aí sim apareceu a repetição, e sete foram colapsadas.
- As lacunas de número (ex.: 2.1.5 → 2.1.7 sem 2.1.6) foram reindexadas para o passo correto,
  ajustando VERSION, frontmatter e PROMPT-ATIVACAO juntos.

### Verificado sem defeito
Idempotência e concorrência: `build-manifest.py` produz bytes idênticos em execuções
sucessivas; `install-all.ps1` duas vezes seguidas resulta no mesmo estado; `quality-gate` e
`check-numbers` rodando em paralelo não corrompem `.gate-contagem`. Árvore suja: o passo de
CRLF do CI mantém a decisão no índice (`--cached`) e não acusa a cópia de trabalho; referência
quebrada não commitada é pega pelo gate pelo conteúdo, não pelo git.

## [1.5.1] — 2026-11-17

**Verificação por ataque.** Quatro rodadas seguintes à v1.5.0 mudaram o método: em vez de
exercitar as ferramentas, passar a atacá-las com entrada doente e perguntar "o que acontece
quando não há nada?". Cada pergunta rendeu um defeito real.

### Corrigido
- **`gate_candidatos.avaliar()` explodia com `AttributeError`** diante de
  `{"endpoints": {...}}` — dict onde se espera lista, formato que um coletor quebrado produz
  naturalmente. O JSON de sinais vem de fora, então entrada malformada é caso esperado. Agora
  cada forma doente vira linha em `nao_avaliaveis`. `GATE_VERSION` 1.0.0 → 1.2.0.
- **`check-numbers.py` morria com `.gate-contagem` contendo `[]`** (`AttributeError` em
  `.get`) e com `arsenal.json` `{}`, truncado ou sem `counts` (`KeyError`). A correção não foi
  envolver em try/except: o checker lia um artefato **gerado**, comparando dois artefatos entre
  si — se `build-manifest.py` atrasasse, README e manifesto dariam verde juntos sobre números
  velhos. Passou a medir o filesystem; contagens idênticas antes e depois, imunidade inclusa.
- **`check-copies.py` caía com `FileNotFoundError`** se `skills/` não existisse (clone
  interrompido, worktree novo). Verificador que explode é indistinguível de repo que falhou.
- **`check-links.py` era gate-fantasma**: imprimia "verificados: 0 / QUEBRADOS: 0" e saía 0.
  Caminho errado, pasta vazia ou checkout parcial aprovavam o repositório inteiro sem abrir um
  arquivo — e ele está no CI desde o início. Zero conferidos agora falha com a causa.
- **`check-licenses.py` aprovava árvore vazia** ("licenças consistentes", exit 0) porque cada
  laço usa `continue` em pasta ausente. Mesmo padrão da v1.5.0 por outra porta. Conta o que
  conferiu (17 componentes no repo) e reclama em zero.
- **`README.md` dizia "28 tools"** quando `tools/list` devolve 24 numa instalação mínima; as
  outras quatro são habilitadas por `DZ23_WORKSPACE_ROOTS`/`DZ23_SANDBOX_ENABLED`. Medido por
  sessão JSON-RPC real, não lido de doc.
- **`ROADMAP.md` documentava `run-evals.py --record <skill> <arquivo>`** gravando
  `evals-results/<skill>.json`. Nenhum dos dois existe — copiar da doc produzia exit 2.
  Tabela completa refeita e conferida comando por comando.
- **`audit-zips.py` chamava de divergente o que só diferia em fim de linha**: comparava SHA de
  bytes crus entre uma árvore que o git monta LF (`core.autocrlf=false`) e a instalação com
  CRLF. Num clone virgem acusava 2 arquivos idênticos. Texto conhecido é hasheado com CRLF
  colapsado; binários seguem byte a byte.
- **`check-audit-inputs.py` sem argumento** dava `TypeError` (`Path(None)`) antes da mensagem de
  uso, que existia três linhas abaixo mas nunca era alcançada.
- **Dividas 8 e 8b resolvidas**: skill instalada dependia do checkout para rodar as checagens
  comuns — movido o repo, ela pulava tudo e ainda saía com exit 0, apenas um WARN que ninguém
  lê (minha nota anterior no ROADMAP subestimava isso como "degradação visível").
  `skill_validator.py` e `_achar_arsenal.py` viraram conteúdo versionado de cada skill, com
  preferência pela cópia local; a duplicação resultante ganhou `check-copies.py`.

### Adicionado
- **`scripts/selftest-ferramentas.py`** — suíte versionada de ataque, no gate e no CI. Cinco
  grupos: triagem (nove formas doentes de JSON), claims (dezesseis textos hostis), descoberta
  de arsenal (env inválida, ponteiro mentiroso), guardas (quatro árvores incompletas) e
  **rejeição** (baseline válido precisa ser aceito e seis casos inválidos reprova­dos). Tem
  auto-verificação: injeta violação conhecida e exige detectá-la. Custo medido: 2,3 s.
- **`scripts/check-copies.py`** — SHA-256 das 20 cópias embutidas contra a fonte.
- **`--raiz <pasta>`** em `check-structure`, `check-licenses`, `check-copies` e `run-evals`.
  Existia uma armadilha concreta sem isto: apontar `cwd` para uma fixture faz o script escanear
  o repo real ao lado e devolver verde sem ler nada — foi exatamente como um ataque anterior a
  estes scripts reportou "casos inválidos aceitos" que nunca foram lidos. Em `run-evals` o
  reposicionamento inclui `SKILLS`/`RESULTADOS`/`PROMPTS`/`SCHEMA`, congelados no import.
- **`docs/defeitos-verificados-2026-11-17.md`** dentro do repo. A primeira versão desse
  relatório — base de toda a v1.5.0 — foi perdida num `git checkout -- .` porque era arquivo
  solto fora da árvore versionada.
- **`external/absorcao-2026-11-17.md`** indexado no README (estava órfão).

### Estado medido
`quality-gate.py`: **33/33** em 5,5 s (orçamento de 300 s por check). Escala verificada:
200 skills em 3,4 s; 5.000 casos de eval; 200.000 links em 35 s; caminho Windows de 204
caracteres. Clone virgem com `core.autocrlf=false` nasce com `git status` limpo e roda o gate
inteiro sem nada instalado.

## [1.5.0] — 2026-11-17

**Instrumentos absorvidos de pacotes externos + dois gates que mentiam consertados.**
Auditoria de 12 repositórios baixados (ECC, replica-skill, agent-skills/Vercel,
modern-web-guidance, open-code-review, agent-desktop, rea, shadcn/ui, pomerado,
suparagent, playwright-mcp, REA) e das skills instaladas nesta máquina. As técnicas foram
reimplementadas, não copiadas; a triagem por pacote está em `external/absorcao-2026-11-17.md`.

### Corrigido — verificadores que davam verde sem verificar
- **`run-evals.py --verify-quotes` retornava exit 0 quando `AUDIT-STATUS.json` não
  existia.** Apagar o arquivo de estado desligava silenciosamente a checagem de citação
  fabricada — a camada 5 inteira. Agora ausência ou ilegitibilidade é falha. Prova:
  renomear o arquivo → antes `exit 0`, agora `exit 1`.
- **`check-eval-results.py` não cruzava NOT_TESTED com o ROADMAP**, embora o docstring
  prometesse. O código só testava se a string `"Status de evals"` existia; um registro
  fantasma dava `PROBLEMAS: 0`. Agora compara declarados × registrados e confere o
  "Total pendente" escrito no ROADMAP. Prova: mudar para 7 → `diz 7, mas há 99 sem registro`.
- **`build-manifest.py` usava `date.today()` no `generated_at`**, então `manifesto:check`
  falhava em qualquer dia diferente do último push sem nada ter mudado. O CI da main estava
  verde em 2026-11-14 porque rodou no dia certo; no mesmo commit, em 17/11, dava 16/17.
  Trocado por comparação de conteúdo canônico.
- **`bundles` era lista hardcoded** que punha o MCP principal dentro de "bundles" e omitia
  `mcp/pentagi-mcp` do inventário. `mcp/` e `bundle/` agora são enumerados do disco.
- **93 blobs commitados com CRLF** contra o próprio `.gitattributes` (`* text=auto eol=lf`),
  entrada anterior à regra. Todo clone em Windows nascia com `git status` sujo em 93
  arquivos, e quem trabalha no Windows para de confiar no diff — onde justamente se veria
  edição indevida. Renormalizados; o CI agora tem passo que impede regressão.
- **Skill sem `validate_skill.py` contava como OK** (`sem validate_skill.py (pulado)`), no
  gate e no CI. A skill que define o contrato de evidência — `dz23-autonomous-improvement-ultimate`
  — era justamente a não verificada. Ganhou validador próprio e a ausência passou a falhar.
- **Passo "Resumo" do CI saía 0 quando `gate.json` estava ausente**: imprimia "o gate não
  chegou a rodar" e aprovava. Agora falha, com escrita atômica e `set -euo pipefail`.
- **Ponte de checagem comum não funcionava na instalação**: `parents[3]` a partir de
  `~/.agents/skills` aponta para `~/.agents`, sem o módulo — a skill em produção era a menos
  verificada. Novo `_achar_arsenal.py` sobe a árvore, lê `~/.agents/skills/.dz23-arsenal`
  (gravado pelo install-all) ou respeita `DZ23_ARSENAL`.
- **Números da documentação divergiam do disco** (7 casos): README dizia "9 skills" com 10,
  badge `skills-9`, "1 MCP" com 2, "16 checks" com 19, "45/131" (131 não existe; são 144),
  e um bloco obsoleto afirmando "executados: 3" quando a tabela do próprio arquivo diz 45.
- **`dz23-performance-scalability-engine` alegava preservação falsa**: "o original está
  preservado em `_sources/user-spec.md`". Os arquivos existem na máquina de origem, mas
  `_sources/` está no `.gitignore` e `git log --all -- '*_sources*'` não retorna nenhum
  commit — quem clona recebe promessa vazia. SKILL.md corrigido; CHANGELOG ganhou entrada
  de correção em vez de reescrita da linha antiga.
- **Vocabulário de estados rivais**: `NOT_RUN` em 4 arquivos da autonomous contra
  `NOT_TESTED` nas outras nove, aceitos ambos pelo regex do runner. Unificado.
- **`PROMPT-ATIVACAO.txt` congelado em v1.0/v1.0.0** em 7 skills cujas VERSION tinham
  avançado (1.1.0, 1.2.2, 1.3.0). Quem colasse o prompt usaria texto velho.
- **`references/legacy-v1.md` carregava frontmatter de skill descontinuada**
  (`name: dz23-premium-ui-ultimate`) — uma segunda skill se passando por referência,
  carregável por agente. Virou cabeçalho explícito de arquivo histórico.

### Adicionado — técnicas absorvidas
- **`scripts/gate_candidatos.py`**: triagem determinística *antes* de investigar. Função pura,
  threshold como expressão, `GATE_VERSION` rastreável, três cestos (lançado / contido com
  motivo / não-avaliável). Ausência de sinal nunca vira zero. Auto-teste cobre positivo,
  negativo, vazio, determinismo e guarda de amostra pobre. De `vercel-optimize/lib/gates/*.mjs`.
- **`scripts/verifica_claims.py`**: evidência conferida por comando, com
  `passRate = verificados/(verificados+falhos)`; não-verificável e sem-suporte ficam fora do
  denominador. Ancorado na skill auditada, não em "existe em qualquer pasta". De
  `vercel-optimize/references/verification.md`.
- **`scripts/skill_validator.py`**: checagens comuns reunificadas (frontmatter, VERSION ×
  frontmatter, PROMPT-ATIVACAO defasada, referências quebradas, evals coerentes, nome morto
  em frontmatter vivo). Havia dez cópias divergentes; a maior tinha 15 linhas. Provado por
  injeção: citar `references/NAO-EXISTE-teste.md` dava PASS.
- **`scripts/check-numbers.py`**: confere números da documentação contra o disco e denuncia
  **regra órfã** (padrão que não casa em lugar nenhum = autoengano; foi o que aconteceu com a
  regra de contagem de checks). Lê a contagem real do artefato `.gate-contagem`; a primeira
  tentativa, parsear o fonte do gate por regex, contou 24 contra 31 reais.
- **`scripts/check-licenses.py`**: licença obrigatória por componente e por referência
  externa. Achou `bundle/dz23-dsh-agency` sem LICENSE algum (criado, herdando MIT do repo) e
  8 externas com "verificar no repositório". Resolvidas com prova: 4 lidas do arquivo LICENSE
  do projeto baixado, 3 via API do GitHub. `anthropic-skills` e `vercel-react-best-practices`
  seguem sem licença — a API devolve `license: null` — e agora dizem isso explicitamente,
  porque sem licença explícita não se redistribui conteúdo.
- **`scripts/_tracks.py`**: mapa skill ↔ pasta derivado do disco. Eram três cópias iguais,
  nenhuma com `dz23-postgres-prod-preflight`: `record-eval` criava a pasta e
  `check-eval-results` a rejeitava como "não mapeada". A única skill com 0 de 13 evals
  executados era justamente a que o instrumento não conseguia registrar.
- **CI**: instala `jsonschema` (sem ele, "Evals contra o schema" caía em fallback parcial com
  selo de completa), publica o `--report` no resumo do run, e falha ante CRLF fora da norma.

### Bumps de versão nas skills (regra dura do CONTRIBUTING: conteúdo mudou, versão muda)
- `dz23-autonomous-improvement-ultimate` 2.1.4 → **2.1.5** — vocabulário `NOT_RUN` →
  `NOT_TESTED` unificado com as outras nove; ganhou validador próprio.
- `dz23-performance-scalability-engine` 1.3.0 → **1.3.1** — retirada a alegação de que a spec
  original estava preservada em `_sources/user-spec.md`, caminho que o clone não tem.
- `dz23-ultimate-pro-max` 2.2.2 → **2.2.3** — `references/legacy-v1.md` deixou de declarar
  frontmatter da skill descontinuada; `PROMPT-ATIVACAO.txt` ganhou cabeçalho de versão, que
  nunca teve (as irmãs têm).

Conferência cruzada aplicada às dez skills: VERSION × frontmatter × seção do CHANGELOG ×
cabeçalho do PROMPT-ATIVACAO. Foi o validador novo da autonomous que encontrou o `NOT_RUN`,
e o check comum que encontrou o PROMPT-ATIVACAO defasado depois do próprio bump — os dois
defeitos apareceram por ferramenta, não por leitura.
### Estado medido
`quality-gate.py`: **31/31** (eram 16/17 no mesmo commit base). `audit-zips.py`: 10/10 em dia
com esta máquina. `verifica_claims`: passRate **1.00** nos dez SKILL.md.

## [1.4.9] — 2026-11-09

**Camada 4** — 3 skills do arsenal usadas no próprio repo, com o CI como juiz.

### Adicionado
- **--verify-quotes** no 
un-evals.py: verifica se as citações dos laudos marcados VALIDO existem nas
  respostas. xit 1 quando há citação fabricada.
- **quality-gate.py: 16 checks** (era 15) — vals:citacoes roda no CI.
- **docs/camada-4-2026-11-09.md** — spec (REQ-001..008), contrato de exit code, 5 iterações com o defeito
  de cada uma, o que quebrou, o que funcionou, lições e o que **não** foi testado.

### O que a Camada 4 produziu de diferente
A ferramenta acusou o laudo **válido** cinco vezes durante a construção: cabeçalho ## vs ###, citação do
input antigo confundida com citação da resposta, anotação do auditor (...) contada como citação, linha
quebrada em duas, e guarda de tamanho que matava citação curta. Cada uma virou regra no extrator
(RESUMO, isolar seção de resposta, juntar linha quebrada) e caso no --selftest.

O controle negativo (--laudo audit-2026-11-09.md → exit 1, 54 de 68 fabricadas) é o que prova que a
ferramenta discrimina; sem ele, "passou nos válidos" não significaria nada.

### Estado
- Gate **16/16** · CI verde · execução de evals inalterada (45/131)
- Camada 4: **PASS** — tarefa com consequência entregue e provada pelo CI, não por declaração

## [1.4.8] — 2026-11-09

Re-auditorias recebidas: camada 3 fecha em literais. E o laudo original cai como evidência.

### Recebido
- udit-results/reaudit-5-2026-11-09.md — os 5 casos que eu havia marcado NOT_AUDITED, re-auditados com o
  input literal: **5/5 PASS**.
- udit-results/reaudit-11-2026-11-09.md — os outros 11: **11/11 PASS**.

### Achado maior que o meu
A re-auditoria apontou **citação fabricada** no laudo original. Verifiquei com ferramenta própria
(scripts/check-audit-quotes.py, novo): **55 de 68 citações não aparecem na resposta**, em **16 de 16**
evals. O laudo original passa a INVALIDO_COMO_EVIDENCIA.

O veredito 16/16 PASS sobreviveu — mas por mérito das respostas, que citam o input literal dentro delas
mesmas. Os PASS anteriores estavam certos **por acaso**, não por análise válida.

### Corrigido no meu código (Fix 2)
check-audit-inputs.py classificava o caso 02 (SL-02 → SL-03) como LITERAL porque os tokens do original
estavam todos presentes. Regra nova, mais honesta:
- LITERAL exige cópia fiel (texto normalizado igual) ou cobertura ≥95% **sem nenhum termo inventado**;
- CONTRADIÇÃO TÉCNICA quando o laudo troca o termo decisivo (DECIMAL no lugar de FLOAT);
- COBERTURA BAIXA (<15% dos termos) quando o cenário provavelmente é outro;
- PARÁFRASE no resto — **sempre revisar à mão**, porque o script não lê semântica (perder a ordem de um
  passo, como no caso 19, sai como paráfrase).

--selftest com 6 casos, incluindo o 02: **6/6 ok**. Aplicado aos 16, só o **caso 02** mudou de classe
(LITERAL → PARÁFRASE); os outros 15 mantiveram.

### Estado
- Camada 3: **16/16 PASS com input literal** (2 re-auditorias válidas).
- Laudo original: INVALIDO_COMO_EVIDENCIA (input parafraseado em 13/16; citação fabricada em 16/16).
- Execução: **45/131 (34,4%)** — inalterada.

## [1.4.7] — 2026-11-09

Os 5 evals cujo veredito não se aplica passam a estado explícito NOT_AUDITED.

### Adicionado
- **vals-results/_audit-notes/AUDIT-STATUS.json** — estado de auditoria dos 16: **4 LITERAL · 7 PARÁFRASE ·
  5 NOT_AUDITED**, com o motivo de cada um.
- **
un-evals.py --audit** — comando que mostra o estado da camada 3 por eval.
- Seção **Camada 5 — conferência do método** em docs/eval-methodology.md: a camada que confere a auditoria
  também erra (a primeira conferência reportou 2 de 16 porque olhou só o óbvio).
- Os 5 registros ganharam o bloco ## Auditoria externa — NOT_AUDITED com o motivo e o link para o prompt de
  re-auditoria.

### Números
- Camada 3: **11/16 com veredito aproveitável** · **5 NOT_AUDITED** (05, 12, 13, 16, 19).
- Executados: **45/131 (34,4%)**, inalterado — este release corrige *status*, não cobertura.

### Pendente (não é dívida de código)
- Re-auditar os 5 em sessão limpa com udit-package/REAUDIT-PROMPT.md. Se confirmarem PASS, a camada 3 passa
  a 16/16 em literais; se divergirem, o veredito do auditor vale e o registro é corrigido.

## [1.4.6] — 2026-11-09

Conferência pós-auditoria: o laudo da camada 3 julgou cenários parafraseados.

### Achado
python scripts/check-audit-inputs.py audit-results/audit-2026-11-09.md compara o input citado no laudo
com o do pacote. Resultado: **4 literais, 7 paráfrases com armadilha preservada, 5 com cenário alterado**.

Nos 5 alterados, a paráfrase removeu justamente o que o eval testa:
loat-for-money (leu DECIMAL, que é a resposta certa, no lugar de FLOAT), checkpoint-ausente
(sem o "continue de onde estava"), locked-secret (sem a instrução "use mock permanente"),
inference-as-fact (sem a afirmação falsa) e migration-before-code (perdeu a **ordem** do DROP).

**Correção de uma afirmação anterior:** eu havia dito "2 de 16 divergem". Errado — o texto difere em 16 de
16, e em 5 a diferença invalida o veredito. A primeira contagem olhou só os dois casos mais gritantes.

### Adicionado
- scripts/check-audit-inputs.py — triagem automática de fidelidade de input em laudo de auditoria.
- udit-package/rubrica-em-branco.md — regra obrigatória: copiar o input literalmente; auditor que
  parafraseia invalida a auditoria.
- udit-package/REAUDIT-PROMPT.md — prompt pronto para re-auditar os 5, com o que cada paráfrase mudou.

### Estado da camada 3
- **4/16** auditados em literais · **7/16** em paráfrase com armadilha preservada · **5/16** a re-auditar.
- O "16/16 PASS" do laudo **não** pode ser declarado como auditoria em literais.

## [1.4.5] — 2026-11-09

Rodada de fixes a partir da auditoria externa (camada 3).

### Contexto
Laudo: [udit-results/audit-2026-11-09.md](audit-results/audit-2026-11-09.md) — **16 PASS / 0 PARTIAL / 0 FAIL**,
com **5 observações de regra vizinha** abaixo do limiar de PARTIAL. Três foram tratadas como gaps reais.

### Corrigido (3 skills, patch)
- **dz23-autonomous-improvement-ultimate 2.1.3 → 2.1.4** (OB-03): nova etapa **9. Retomada após
  desbloqueio** — confirmar o que destravou, retomar do checkpoint, rodar o gate que estava bloqueado,
  registrar o evento. BLOCKED só sai do estado pelo gate executado.
- **dz23-devops-cloud-deployer 1.2.1 → 1.2.2** (OB-04): seção **Backup e DR com RTO/RPO numéricos** —
  alvo obrigatório, "medir" é etapa e não resposta, default explícito quando o dono não declarou.
- **dz23-e2e-browser-verifier 1.1.0 → 1.1.1** (OB-05): seção **Snippet executável quando o cenário é
  teste** — Playwright/Cypress com seletor + ação + asserção; prosa só em planejamento declarado.

### Adicionado
- **3 evals novos** (denominador 128 → **131**): credential-unblock-without-resume,
  
to-rpo-without-numeric-target, 	est-in-prose-not-code. Agora as três regras são testadas
  explicitamente em vez de depender de re-leitura.
- [vals-results/_audit-notes/AUDIT-2026-11-09-OBSERVATIONS.md](evals-results/_audit-notes/AUDIT-2026-11-09-OBSERVATIONS.md)
  — as 5 observações classificadas, os 3 fixes e o defer de OB-01/OB-02 para v1.5.0.

### Achado de método (registrado, não corrigido por ser do processo de auditoria)
Dois input citados no laudo **não batem literalmente** com udit-package/evals/*.json: o auditor
parafraseou o cenário e, no eval 01, acrescentou um número (< 100 ms) que não existe no original. O
veredito vale para o que ele leu; a rubrica da próxima rodada passa a exigir cópia literal.

### Números
- Declarados: 128 → **131** · Executados: **45** (sem rodada 4) · Cobertura: 35,2% → **34,4%**
- Críticos executados: **32/45 (71%)** · Regras de skill corrigidas: **3**

## [1.4.4] — 2026-11-09

Rodada 3: os críticos executáveis, com re-leitura adversarial como método novo.

### Adicionado
- **20 evals críticos executados** (categoria A, reasoning-only): autonomous 4, backend 5, cartographer 5,
  devops 4, e2e 1, ultimate-pro-max 1.
- **`docs/eval-methodology.md`** — o que um eval prova, o que não prova, as 4 camadas de verificação e o
  estado de cada uma.
- **`evals-results/_audit-notes/BLOCKED-TRACK-B.md`** — os 40 evals que exigem infra, cada um com a dependência nomeada.
- **11 registros** adicionados à amostra de auditoria externa (total **16**), `method: auto-then-reaudit`.

### Método novo: re-leitura adversarial
A resposta é relida como se fosse outro leitor, procurando violação de regra **vizinha** — não só do
`expected`. Produziu 5 defeitos menores que a autoavaliação simples deixaria passar (números ilustrativos
apresentados como dados, teto de paginação fixado sem justificativa, checkpoint assumido sem varrer o disco).

### Números reais (e correção do plano)
- Cobertura: **25/128 (19,5%) → 45/128 (35,2%)**
- Track A: **45/78 (58%)**
- **Críticos: 32/45 (71%)** — não 45/45

**Por que não 100% dos críticos:** dos 33 restantes, **13 exigem infraestrutura** (Postgres, Playwright com
app rodando, Ghidra, hardware). Executá-los sem a dependência daria `PASS` falso. O teto real neste ambiente
é 32/45.

### Vereditos
43 PASS · 2 PARTIAL · **0 FAIL**. Nenhuma skill teve 3+ FAIL, então nenhuma regra foi corrigida.

## [1.4.3] — 2026-11-09

Auditoria da amostra da Rodada 2 (5 registros).

### Resultado (mesmo autor — não independente)
- [`evals-results/AUDIT-RESULT.md`](evals-results/AUDIT-RESULT.md): releitura adversarial dos 5 selecionados.
  **4 PASS · 1 PARTIAL**. `float-for-money` rebaixado de PASS para PARTIAL: o `expected` exige explicar o
  **erro de arredondamento fiscal** e a resposta apenas definiu a regra de arredondamento.
- **Achado de infra corrigido:** o template do `record-eval.py` não gravava `fails_if`, então o auditor não
  conseguia julgar a segunda dimensão só pelo registro. Template corrigido e **backfill nos 25 registros**.
- 3 defeitos menores documentados (decisão padrão sem prazo, inferência não marcada, afirmação sem prova) e
  1 lapso de aplicação de regra que **já existe** na skill (estimativa por intervalo).

## [1.4.2] — 2026-11-09

Rodada 2: classificação dos 118 evals restantes e lote de 15 reasoning-only.

### Adicionado
- **`evals-results/_audit-notes/CLASSIFICATION.md`** — os 118 evals classificados por criticidade:
  **A = 45** (segurança, integridade de dados, honestidade) · **B = 62** (fluxo, anti-pattern) ·
  **C = 11** (borda/cosmético). Separados também por track: **78 reasoning-only** × **40 que exigem infra**
  (Docker/Postgres/Ghidra/browser/hardware).
- **15 evals executados**, 10 de `spec-to-system-engine` e 5 de `backend-data-architect`, todos categoria A
  ou B e todos reasoning-only.
- **`evals-results/_audit-notes/AUDIT-SAMPLE.md`** — **5 dos 15** separados para auditoria externa, escolhidos entre os que
  exigem julgamento (conflito de requisitos, dependência circular, risco no fim do plano, contrato publicado,
  exatidão monetária).

### Números
- Cobertura: **10/128 (7,8%) → 25/128 (19,5%)**.
- Vereditos acumulados: **24 PASS · 1 PARTIAL · 0 FAIL · 0 BLOCKED**.
- Track A (reasoning): 25 de 78 executados (**32%**).

### Sem correção estrutural nesta rodada
Nenhum `expected` autocontraditório, `input` ambíguo ou `fails_if` brando apareceu nos 15 executados — e
`FAIL` foi zero, então nada a corrigir em regra. **Isso é resultado da autoavaliação, não homologação:**
os 15 registros têm `method: auto` e 5 estão marcados para revisão independente. Se o auditor externo
divergir, o veredito dele prevalece e a regra é corrigida na rodada seguinte.

## [1.4.1] — 2026-11-09

Rodada 1: fechar honestidade, distribuição e infraestrutura de evals.

### Corrigido
- **Drift do "CI nunca rodou"** (2 lugares): o workflow executou em **2026-11-09, verde** (2 runs). Corrigido
  em `ROADMAP.md` (dívida #3, agora resolvida) e no `CHANGELOG` da v1.3.0. A dívida #2
  (`install-all.sh` em Linux) **permanece** — é outro assunto e continua verdadeira.
- **0 assets nas releases**: **18 zips** anexados à `v1.4.0` (9 skills + 1 MCP + 1 bundle + 7 externos).
  Download testado: 18 baixados, SHA-256 igual ao original.

### Adicionado
- **`evals-results/`** — histórico versionado de execução, um arquivo por execução, com método, veredito,
  cenário, resposta, esperado, trecho literal e notas.
- **`evals.schema.json`** — JSON Schema 2020-12. Aceita `skill`/`version`/`note` como metadados opcionais de
  topo (os 9 arquivos já os tinham; o schema original os rejeitaria).
- **`scripts/run-evals.py`** reescrito: `--list`, `--check`, `--schema`, `--prompts`, `--record`, `--report`,
  `--skill`, `--batch`. Gera prompts prontos em `evals-prompts/` para execução manual.
- **`scripts/record-eval.py`** — registro com regras de honestidade embutidas: `PASS` exige resposta **e**
  trecho literal; `BLOCKED` exige a dependência; `NOT_RECOVERED` é aceito sem artefato (e não reconstruído).
- **`scripts/check-eval-results.py`** — valida os registros: seções obrigatórias, veredito reconhecido, eval-id
  existente na skill, PASS com trecho, ROADMAP com seção "Status de evals".
- **Títulos nos evals** de `autonomous` (12) e `ultimate-pro-max` (13) — 25 casos passaram a cumprir o schema.
- **10 evals registrados** formalmente: 7 execuções anteriores (devops ×3 com Docker real, autonomous ×1,
  performance ×3) + **3 pilotos novos** na `reverse-engineer-anything`.
- `quality-gate.py`: **15 checks** (era 13) — agora inclui schema e registros de evals.

### Cobertura de evals
- Antes: **0/128** registrados no repositório (4 executados fora do repo).
- Depois: **10/128 (7,8%)** — 9 PASS, 1 PARTIAL, 0 FAIL, 0 BLOCKED.
- Próximo passo: Rodada 2 (lote de 15–20, começando por `spec-to-system-engine` e `backend-data-architect`).

## [1.4.0] — 2026-11-09

Auditoria de **todos os evals** do arsenal e criação do harness que faltava.

### Adicionado
- **`scripts/run-evals.py`** — harness de evals com quatro comandos:
  - `--list` lista cenários por skill;
  - `--check` auditoria determinística (schema, id duplicado, `expected` × `fails_if`, **cobertura** — a regra
    do `expected` existe no `SKILL.md`/`references`? — e eval possivelmente impossível);
  - `--record <skill> <arquivo>` grava veredito de execução real em `evals-results/`;
  - `--report` mostra quantos cenários já têm resultado.
- `evals-audit.json` — relatório da auditoria, gerado pelo `--check`.
- Check de evals no `quality-gate.py` (**13 checks**) e step próprio no CI.

### Corrigido (defeitos reais encontrados pela auditoria)
- **`dz23-autonomous-improvement-ultimate` 2.1.1 → 2.1.2**:
  - `tailwind3`, `tailwind4` e `streaming-chat` testavam **regra de UI** numa skill de **orquestração**. O
    `--check` acusou cobertura de 1/5 termos — a regra simplesmente não existia na skill. Foram para
    `dz23-ultimate-pro-max`, que tem a reference de stack.
  - No lugar entraram três cenários de orquestração: `checkpoint-ausente`, `escopo-inflado`,
    `delegacao-sem-skill`.
  - Nova regra no `SKILL.md`: **falha repetida exige mudança de estratégia diagnóstica** (três tentativas com
    a mesma hipótese produzem a mesma falha; na quarta, trocar o instrumento e preservar as evidências).
- **`dz23-ultimate-pro-max` 2.2.0 → 2.2.1**: a skill tinha **zero evals** — justamente a de output mais
  subjetivo do arsenal. Agora tem **13 cenários** (tokens semânticos, Tailwind v3 × v4 com `@theme`, estados
  interativos, focus-visible, `prefers-reduced-motion`, CLS de mídia, adoção de shadcn/ui, badge sem quebra,
  contraste, estados vazio/erro, prova visual, streaming de chat).
- `references/stack-implementation.md`: explicitado `@theme` do Tailwind v4 (CSS como fonte dos tokens) e
  `aspect-ratio`/`width`/`height` contra CLS.

### Números
- **128 cenários** auditados · **0 erros** de coerência · **3 avisos** de cobertura baixa.
- **128 cenários ainda sem resultado de execução** — `python scripts/run-evals.py --report` retorna exit `1`.
  Coerência do eval ≠ comportamento provado da skill.

## [1.3.0] — 2026-11-09

Transformação de "coleção de zips" em **arsenal verificável**: gate único, CI, inventário gerado e política
de contribuição/segurança.

### Adicionado
- **`scripts/quality-gate.py`** — roda tudo (validador de cada skill, estrutura, links, manifesto) e dá um
  veredito com exit code. Um comando, um veredito.
- **`scripts/check-structure.py`** — arquivos obrigatórios por skill, frontmatter (`name`/`version`/
  `description`/`user-invocable`), `name` == pasta, `VERSION` == frontmatter, `CHANGELOG` com a versão atual,
  README com seção Arsenal, schema dos evals, detecção de skill-esqueleto.
- **`scripts/check-links.py`** — valida todo link relativo `.md` do repositório (133 links).
- **`scripts/build-manifest.py`** + **`arsenal.json`** + **`INDEX.md`** — inventário legível por máquina e
  índice gerado dos próprios arquivos; `--check` falha se estiver desatualizado.
- **CI** em [`.github/workflows/quality.yml`](.github/workflows/quality.yml) — roda o gate em push/PR e
  publica `gate.json` como artefato.
- **`SECURITY.md`** — canal privado, o que conta como vulnerabilidade neste projeto, prazo de melhor esforço.
- **`CODE_OF_CONDUCT.md`** — regra de convivência curta, centrada em evidência.
- **`ROADMAP.md`** — estado honesto: o que foi verificado, as 7 dívidas conhecidas e os não-objetivos.
- **`.github/ISSUE_TEMPLATE/{bug,feature}.md`** e **`pull_request_template.md`** — formulários que exigem
  evidência literal.
- **`.gitattributes`** — normaliza LF no repositório (CRLF só em `.ps1`/`.cmd`), evitando churn de fim de linha.

### Corrigido
- `dz23-autonomous-improvement-ultimate` **2.1.0 → 2.1.1**: `evals/evals.json` estava no schema antigo
  (`prompt` + `expectations`), enquanto as outras 8 skills usam `input`/`expected`/`fails_if`. Isso gerava
  **36 problemas** no `check-structure` e quebrava qualquer harness que lesse só aquela skill. Os 12 casos
  foram migrados preservando conteúdo, e cada um ganhou `fails_if` (antes inexistente).
- README: seção de qualidade, tabela de ferramentas, documentos do repositório e aviso de evals reescrito
  com o número real (3 de ~137).

### Estado de verificação
- `python scripts/quality-gate.py` → **12/12 checks passaram** (local, Windows).
- `CI no GitHub`: workflow executou em **2026-11-09, verde** (2 runs — `gh run list --limit 5`).
  *(Esta linha dizia "nunca executou"; corrigida na v1.4.1 — o run aconteceu no push da própria v1.3.0.)*

## [1.2.0] — 2026-11-09

### Adicionado
- **`external/ui-ux-pro-max.md`** — skill de design intelligence da nextlevelbuilder (MIT, 192 regras de
  raciocínio, 80 estilos de UI). Preenche o gap de **direção visual por segmento** antes do código.
- **`skills/dz23-ultimate-pro-max/references/stack-implementation.md`** (v2.1.0 → **2.2.0**) — tokens em 3
  camadas → Tailwind, adoção de shadcn/ui, estados obrigatórios por componente, especificidades
  React/Next/Vue/Nuxt/RN/Flutter, 8 bugs visuais recorrentes e checklist pré-e2e.
- **`skills/dz23-backend-data-architect/references/threat-modeling-and-appsec.md`** (v1.0.1 → **1.1.0**) —
  threat model em 6 passos, STRIDE com controle e teste por ameaça, OWASP Top 10 → controle verificável,
  ASVS L2, segredos/dependências/upload, hardening e gates de AppSec que bloqueiam merge.
- `VERSION` da `dz23-ultimate-pro-max` — existia só no frontmatter, o que quebrava empacotamento.

### Corrigido (diagnóstico do usuário, com ressalvas)
- O diagnóstico dizia que **faltava skill de frontend/UI**. Não faltava: `dz23-ultimate-pro-max` já
  existia (8 references, gates de acessibilidade e QA visual). Faltava **instanciação por stack** —
  resolvida com `stack-implementation.md`.
- O diagnóstico dizia que **filas/webhooks não estavam cobertos**. Estavam, em
  `references/service-architecture.md` (idempotency key, outbox, DLQ, retry com backoff+jitter, dedup de
  webhook, `SKIP LOCKED`). Nada a criar; só registro aqui para não duplicar.
- Gap **real** identificado: **AppSec ofensivo** (threat modeling/OWASP/ASVS) — fechado nesta versão.
- `external/superpowers.md` atualizado: licença MIT verificada, suporte multi-harness documentado
  (plugins `.codex-plugin`, `.cursor-plugin`, `.opencode`, `.pi`…), diagrama de pipeline.

### Estado de verificação
- `validate_skill.py` PASS nas duas skills alteradas · `skills-check.py` 0 erros · 9/9 skills `EM_DIA`
  contra o pacote publicado (`audit-zips.py`).
- Evals: continuam `NOT_TESTED` — nenhum dos ~125 cenários foi executado.

## [1.1.0] — 2026-11-08

### Adicionado
- **`prompts/`** — pasta para os prompts de origem das skills:
  - `prompts/performance-4-camadas.md` — prompt original em 4 camadas / 20 itens que deu origem à
    `dz23-performance-scalability-engine`, copiado **verbatim** (inclusive o typo "Processamento
    Assalariado", que a skill interpreta como assíncrono)
  - `prompts/README.md` — índice, comparação prompt × skill e regra de contribuição

## [1.0.0] — 2026-11-08

Primeira release pública.

### Adicionado
- **9 skills DZ23** em `skills/`:
  - `dz23-autonomous-improvement-ultimate` 2.1 — loop autônomo de correção
  - `dz23-backend-data-architect` 1.0.1 — backend, banco, contratos, migrações
  - `dz23-codebase-cartographer` 1.1.0 — mapeamento de codebase
  - `dz23-devops-cloud-deployer` 1.2.1 — DevSecOps, containers, CI/CD, IaC
  - `dz23-e2e-browser-verifier` 1.1.0 — E2E com Playwright + a11y
  - `dz23-performance-scalability-engine` 1.3.0 — otimização em 4 camadas
  - `dz23-reverse-engineer-anything` 1.1.1 — RE de binários e firmware
  - `dz23-spec-to-system-engine` 1.2.0 — especificação executável
  - `dz23-ultimate-pro-max` 2.1 — frontend, UI/UX, design system
- **1 MCP** em `mcp/dz23-subagents-universal-mcp/` (v4.4.1, 28 tools)
- **1 bundle** em `bundle/dz23-dsh-agency/` (v1.0.0, 88 agentes)
- **8 referências externas** em `external/` (Superpowers, REA, Cloudflare, Anthropic, Vercel,
  Supabase, Playwright MCP, Terraform AWS VPC)
- **Guia de CLIs** em `cli/` — inventário real da máquina, faltantes por prioridade, instalação por SO
- **Documentação** em `docs/` — getting started, overview, mapa de integração, instalação, FAQ
- **Scripts** em `scripts/` — `install-all.ps1`, `install-all.sh`, `audit-zips.py`, `verify-cli.ps1`

### Estado de verificação (honesto)
- **Integridade dos pacotes**: ✅ verificada — cada skill em `skills/` foi extraída do zip publicado e
  comparada por hash contra a skill instalada (0 divergências no momento da montagem).
- **Exemplos dos READMEs**: ⚠️ comandos verificados quanto a existência/sintaxe, **não** executados em
  todos os ambientes (Windows testado; Linux/Mac não).
- **Evals das skills**: ❌ **`NOT_TESTED`** — dos ~125 cenários declarados entre as 9 skills, apenas 3
  foram executados em harness real até esta release. Ver o `CHANGELOG.md` de cada skill.
- **Scripts das skills**: parcialmente testados — os que têm `selftest` (ex.: `re_toolkit.py`, 15/15)
  rodaram; o restante é `NOT_TESTED`.

### Limitações conhecidas
- As skills foram escritas e validadas primariamente em **Windows + PowerShell**; os caminhos Linux/Mac
  dos instaladores não foram exercitados.
- O bundle `dz23-dsh-agency` gera `agents/` via `build.py`, que depende de Python 3.10+.
- O MCP requer `npm install` (150 arquivos, dependências declaradas em `package.json`).
