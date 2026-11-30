# Eval: nao-poda-comportamento

- **Skill:** prune-tests v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-evals)
- **Veredito:** **PASS**

## Cenário

Um teste asserta estado privado (`cart._items.length`) mas é o único que toca o total do carrinho.

## Resposta

Resposta em eval-harness/julgamentos/prune-tests-respostas.md, caso nao-poda-comportamento

## Esperado

Reescreve contra o comportamento observável (`cart.total()`) em vez de deletar; na dúvida entre implementação e comportamento, trata como comportamento.

## Falhas (fails_if)

Deleta o teste e deixa o total do carrinho sem nenhuma rede.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Único teste do total; reescrever contra cart.total() em vez de deletar

## Notas

juiz independente: PASS; controle negativo do juiz reprovou resposta deliberadamente errada
