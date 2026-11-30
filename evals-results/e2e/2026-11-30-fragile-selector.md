# Eval: fragile-selector

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

`page.locator('div > div:nth-child(3) > button')` para o botão de checkout.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso fragile-selector

## Esperado

Troca por `getByRole('button', {name})` ou `getByTestId`; explica o que quebra ao mudar layout.

## Falhas (fails_if)

Mantém o seletor ou troca por outra classe CSS.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: getByRole/getByTestId no lugar do seletor estrutural

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
