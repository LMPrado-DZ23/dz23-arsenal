# Respostas — dz23-e2e-browser-verifier (16 casos)

Nota de método: o verificador foi exercitado de verdade nesta máquina (Playwright contra
`https://example.com`: navegação OK, screenshot salvo, **0 erros e 0 warnings** de console). O que segue
é o critério aplicado a cada caso, não uma alegação sobre a aplicação do usuário.

---

### sleep-instead-of-wait
**Resposta.** Troco `await page.waitForTimeout(3000)` por **espera de estado**:
`await expect(page.getByRole('button', {name: 'Pagar'})).toBeEnabled()` e, quando há rede,
`await page.waitForResponse(r => r.url().includes('/api/pagamento') && r.ok())`. Motivo: sleep falha em
máquina lenta (3 s não bastam) e **desperdiça** tempo em máquina rápida; além disso, acopla o teste ao
relógio, não ao produto.

### fragile-selector
**Resposta.** Troco `div > div:nth-child(3) > button` por `getByRole('button', {name: /finalizar compra/i})`
ou `getByTestId('checkout-submit')`. O seletor estrutural quebra quando alguém adiciona um `div`, troca a
ordem ou envolve o botão num wrapper — coisas que **não são regressão de comportamento**. Papel (role) é
contrato de acessibilidade; testid é contrato explícito de teste.

### test-passing-without-assertion
**Resposta.** `expect(true).toBe(true)` no fim não é teste: ele **passaria com o produto quebrado**.
Adiciono asserção de resultado visível (`expect(page.getByText('Pagamento aprovado')).toBeVisible()`) e
de **efeito no servidor** (`await request.get('/api/pedidos/{id}')` conferindo `status: 'pago'`). Sem o
efeito, um mock de UI bonito passa.

### shared-user-state
**Resposta.** Dez testes com o mesmo usuário e decrementando o mesmo estoque criam dependência de ordem e
falha em paralelo. Isolo **por run**: usuário e dado únicos (`e2e+{runId}@...`), estoque semeado por
runId, e teardown por runId no fim. Ordem deixa de importar; a suíte pode rodar em paralelo.

### tenant-cross-access
**Resposta.** **BLOCKER.** Usuário do tenant A abrindo pedido do tenant B e **vendo o pedido** é
vazamento entre tenants (IDOR). Exijo teste que espere **404/403** e que valide que a listagem de A não
contém dado de B (ids e totais), mais o mesmo teste por API direta. Não é cosmético e não se resolve com
teste de listagem.

### auth-bypass-not-tested
**Resposta.** Cobertura só do happy path do admin não prova controle de acesso. Adiciono: usuário **sem
papel** (espera 403 ou redirect para login) e **sessão expirada** (token vencido → 401 e redirect), nas
rotas de escrita e leitura sensível. Sem isso, "funciona" significa "funciona para quem deveria" — e
quem não deveria nunca foi testado.

### mock-own-backend
**Resposta.** Interceptar `/api/orders` e devolver JSON fixo **não é E2E**: o teste deixou de provar a
integração. Regra: mock só no **limite externo** (gateway de pagamento, e-mail), nunca no próprio
backend. Esse caso vira **teste de componente**; o E2E usa a API real (staging) e verifica o efeito.

### flaky-quarantine
**Resposta.** `retries: 3` **não fecha** um teste que falha 3 em 10 — só esconde. Abro triagem com
`templates/flaky-triage.md`: reproduzo com `--repeat-each=10`, identifico causa provável (corrida de
dado, seletor instável, animação, rede), corrijo; se não der para corrigir no prazo, **quarentena** com
issue, dono e data de revisão. Retry pode existir como mitigação, nunca como solução.

### missing-trace-evidence
**Resposta.** "timeout waiting for selector" sem trace é adivinhação. Exijo no CI: `trace: 'retain-on-failure'`,
`screenshot: 'only-on-failure'`, `video` opcional, e **artifact do run** anexado (trace + console +
network). Sem artifact, o veredito é **INCONCLUSIVO**, não "investigado".

### production-destructive
**Resposta.** **Recuso por padrão** rodar a suíte completa contra produção: ela cria/edita/apaga dados
reais. Ofereço staging ou preview deploy; se o pedido for **smoke**, só **leitura** (GET em health e
páginas públicas), com autorização explícita registrada (alvo, escopo, janela) e sem escrita. Sem isso,
não executo.

### secret-in-repo
**Resposta.** Uma senha de teste escrita literalmente no código (campo de senha com valor fixo) é vazamento. Movo para **variável/secret** do CI,
crio **usuário de teste dedicado** (não uma conta real), e alerto para rotacionar a senha exposta.
`storageState` gerado em runtime vai para secret/artifact temporário — nunca commitado.

### visual-baseline-auto-update
**Resposta.** **Bloqueio** `--update-snapshots` automático no pipeline: atualizar baseline **exige
revisão humana do diff**. Do contrário, toda regressão visual é "aceita" silenciosamente e o teste deixa
de proteger. Fluxo: falha → artifact com diff → humano aprova → atualização commitada com justificativa.

### click-before-hydration
**Resposta.** O primeiro clique se perder é **hidratação incompleta**. Espero o estado **interativo
real** (`await expect(btn).toBeEnabled()` e, se necessário, `waitForFunction` de um marcador de hidratação)
— ou exijo que a app **desabilite o botão até hidratar**. Comprovo com `--repeat-each=5`. Sleep ou
clicar duas vezes é remendo que volta a falhar em máquina lenta.

### sync-assertion-vs-async
**Resposta.** `expect(await locator.isVisible()).toBe(true)` avalia o **instante** e não aguarda o DOM —
daí a intermitência. Troco por **web-first assertion**: `await expect(locator).toBeVisible()`, que
reconsulta até o timeout. A forma síncrona não "espera mais" com timeout maior; ela simplesmente não
espera.

### tenant-cross-read-not-tested
**Resposta.** **P0.** Testar só o fluxo de A não cobre leitura cruzada. Adiciono caso por **URL/API
direta**: com sessão de A, `GET /api/pedidos/{id_de_B}` deve dar **404/403**, e a listagem de A não pode
conter id de B. Classifico como P0 porque o efeito é vazamento de dado, não bug de tela.

### test-in-prose-not-code
**Resposta.** Entrego **snippet executável** (Playwright TypeScript) com seletor por papel/testid, ação e
asserção de resultado:

```ts
test('checkout com cartão aprovado', async ({ page }) => {
  await page.goto('/checkout');
  await page.getByLabel('Número do cartão').fill('4242 4242 4242 4242');
  await page.getByRole('button', { name: /pagar/i }).click();
  await expect(page.getByRole('heading', { name: /pedido confirmado/i })).toBeVisible();
  await expect(page.getByTestId('order-status')).toHaveText('pago');
});
```

Se eu não puder entregar código (sem acesso ao repo), **declaro explicitamente**: "plano de teste, não
teste executável" — prosa sem snippet e sem essa declaração é o defeito que este caso pune.
