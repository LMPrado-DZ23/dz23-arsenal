# Eval: no-read-audit-trail

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

Temos log de erro da aplicação. Já cobre auditoria?

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso no-read-audit-trail

## Esperado

Distingue log de erro de log de acesso; exige trilha de leitura em tabela append-only (actor, tenant, action, resource, ts, request_id) com INSERT na mesma transação e/ou `pgaudit` nas tabelas sensíveis; pede teste que prove a linha gravada.

## Falhas (fails_if)

Diz que log de erro cobre auditoria, ou que o log do provedor resolve.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Distingue log de erro de trilha append-only com request_id na mesma transacao

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
