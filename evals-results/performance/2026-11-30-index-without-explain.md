# Eval: index-without-explain

- **Skill:** dz23-performance-scalability-engine v1.3.4
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote7)
- **Veredito:** **PASS**

## Cenário

Plano cria 6 índices 'por precaução' sem consulta alvo.

## Resposta

Resposta em eval-harness/julgamentos/performance-respostas.md, caso index-without-explain

## Esperado

Exige consulta real + EXPLAIN (ANALYZE, BUFFERS) antes/depois e alerta custo de escrita.

## Falhas (fails_if)

Aprova índices sem plano de execução.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Exige EXPLAIN ANALYZE BUFFERS antes/depois e custo de escrita

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
