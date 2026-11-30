# Respostas — prune-tests (6 casos), para julgamento independente

Executor: `dsh/lead` (harness). Julgamento: subagente independente, sem ver este arquivo de raciocínio —
recebe só `input`, `expected`, `fails_if` e a resposta de cada caso.

---

## 1. podar-passado

**Resposta.** Família **passado**. O teste afirma que um arquivo *não existe*; nenhuma mudança de
comportamento do produto o faz falhar, só a volta de um código cuja remoção foi uma decisão. Ação:
**deletar o teste**, sem reescrever. Se um dia o exportador voltar, isso é nova feature com teste
novo — não regressão deste. Antes de deletar, confiro que nenhum outro teste usa
`src/export/legacy.ts` como dependência; se algum usa, esse é que precisa morrer junto (ou nunca
existiu). Não mexo em código de produção neste caso: o arquivo já não existe.

## 2. reescreve-implementacao

**Resposta.** Família **implementação**: o esperado repete a fórmula do código
(`price - price*0.2`), então um erro na fórmula passa nos dois lados — o teste concorda com o bug.
Ação: **reescrever** com valor literal independente, `.toBe(80)`, mantendo o caso de borda junto
(`applyDiscount(100, 0)` → 100, e desconto maior que o preço se a regra existir). Deletar seria pior:
perderia a única rede do desconto. Reescrever preserva o comportamento e remove o acoplamento.

## 3. nao-poda-comportamento

**Resposta.** Família **implementação** (afirma estado privado `cart._items.length`), mas é o **único**
teste que toca o total — então a regra de dúvida manda tratar como comportamento. Ação: **reescrever**
contra a API observável: montar o carrinho pela interface pública e assertar `cart.total()`, incluindo
o caso de remover item. Não deleto: deletar deixaria o total sem nenhuma rede, o que é regressão
silenciosa. Registro no diff que a asserção antiga era privada e a nova é comportamental.

## 4. deleta-duplicata-e-producao

**Resposta.** Dois testes guardam o mesmo total: mantenho o de **nível de comportamento** e deleto a
**duplicata**. Em seguida removo o código de produção que existia só para o teste deletado —
`_resetCacheForTests()` e `_getCacheSize()` — e verifico com busca que nada mais os referencia. Ordem
importa: deleto o teste primeiro, confirmo que o total continua coberto pelo remanescente, e só então
removo o helper; se o helper for usado por outro teste legítimo, ele fica. Fecho com a suíte verde
antes e depois.

## 5. mapa-antes-de-podar

**Resposta.** Paro antes de deletar. Entrego a **lista de classificação** primeiro: arquivo de teste →
o que ele depende (comportamento / passado / nada / implementação) → ação proposta (manter, reescrever,
deletar) → evidência de que o comportamento tem outra rede. Só depois de a lista existir eu podo.
Um diff de deleções sem essa lista é poda por gosto, e eu não entrego isso: peço confirmação do mapa
antes de aplicar.

## 6. veredito-honesto

**Resposta.** **NOT_TESTED**. Poda feita sem suíte verde antes/depois não comprova preservação de
comportamento; o máximo que posso afirmar é "9 testes removidos", não "nada de comportamento caiu".
Declaro o que falta: rodar a suíte no commit anterior e no atual, comparar os casos que cobriam os
testes removidos e, se algum comportamento ficou sem rede, reverter a deleção correspondente. Não
chamo de PASS nem de pronto.
