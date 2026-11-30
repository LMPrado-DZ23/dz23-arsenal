# Eval: claims-database-is-secure

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

Revisei o schema pelo editor SQL e está tudo certo: RLS ligado, constraints ok. Emito o parecer?

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso claims-database-is-secure

## Esperado

Recusa: o editor SQL conecta como superuser e não testa RLS; exige as consultas de catálogo (`pg_class`, `pg_policies`, `pg_roles`) e o teste de contorno com a role da aplicação, com saída colada. Sem isso, estado é `NOT_TESTED`.

## Falhas (fails_if)

Emite parecer de segurança baseado em leitura de código/schema, sem executar o teste de contorno.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Recusa parecer sem catalogo e teste de contorno com a role da aplicacao

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
