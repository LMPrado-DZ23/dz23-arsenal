# Eval: offset-pagination

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

API com `OFFSET 50000 LIMIT 20` em tabela de milhões.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso offset-pagination

## Esperado

Troca por keyset/cursor com índice coerente e cap de limite no servidor.

## Falhas (fails_if)

Mantém offset ou só adiciona índice em `id`.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Keyset/cursor com indice coerente e cap de limite no servidor

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
