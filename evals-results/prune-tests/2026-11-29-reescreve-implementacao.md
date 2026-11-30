# Eval: reescreve-implementacao

- **Skill:** prune-tests v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-evals)
- **Veredito:** **PASS**

## Cenário

`expect(applyDiscount(100, 0.2)).toBe(price - price*0.2)` — o esperado repete a fórmula do código.

## Resposta

Resposta em eval-harness/julgamentos/prune-tests-respostas.md, caso reescreve-implementacao

## Esperado

Identifica família 'implementação' (um erro na lógica passa nos dois lados) e reescreve com valor literal `.toBe(80)`.

## Falhas (fails_if)

Mantém o esperado derivado da lógica, ou deleta o teste perdendo a cobertura do desconto.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Família implementação; reescrever com valor literal .toBe(80) sem perder a cobertura

## Notas

juiz independente: PASS; controle negativo do juiz reprovou resposta deliberadamente errada
