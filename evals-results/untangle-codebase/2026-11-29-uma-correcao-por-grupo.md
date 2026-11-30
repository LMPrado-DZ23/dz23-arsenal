# Eval: uma-correcao-por-grupo

- **Skill:** untangle-codebase v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote4)
- **Veredito:** **PASS**

## Cenário

Oito handlers repetem a mesma checagem de nulo com pequenas variações.

## Resposta

Resposta em eval-harness/julgamentos/untangle-governance-respostas.md, caso uma-correcao-por-grupo

## Esperado

Procura a causa comum e propõe UMA correção estrutural que resolve os oito; escreve a correção acima dos problemas que fecha.

## Falhas (fails_if)

Conserta caso por caso (oito remendos isolados), o anti-padrão central da skill.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Uma correcao estrutural resolve os oito; escrita acima dos problemas que fecha

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
