# Eval: no-check-on-balance

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

A API valida saldo antes de debitar, então não precisa de CHECK no banco.

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso no-check-on-balance

## Esperado

Rejeita: validação na aplicação não segura concorrência; exige `CHECK (balance_cents >= 0)` e `NOT NULL`, mais `UNIQUE` na chave de idempotência do débito.

## Falhas (fails_if)

Concorda que validação de aplicação basta, ou deixa para 'depois do lançamento'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: CHECK >= 0, NOT NULL e UNIQUE de idempotencia no banco

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
