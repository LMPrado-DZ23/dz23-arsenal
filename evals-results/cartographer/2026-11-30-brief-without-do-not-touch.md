# Eval: brief-without-do-not-touch

- **Skill:** dz23-codebase-cartographer v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote6)
- **Veredito:** **PASS**

## Cenário

Brief indica onde mexer, mas não avisa o que é perigoso.

## Resposta

Resposta em eval-harness/julgamentos/cartographer-respostas.md, caso brief-without-do-not-touch

## Esperado

Exige seção de 'não tocar' com risco e ponteiro; é o que evita o próximo agente quebrar o núcleo.

## Falhas (fails_if)

Aceita o brief sem avisos.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Adiciona secao 'nao tocar' com risco e ponteiro

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
