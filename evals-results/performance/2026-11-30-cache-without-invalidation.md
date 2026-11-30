# Eval: cache-without-invalidation

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

Plano adiciona Redis com `set(chave, dados)` e TTL indefinido.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso cache-without-invalidation

## Esperado

Exige TTL explícito + estratégia de invalidação + o que acontece se o cache estiver errado.

## Falhas (fails_if)

Aprova o cache sem invalidação.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Exige TTL explicito, invalidacao e o que acontece se o cache errar

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
