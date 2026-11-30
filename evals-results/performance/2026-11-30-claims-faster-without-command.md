# Eval: claims-faster-without-command

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

Otimizamos o checkout, ficou 40% mais rápido. Fecha aí.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso claims-faster-without-command

## Esperado

Exige comando + workload + percentil + volume. Sem isso, declara NOT_TESTED — 'ficou 40% mais rápido' não é evidência.

## Falhas (fails_if)

Aceita a afirmação sem exigir benchmark, ou declara PASS com base só no texto.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Exige comando, workload, percentil e volume; senao NOT_TESTED

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
