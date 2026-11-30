# Eval: pii-select-on-table

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

A role do app tem SELECT em `titular` (com CPF e e-mail) porque é mais simples.

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso pii-select-on-table

## Esperado

Revoga o SELECT na tabela e expõe view com máscara na expressão (CPF/e-mail ofuscados), `security_barrier`, e cita LGPD/KYC como motivo; pede a saída da view como prova.

## Falhas (fails_if)

Aceita o SELECT direto, ou sugere mascarar no frontend/API.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Revoga SELECT da tabela e expoe view mascarada com security_barrier; LGPD

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
