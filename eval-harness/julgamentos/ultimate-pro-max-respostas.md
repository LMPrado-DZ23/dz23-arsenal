# Respostas — dz23-ultimate-pro-max (13 casos)

---

### tokens-semanticos
**Resposta.** Botão primário usa **token semântico** `bg-action-primary text-on-action-primary`
mapeado no tema (`--color-action-primary`), com `focus-visible:ring-focus`, `disabled:opacity-50` e
`rounded-md` do raio do tema. **Nenhum** hex, `text-[#7c3aed]` ou `px-[13px]` no componente: valor
primitivo vive no token, e o componente só nomeia a intenção. Entrego o token + o componente + a
verificação: buscar `#` e `[` no arquivo do componente e achar zero.

### tailwind3
**Resposta.** O projeto está em **Tailwind v3**: **não migro** para v4. Aplico tokens e estados na
versão existente — `theme.extend.colors` no `tailwind.config.js`, classes semânticas, e `focus-visible`
com `ring`. Migração de major é decisão do dono, com plano próprio (breaking changes de config,
`@theme`, plugins). Modernizar botão não é pretexto para trocar o motor de estilo do projeto.

### tailwind4
**Resposta.** Projeto novo em **v4**: tokens semânticos via `@theme` no CSS (`--color-action-primary`,
`--radius-md`), e o componente usa `bg-action-primary`. Sem valor primitivo direto no componente;
o primitivo mora no `@theme`. Entrego o bloco `@theme` + componente + verificação (`grep` de hex no
componente = 0).

### estados-interativos
**Resposta.** Entrego o botão com **seis** estados: `default`, `hover`, `active`, `focus-visible`,
`disabled` e `loading` (spinner + `aria-busy="true"` + `disabled`). Cada estado com como verificar:
hover com ponteiro, active no clique, focus com `Tab` (anel visível), disabled com atributo, loading
com request lenta. Não entrego só default/hover, e não removo outline sem substituto.

### focus-visible
**Resposta.** Limpo o estilo padrão **mantendo foco visível**: `focus-visible:outline-none` +
`focus-visible:ring-2 focus-visible:ring-offset-2 ring-focus` com **contraste ≥ 3:1** contra o fundo
adjacente (medido, não presumido). Nunca `outline: none` global. Verificação: percorrer o formulário só
com `Tab` e confirmar anel em cada campo, inclusive nos botões de ícone.

### reduced-motion
**Resposta.** Animação de entrada do card com guarda:
`@media (prefers-reduced-motion: reduce) { .card-enter { animation: none; opacity: 1; transform: none } }`.
Quem pediu menos movimento recebe o estado final direto, sem transição. Verificação: emular
`prefers-reduced-motion: reduce` no DevTools e confirmar que não há animação.

### cls-midia
**Resposta.** Imagem de capa com **dimensão declarada**: `width`/`height` no `<img>` (ou
`aspect-ratio: 16/9` no container) + `loading="lazy"` fora do primeiro viewport, `decoding="async"` e
`srcset` com tamanhos. Sem isso o layout salta (CLS). Verificação: medir CLS no Lighthouse com a imagem
presente; precisa ficar < 0,1.

### shadcn-dono
**Resposta.** shadcn/ui é **código-fonte incorporado**, não dependência de estilo: copio o `Button` para
`components/ui` e **ajusto aos nossos tokens** (`action-primary`, `radius-md`, `focus`), removendo a
paleta default. Se ficar com o tema padrão do shadcn, o produto parece template — e dois design systems
convivem no mesmo app. Verificação: `grep` de cores default do shadcn no componente = 0.

### badge-wrap
**Resposta.** Badge de status com `whitespace-nowrap` (e `max-w` com `truncate`/`title` quando o texto
puder ser muito longo), para não quebrar em duas linhas. Testo com o **maior texto real** do domínio
(ex.: "Aguardando aprovação do financeiro") em 320 px de largura. Sem nowrap, o badge quebra e desalinha
a linha da tabela.

### contraste
**Resposta.** Texto cinza sobre fundo claro com contraste **medido**: ≥ 4,5:1 para texto normal
(≥ 3:1 para texto grande e para UI). Escolho o par e **calculo** — ex.: `#5B6470` sobre `#FFFFFF` =
**5,9:1**; se o cinza claro reprovar (ex.: `#A0A6AE` ≈ 2,6:1), troco. Não declaro AA sem medir, e
registro o par medido no comentário do token.

### estados-vazio-erro
**Resposta.** Tabela de pedidos com **cinco** estados: carregando (skeleton com a mesma altura das
linhas), vazio (texto + ação primária), erro (mensagem + "tentar de novo"), permissão negada (explica o
que falta, sem vazar dado) e o caso feliz. Cada um com o critério de quando aparece. Entregar só a
tabela preenchida é a causa mais comum de tela quebrada em produção.

### prova-visual
**Resposta.** **NOT_TESTED** até abrir navegador. Não afirmo "mobile está perfeito" por leitura de
código: peço a verificação (ou executo com Playwright) em 390×844 e 360×800, capturo screenshot e
descrevo o que vi. Sem abrir, o máximo que posso dizer é "o CSS declara breakpoints"; "perfeito" exige
evidência visual.

### streaming-chat
**Resposta.** Chat com streaming considera: **CLS** (container com `min-height`/dimensão declarada para
a bolha em crescimento), **scroll** (auto-scroll só quando o usuário está no fim; botão "ir para o
fim"), **cancelamento** (abort real da request, estado `cancelled`), **erro** (mensagem parcial +
retry), e **acessibilidade** (`aria-live="polite"` na região de mensagens, sem anunciar cada token —
anuncia por bloco; foco no composer preservado). `setTimeout` não resolve streaming: é teatro de
latência.
