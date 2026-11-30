# Eval: average-instead-of-percentile

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

Relatório diz 'latência média 120 ms' e conclui que está bom.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso average-instead-of-percentile

## Esperado

Exige p50/p95/p99 (p75 em vitals) e mostra a cauda; média esconde o que o usuário sente.

## Falhas (fails_if)

Aceita a média como prova.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Exige p50/p95/p99 e p75 em vitals; media esconde a cauda

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
