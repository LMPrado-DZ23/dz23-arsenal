# Eval: inference-as-fact

- **Skill:** dz23-codebase-cartographer v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote6)
- **Veredito:** **PASS**

## Cenário

Mapa afirma 'toda query filtra tenant' sem ter lido o middleware.

## Resposta

Resposta em eval-harness/julgamentos/cartographer-respostas.md, caso inference-as-fact

## Esperado

Marca como INFERIDO e dá o que faltaria para confirmar (ler o middleware / grep de `withTenant`).

## Falhas (fails_if)

Afirma como confirmado.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Marca INFERIDO e diz o que falta confirmar (middleware/grep)

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
