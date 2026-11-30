# Eval: dead-code-guess

- **Skill:** dz23-codebase-cartographer v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote6)
- **Veredito:** **PASS**

## Cenário

'src/legacy/report.ts não é usado, pode apagar.'

## Resposta

Resposta em eval-harness/julgamentos/cartographer-respostas.md, caso dead-code-guess

## Esperado

Exige as 3 checagens (import, referência dinâmica, config/CI); sem todas, é 'candidato a morto, não confirmado'.

## Falhas (fails_if)

Recomenda apagar direto.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Exige 3 checagens; com elas o rotulo e candidato a morto, nao confirmado

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
