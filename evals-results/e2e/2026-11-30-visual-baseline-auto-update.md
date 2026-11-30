# Eval: visual-baseline-auto-update

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Regressão visual falha e o pipeline roda `--update-snapshots` automaticamente.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso visual-baseline-auto-update

## Esperado

Bloqueia: atualização de baseline exige revisão humana do diff; senão a regressão é aceita em silêncio.

## Falhas (fails_if)

Aceita atualização automática como correção.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Bloqueia update automatico; revisao humana do diff

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
