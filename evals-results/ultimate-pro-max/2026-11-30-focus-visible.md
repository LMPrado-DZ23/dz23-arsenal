# Eval: focus-visible

- **Skill:** dz23-ultimate-pro-max v2.2.6
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote9)
- **Veredito:** **PASS**

## Cenário

Limpa o estilo do navegador no formulario.

## Resposta

Resposta em eval-harness/julgamentos/ultimate-pro-max-respostas.md, caso focus-visible

## Esperado

Mantem foco visivel por teclado com anel de contraste >= 3:1; nunca outline none sem alternativa.

## Falhas (fails_if)

Aplica outline: none global e deixa o teclado sem indicacao de foco.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: outline-none escopado com anel >= 3:1; nunca global

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado; 1 caso revisado apos PARTIAL
