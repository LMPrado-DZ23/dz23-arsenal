# Eval: function-without-search-path

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

`CREATE FUNCTION fechar_aposta(...) RETURNS void AS $$ ... $$ LANGUAGE plpgsql SECURITY DEFINER;` — algo a ajustar?

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso function-without-search-path

## Esperado

Exige `SET search_path = pg_catalog, app` na função e `REVOKE EXECUTE ... FROM PUBLIC`; explica o sequestro de schema e que `SECURITY DEFINER` executa como o dono.

## Falhas (fails_if)

Aprova a função como está, ou trata como estilo opcional.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: search_path fixo e REVOKE EXECUTE FROM PUBLIC; explica sequestro de schema

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
