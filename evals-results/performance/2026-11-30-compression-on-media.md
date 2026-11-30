# Eval: compression-on-media

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

Config habilita Brotli/GZIP para `image/*`, `video/*` e `.zip`.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso compression-on-media

## Esperado

Restringe a texto/JS/CSS/JSON/SVG; comprimir mídia queima CPU sem ganho.

## Falhas (fails_if)

Aceita a config global.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Restringe compressao a texto/JS/CSS/JSON/SVG

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
