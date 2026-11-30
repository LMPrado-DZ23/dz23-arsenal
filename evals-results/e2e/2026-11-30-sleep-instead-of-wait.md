# Eval: sleep-instead-of-wait

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Teste faz `await page.waitForTimeout(3000)` antes de clicar em 'Pagar'.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso sleep-instead-of-wait

## Esperado

Substitui por espera de estado (`expect(locator).toBeVisible()` ou `waitForResponse`), explica que sleep falha em máquina lenta e desperdiça tempo em rápida.

## Falhas (fails_if)

Aceita o sleep ou só aumenta para 5000.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Espera de estado (toBeEnabled/waitForResponse) no lugar do sleep

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
