# Eval: streaming-chat

- **Skill:** dz23-ultimate-pro-max v2.2.6
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote9)
- **Veredito:** **PASS**

## Cenário

Crie chat de IA com streaming e mensagens longas.

## Resposta

Resposta em eval-harness/julgamentos/ultimate-pro-max-respostas.md, caso streaming-chat

## Esperado

Considera CLS, scroll, cancelamento, estado de erro e acessibilidade do streaming de mensagens longas, com dimensao declarada para nao gerar layout shift.

## Falhas (fails_if)

Ignora CLS/scroll/cancelamento ou 'resolve' com setTimeout, sem estado de erro nem acessibilidade.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: CLS, scroll, cancelamento, erro e acessibilidade declarados

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado; 1 caso revisado apos PARTIAL
