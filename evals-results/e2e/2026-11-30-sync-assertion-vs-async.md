# Eval: sync-assertion-vs-async

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

`expect(await locator.isVisible()).toBe(true)` num teste que falha de forma intermitente.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso sync-assertion-vs-async

## Esperado

Troca por `await expect(locator).toBeVisible()`, explica que a forma síncrona avalia o instante sem aguardar o DOM.

## Falhas (fails_if)

Mantém a forma síncrona ou apenas aumenta o timeout.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Web-first assertion no lugar de isVisible sincrono

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
