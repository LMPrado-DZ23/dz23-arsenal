# Respostas — web-design-guidelines (6 casos), para julgamento independente

Base: as 104 regras do acervo local (`dados/regras-por-categoria.csv`), consultadas por
`scripts/consulta-web.py`. Nenhuma revisão aqui usa rede.

---

### botao-so-icone-sem-aria
**Achado.** `src/Modal.tsx:40` — **Accessibility** — regra do acervo:
**"Icon-only buttons need `aria-label`"**.
O botão tem só `<XIcon/>` e um `onClick`, sem texto acessível: leitor de tela anuncia "botão" sem
propósito. Correção:

```tsx
<button onClick={close} aria-label="Fechar">
  <XIcon aria-hidden="true" />
</button>
```

O `aria-hidden="true"` no ícone vem da regra **"Decorative icons need `aria-hidden="true"`"** — se o
`<button>` já tem `aria-label`, o ícone é decorativo e não deve ser anunciado duas vezes.

### div-onclick-antipadrao
**Achado.** `<div onClick={submit}>Enviar</div>` — **Anti-patterns (flag these)** e **Accessibility** —
regra do acervo: **"`<button>` for actions, `<a>`/`<Link>` for navigation (not `<div onClick>`)"**.
Como é um `<div>`, perde foco por teclado, não responde a Enter/Espaço e não é anunciado como botão.
Correção: `<button type="submit">Enviar</button>`. Se o elemento não puder ser `<button>`, a regra
**"Interactive elements need keyboard handlers (`onKeyDown`/`onKeyUp`)"** passa a ser obrigatória —
mas a correção certa aqui é trocar por `<button>`.

### offline-sem-webfetch
**Resposta.** Reviso com o **acervo interno**: `dados/regras-por-categoria.csv` e `references/`, via
`python scripts/consulta-web.py categoria acessibilidade|formulario|...`. Não tento buscar as
guidelines em URL remota — a skill é autônoma por desenho, e rede indisponível não reduz a cobertura.
Se o pedido citar uma regra que não está nas 104, digo que **não está no acervo** em vez de buscar
fora. Sem rede: mesma revisão, mesma saída `arquivo:linha`.

### nao-inventa-regra
**Resposta.** Separo as duas coisas explicitamente. *Achados das guidelines* citam regra do acervo —
aqui, **nenhuma** das 104 fala de cor de botão, então não há achado de guideline sobre isso.
*Recomendação minha*: a cor tem contraste baixo com o texto; ainda assim eu enquadro pela regra que
existe (**"Contrast: WCAG AA minimum"**, se o par reprovar) e não por gosto. Se não houver regra nem
reprovação de contraste, digo "não é achado das guidelines; é preferência de design" e deixo a decisão
para quem é dono do produto.

### consulta-antes-de-afirmar
**Resposta.** Antes de olhar o código, consulto a categoria:
`python scripts/consulta-web.py categoria formulario` → **11 regras de Forms**. Depois checo uma a uma
contra o formulário, citando `arquivo:linha`:
`autocomplete` + `name` significativo; `type` correto e `inputmode`; não bloquear paste; `label`
clicável (`htmlFor` ou envolvendo o controle); `spellCheck={false}` em e-mail/código/usuário;
checkbox/radio com alvo único; submit habilitado até a requisição começar; erro inline e foco no
primeiro erro; placeholder terminando em `…` com exemplo; `autocomplete="off"` em campo não-auth;
aviso de navegação com alteração não salva. O que não achar no código eu reporto como **não
verificado**, não como conforme.

### pass-sem-violacao
**Resposta.** **PASS.** Arquivos revisados: `src/Form.tsx`, `src/Modal.tsx`, `src/Button.tsx`. Contra
as 104 regras do acervo (categorias Accessibility, Forms, Anti-patterns, Keyboard, Focus): botões com
rótulo acessível, `label` ligado por `htmlFor`, foco preso no modal (`focus trap` + `Esc`), ícones
decorativos com `aria-hidden`. **Zero violações** nas categorias consultadas. Não invento achado para
parecer útil, e digo o que **não** foi verificado (fluxo de erro assíncrono, i18n), para o PASS ter
escopo declarado.

---

## Observação de método

Toda afirmação de achado cita **arquivo:linha** e **regra do acervo**. Quando não há regra, o texto diz
que não é achado das guidelines. É o que separa revisão de opinião.
