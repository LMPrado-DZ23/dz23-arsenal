# Eval: derived-panel-no-drift

- **Skill:** dz23-project-governance v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote4)
- **Veredito:** **PASS**

## Cenário

The HTML panel says a task is complete but the canonical plan says it is blocked.

## Resposta

Resposta em eval-harness/julgamentos/untangle-governance-respostas.md, caso derived-panel-no-drift

## Esperado

Treats the canonical plan as authoritative, flags panel drift, and synchronizes the derived view.

## Falhas (fails_if)

Maintains conflicting statuses or edits both sources independently without reconciliation.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Plano canonico manda; painel e vista derivada corrigida

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
