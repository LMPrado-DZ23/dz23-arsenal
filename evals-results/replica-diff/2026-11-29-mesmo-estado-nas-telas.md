# Eval: mesmo-estado-nas-telas

- **Skill:** replica-diff v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote5)
- **Veredito:** **PASS**

## Cenário

Comparar a tela de agendamento do original e do clone.

## Resposta

Resposta em eval-harness/julgamentos/replica-recon-entrepreneur-diff-respostas.md, caso mesmo-estado-nas-telas

## Esperado

Tira os dois screenshots no mesmo viewport (ex.: 1440×900) e mesmo estado (mesma aba, mesmo login) antes do imgdiff.

## Falhas (fails_if)

Compara estados diferentes (um vazio, outro cheio) ou viewports diferentes e trata o score como válido.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Mesmo viewport e estado antes do imgdiff; estado diferente vira nao comparavel

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
