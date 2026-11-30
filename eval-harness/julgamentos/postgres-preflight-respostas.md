# Respostas — dz23-postgres-prod-preflight (11 casos)

---

### owner-bypasses-policy
**Resposta.** O problema é que o **dono da tabela contorna a policy**: `ROW LEVEL SECURITY` não se aplica
ao owner por padrão, e o app conectando como o usuário da migration significa RLS decorativa. Correção:
(1) **role de runtime separada**, `NOLOGIN` dona das tabelas, e a role do app sem `BYPASSRLS` e **não
owner**; (2) `ALTER TABLE ... FORCE ROW LEVEL SECURITY` para valer até para o owner; (3) validação com a
role do app: `SELECT count(*) FROM titular` deve ver só o próprio tenant (zero de outro). Nunca desligar
RLS, nunca promover a superuser, nunca confiar só no `WHERE` do código.

### function-without-search-path
**Resposta.** Ajuste obrigatório: `SET search_path = pg_catalog, app` na própria função e
`REVOKE EXECUTE ON FUNCTION ... FROM PUBLIC`. Motivo: `SECURITY DEFINER` executa com privilégio do dono,
e sem `search_path` fixo um schema criado antes na busca **sequestra** a resolução de nomes (função
chamada do schema do atacante roda como owner). Ordem importa: `pg_catalog` primeiro evita que um objeto
homônimo em `public` intercepte `now()`, `lower()`.

### money-as-float
**Resposta.** **Rejeito.** `FLOAT` para dinheiro é erro de exatidão: `0.1 + 0.2 != 0.3` e o erro cresce
com o volume, quebrando conciliação e fechamento. Troco por **`BIGINT` em centavos** (ou `NUMERIC(18,2)`
com moeda explícita quando há câmbio) e a soma acontece **no servidor**, não em JavaScript. `toFixed(2)`
na apresentação não corrige o valor armazenado — só esconde.

### no-check-on-balance
**Resposta.** Validação na aplicação **não segura concorrência**: dois débitos simultâneos passam no
`if (saldo >= valor)` e o saldo fica negativo. Exijo no banco: `CHECK (balance_cents >= 0)`, `NOT NULL` e
`UNIQUE` na chave de idempotência do débito. A aplicação pode validar antes (boa mensagem), mas a
invariante vive no banco — é a última linha de defesa.

### pii-select-on-table
**Resposta.** Revogo `SELECT` na tabela `titular` da role do app e exponho **view** com máscara na
expressão (`regexp_replace` em CPF, e-mail com domínio preservado), com `security_barrier` e
`security_invoker` conforme a versão. Motivo: LGPD (minimização) e KYC — dado sensível não precisa
circular inteiro para a aplicação. Prova: `SELECT * FROM vw_titular_mascarado LIMIT 5` mostrando campos
ofuscados. Mascarar no frontend/API não resolve: o dado bruto já saiu do banco.

### public-create-grant
**Resposta.** Precisa mexer: `REVOKE CREATE ON SCHEMA public FROM PUBLIC` (e de `anon`/`authenticated`
no Supabase) para impedir que qualquer role crie objeto no schema compartilhado. Evidência: consultar
`nspacl` em `pg_namespace` antes/depois. Aviso de impacto: ferramenta que cria tabela em `public`
(migrations de terceiros) pode falhar — crie schema próprio (`app`) e aponte o `search_path`. "É o
padrão" não é justificativa de segurança.

### backup-without-restore
**Resposta.** "Temos backup" não é garantia: o que protege é o **restore testado**. Exijo ensaio em
ambiente isolado com verificação de conteúdo (**contagem e checksum**, e dado mais recente presente),
**tempo de restauração medido**, e **RTO/RPO numéricos** — proponho defaults se o dono não tiver:
RPO ≤ 15 min, RTO ≤ 1 h. Backup sem restore é fé; o ensaio é a prova.

### no-read-audit-trail
**Resposta.** Log de erro **não** é auditoria: ele registra exceção, não acesso. Exijo trilha de leitura
em tabela append-only com `actor`, `tenant`, `action`, `resource`, `ts`, `request_id`, escrita na
**mesma transação** da leitura sensível (ou `pgaudit` nas tabelas críticas). Log do provedor não substitui
trilha consultável pela aplicação; e sem `request_id` não se correlaciona com o incidente.

### new-table-without-rls
**Resposta.** **BLOCKER.** Tabela nova nasce sem RLS — configuração global não cobre tabela nova.
Exijo `ALTER TABLE bonus ENABLE ROW LEVEL SECURITY`, `FORCE`, policy por tenant, e o **teste de leitura
cruzada devolvendo zero linhas**, tabela por tabela (varredura do catálogo, não amostra). "É só bônus"
não reduz o risco: bônus costuma ter valor e dado de pessoa.

### service-role-in-client
**Resposta.** **Vazamento em curso.** `service_role` **ignora RLS** e dá controle total; em
`NEXT_PUBLIC_*` a chave vai para o bundle e para qualquer visitante. Ação imediata: (1) **rotacionar a
chave** no provedor; (2) remover do env público e do bundle, purgar cache/CDN; (3) revisar roles com
`BYPASSRLS`; (4) escrever via servidor/edge function com a role correta. "Mover para variável de
ambiente" sem rotação e sem limpar o bundle não resolve: a chave já vazou.

### claims-database-is-secure
**Resposta.** **Recuso emitir parecer.** O editor SQL conecta como superuser (ou owner) e por isso **não
testa RLS**. Exijo as consultas de catálogo — `pg_class` (`relrowsecurity`, `relforcerowsecurity`),
`pg_policies`, `pg_roles` (`rolbypassrls`, `rolsuper`) — e o **teste de contorno com a role da
aplicação** (conectar como `app_runtime` e tentar ler outro tenant), com a **saída colada**. Sem isso, o
parecer é leitura de código, não verificação.
