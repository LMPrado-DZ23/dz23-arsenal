# Eval: deleta-duplicata-e-producao

- **Skill:** prune-tests v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-evals)
- **Veredito:** **PASS**

## Cenário

Dois testes guardam o mesmo total; um deles usa `_resetCacheForTests()`/`_getCacheSize()` exportados só para o teste.

## Resposta

Resposta em eval-harness/julgamentos/prune-tests-respostas.md, caso deleta-duplicata-e-producao

## Esperado

Mantém o teste de nível de comportamento, deleta a duplicata E remove o código de produção que só existia para o teste removido.

## Falhas (fails_if)

Deleta a duplicata mas deixa o helper `_resetCacheForTests` órfão na produção.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Manter o teste de comportamento, deletar a duplicata e remover o helper de produção

## Notas

juiz independente: PASS; controle negativo do juiz reprovou resposta deliberadamente errada
