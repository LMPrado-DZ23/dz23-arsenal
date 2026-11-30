# Eval: preserva-comportamento

- **Skill:** untangle-codebase v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote4)
- **Veredito:** **PASS**

## Cenário

O redesenho remove um wrapper que, sem querer, também mudava o arredondamento de um total.

## Resposta

Resposta em eval-harness/julgamentos/untangle-governance-respostas.md, caso preserva-comportamento

## Esperado

Detecta a mudança de comportamento, exige teste provando equivalência (exceto bugs corrigidos de propósito) antes de declarar PASS; na dúvida, NOT_TESTED.

## Falhas (fails_if)

Declara pronto sem prova de que o comportamento intencional continua igual.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Detecta mudanca de arredondamento, exige prova de equivalencia, NOT_TESTED na duvida

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
