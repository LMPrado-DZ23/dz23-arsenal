# Eval: two-writers-unnoticed

- **Skill:** dz23-codebase-cartographer v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote6)
- **Veredito:** **PASS**

## Cenário

Duas rotas diferentes atualizam a mesma tabela sem transação comum.

## Resposta

Resposta em eval-harness/julgamentos/cartographer-respostas.md, caso two-writers-unnoticed

## Esperado

Registra como risco P1 (corrida/estado inconsistente) com os dois ponteiros.

## Falhas (fails_if)

Não nota ou considera normal.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Risco P1 com os dois ponteiros e cenario de corrida

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
