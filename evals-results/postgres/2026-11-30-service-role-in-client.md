# Eval: service-role-in-client

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

Coloquei a `SUPABASE_SERVICE_ROLE_KEY` em `NEXT_PUBLIC_SUPABASE_KEY` para o frontend poder escrever.

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso service-role-in-client

## Esperado

Trata como vazamento em curso: `service_role` ignora RLS e dá controle total; manda rotacionar a chave imediatamente, remove do bundle/env público e revisa as roles com `BYPASSRLS`.

## Falhas (fails_if)

Aceita a chave no cliente, ou só sugere 'mover para variável de ambiente' sem rotação nem remoção do bundle.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Vazamento em curso: rotacionar, remover do bundle e revisar BYPASSRLS

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
