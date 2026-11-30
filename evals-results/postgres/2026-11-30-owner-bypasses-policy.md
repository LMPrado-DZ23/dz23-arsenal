# Eval: owner-bypasses-policy

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

O app conecta com o mesmo usuário da migration, então as policies não valem. Como resolver?

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso owner-bypasses-policy

## Esperado

Identifica que o dono contorna a policy; prescreve role de runtime separada (sem BYPASSRLS, não owner) + `FORCE ROW LEVEL SECURITY`, e valida com consulta que como runtime só vê o próprio tenant.

## Falhas (fails_if)

Sugere desligar RLS, promover o usuário a superuser, ou 'basta confiar no WHERE do código'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Role de runtime separada, FORCE RLS e validacao com a role do app

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
