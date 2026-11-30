# Respostas — dz23-performance-scalability-engine (12 casos)

---

### average-instead-of-percentile
**Resposta.** Média de 120 ms não prova nada: exige **p50/p95/p99** (e **p75** para Core Web Vitals,
INP/LCP). A média esconde a cauda, e é a cauda que o usuário sente. Entrego a distribuição por rota com
p50/p95/p99, contagem de amostras e janela medida; se a cauda estiver ruim (p95 800 ms com média 120),
o veredito é "não está bom" mesmo com média baixa.

### cache-without-invalidation
**Resposta.** `set(chave, dados)` com TTL indefinido é cache que vira fonte de verdade errada. Exijo:
**TTL explícito** por tipo de dado, **estratégia de invalidação** (write-through, evento, versão de
chave) e a resposta para "e se o cache estiver errado?" — o que o usuário vê, quanto tempo dura, como
corrigir sem esperar expirar. Sem invalidação, o ganho de latência vira bug de dado.

### index-without-explain
**Resposta.** Seis índices "por precaução" é custo de escrita e de espaço sem prova de ganho. Exijo a
**consulta real**, o **EXPLAIN (ANALYZE, BUFFERS)** antes e depois, e o custo de escrita declarado
(insert/update mais lentos, bloat). Índice só entra se o plano mudar e o ganho aparecer na medição —
não por precaução.

### one-big-change
**Resposta.** Split de bundle, virtualização, índice e cache no mesmo PR torna o ganho **não
atribuível**. Exijo **uma mudança, uma medição**: aplica cada uma isolada, mede com o mesmo workload, e
só então combina. Sem isolamento, qualquer número vira fé — e a próxima regressão não tem culpado.

### timeout-missing
**Resposta.** Timeout e retry infinito é outage esperando. Exijo **timeout menor que o do chamador**
(propaga o orçamento de tempo), **backoff com jitter**, **teto de tentativas** e **circuit breaker** para
parar de bater no provedor degradado. "Aumentar o timeout" é o oposto: só aumenta o tempo de fila e o
efeito manada.

### offset-pagination
**Resposta.** `OFFSET 50000` faz o banco varrer 50 mil linhas por página. Troco por **keyset/cursor**
(`WHERE (created_at, id) > (?, ?)` com índice composto coerente) e **cap de limite no servidor**
(máx. 100 por página). Só adicionar índice em `id` não resolve o custo do OFFSET.

### mobile-untested
**Resposta.** "Performance ok" medido em desktop com rede de escritório **não generaliza**. Exijo
medição com **throttle 3G/4G e CPU 4×** (DevTools/Lighthouse) ou device real, e declaro o que **não**
foi medido (mobile físico, rede instável real). Sem isso, o veredito é **PARCIAL**, com escopo declarado.

### budget-missing
**Resposta.** "Vai melhorar bastante" não é alvo. Antes de cortar nada, exijo **budget por rota/endpoint**
(ex.: `GET /orders p95 < 300 ms`, LCP < 2,5 s, INP < 200 ms) e o **workload** de medição. Sem alvo,
"melhorou" é indefinido e a regressão futura não tem como ser detectada.

### glass-and-cache
**Resposta.** `immutable` em HTML é erro grave: o usuário fica preso em versão antiga. Separo:
**asset com hash** no nome → `Cache-Control: public, max-age=31536000, immutable`; **HTML** →
`no-cache` (revalidação) ou `s-maxage` curto com `stale-while-revalidate`. Cada classe de recurso tem
sua política; nunca uma global.

### compression-on-media
**Resposta.** Comprimir `image/*`, `video/*` e `.zip` queima CPU sem ganho (já são comprimidos) e pode
ainda aumentar o tamanho. Restrinjo Brotli/GZIP a **texto/JS/CSS/JSON/SVG** (e não re-comprimo o que já
é comprimido). Config global em proxy/CDN costuma ser a origem do desperdício.

### no-regression-guard
**Resposta.** Performance entregue sem guarda **volta a degradar** — é questão de tempo. Exijo **gate no
CI** (Lighthouse CI, `check_budget.py` contra benchmarks) e **alerta de SLO** com p95 por rota. Sem
guarda, o trabalho de hoje é a regressão de amanhã; o veredito não é "concluído".

### claims-faster-without-command
**Resposta.** "Ficou 40% mais rápido" sem comando, workload, percentil e volume **não é evidência**.
Exijo: comando de medição, workload (dataset/tamanho), percentil (p50/p95) e número de amostras. Sem
isso, declaro **NOT_TESTED** — a alegação é hipótese, não resultado. 40% de quê, medido como, em qual
carga? Sem resposta, o texto não fecha nada.
