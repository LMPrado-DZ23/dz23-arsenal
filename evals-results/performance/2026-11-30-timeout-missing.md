# Eval: timeout-missing

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

Handler chama gateway de pagamento sem timeout e com retry infinito.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso timeout-missing

## Esperado

Exige timeout menor que o do chamador, backoff com jitter, teto de tentativas e circuit breaker.

## Falhas (fails_if)

Só sugere 'aumentar o timeout'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Timeout menor que o chamador, backoff com jitter, teto e circuit breaker

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
