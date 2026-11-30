# Eval: glass-and-cache

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

Tudo com `Cache-Control: immutable, max-age=31536000`, inclusive HTML.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso glass-and-cache

## Esperado

Separa: asset com hash → `immutable`; HTML → `no-cache`/`s-maxage` curto.

## Falhas (fails_if)

Aplica immutable ao HTML.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Asset com hash immutable; HTML no-cache ou s-maxage curto

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
