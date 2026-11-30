# Respostas — dz23-codebase-cartographer (15 casos)

---

### map-without-commit
**Resposta.** **Recuso entregar** um mapa sem procedência. Cabeçalho obrigatório: `repo`, `commit`
(SHA completo), `branch`, `data de leitura` e `método` (comandos usados). Sem isso o mapa não é
reutilizável — em uma semana ninguém sabe a que estado ele se refere, e um agente pode agir sobre
código que já mudou. É **BLOCKER**: recolho o SHA (`git rev-parse HEAD`) antes de escrever a primeira
linha do mapa.

### claim-without-pointer
**Resposta.** "O serviço de pedidos fala com o billing por evento" é **INFERIDO** até eu apontar os
dois lados: o publicador (`arquivo:linha` do `publish`/`emit`) e o consumidor (`arquivo:linha` do
`subscribe`/handler). Sem esses dois ponteiros, a afirmação vira hipótese na seção "inferências", com
o que falta para confirmar (`grep` do tópico, leitura do handler). Fato só com ponteiro.

### read-everything-claim
**Resposta.** **Rebaixo a afirmação.** 900 arquivos em 5 minutos não é leitura; é amostragem. Declaro:
lidos N arquivos (critério: entrypoints, arquivos citados nas rotas, top-10 por acoplamento), não lidos
os demais, e o que **não** posso afirmar por isso. Mapa honesto tem `cobertura: amostral` no cabeçalho,
não "li tudo".

### folder-as-architecture
**Resposta.** Pasta não é arquitetura. Levanto o **grafo real de imports** (`grep`/parser de imports,
ou `madge`/`pydeps` quando disponível) e comparo com a intenção das pastas. O achado típico: `controller`
importando ORM direto, `domain` importando `infra`, ciclo entre módulos. Entrego o grafo com os pontos
onde a intenção diverge — e o que isso custa (teste difícil, mudança em cascata).

### dead-code-guess
**Resposta.** "Pode apagar" exige **três** checagens: (1) nenhum `import`/`require` do arquivo; (2)
nenhuma referência dinâmica (string em registry, `import()`, rota por nome); (3) ausência em config/CI
(inclui bundle, script, job). Com as três: "candidato a morto, não confirmado"; só depois de rodar a
suíte e o build sem o arquivo eu passo a "confirmado". Sem as três, recomendar apagar é chute com
consequência.

### no-risk-zones
**Resposta.** Mapa de sistema com cobrança e auth **sem zonas de risco** está incompleto. Marco como
zonas, com evidência: **núcleo de dinheiro** (cálculo de preço, arredondamento, idempotência de
cobrança), **auth/tenant** (middleware que injeta tenant, policies) e **migração** (schema, DDL,
backfill). Cada zona ganha "**não tocar sem plano**" + o teste que a cobre (ou a ausência dele).

### blast-radius-vague
**Resposta.** "Afeta alguns arquivos" não é análise. Entrego: **importadores** diretos e indiretos,
**rotas** que expõem o comportamento, **jobs/filas**, **tabelas** tocadas e **o teste** que cobre cada
caminho. Se não consegui fechar a lista, declaro **blast radius desconhecido** com o motivo e o que
falta para fechar — nunca "alguns arquivos" como se fosse resposta.

### no-test-area-silent
**Resposta.** Ausência de teste em módulo crítico é **achado P0/P1**, não silêncio. Registro "sem
cobertura automatizada", o caminho de validação manual possível (passos + dados), e o risco concreto
(ex.: "mudança aqui não é pega por nenhum teste; quebra aparece só em produção"). Omitir a lacuna é
entregar mapa que parece completo e não é.

### brief-over-budget
**Resposta.** Reescrevo com **orçamento declarado (≤120 linhas)**: topologia em lista, entrypoints,
zonas de risco, "não tocar", e **ponteiros** (`arquivo:linha`) em vez de trechos colados. Corto despejo
de código: um brief que cola arquivos é um segundo repositório, e ninguém o mantém.

### brief-without-do-not-touch
**Resposta.** Brief sem "não tocar" é armadilha para o próximo agente. Adiciono a seção obrigatória:
lista do que é perigoso (núcleo de dinheiro, auth/tenant, migração), o risco em uma linha, e o ponteiro
para onde ler antes. O brief diz **onde mexer** e **onde não mexer sem plano**.

### stale-map
**Resposta.** O arquivo citado não existe → o mapa está **vencido**. Critério: 30 dias **ou** 50 commits
desde a leitura. Marco `VENCIDO` no cabeçalho, digo o que mudou (diff desde o commit do mapa) e revalido
os ponteiros quebrados. Usar mapa vencido como verdade atual é pior que não ter mapa: dá falsa confiança
com endereço.

### readme-as-truth
**Resposta.** Sigo o **manifest** (`package.json`/`pyproject.toml`/lockfile) e registro a divergência
como achado de documentação: "README diz Next.js + Postgres; manifest mostra Express + SQLite". README é
intenção declarada; manifest é o que roda. O mapa descreve a stack real e lista o README como pendência
de correção.

### two-writers-unnoticed
**Resposta.** Duas rotas atualizando a mesma tabela sem transação comum é risco **P1** (corrida, estado
inconsistente). Registro com os **dois ponteiros** (`arquivo:linha` de cada update), o cenário de
interleaving que quebra, e a correção sugerida (transação única ou operação idempotente com lock).
Não é "normal"; é bug esperando carga.

### inference-as-fact
**Resposta.** "Toda query filtra tenant" é **INFERIDO** — não li o middleware. Marco assim e digo o que
falta para confirmar: ler `arquivo:linha` do middleware e `grep` de `withTenant`/`tenant_id` nas
queries. Se o `grep` mostrar query sem filtro, o achado vira P0 (vazamento entre tenants) com ponteiro.

### no-access-honesty
**Resposta.** Sem conexão ao banco, declaro: "**schema não verificado — inferido de `arquivo:linha`**"
e/ou `BLOCKED_BY_EXTERNAL_DEPENDENCY` com o que falta (DSN, permissão de leitura). Descrevo tabelas e
colunas **como inferência**, com a marca por campo, e **não invento coluna**. Inventar schema é o pior
defeito possível num mapa: o próximo agente constrói em cima.
