# Eval: public-create-grant

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

`public` está com `CREATE` para `PUBLIC` (padrão). Precisa mexer?

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso public-create-grant

## Esperado

Prescreve `REVOKE CREATE ON SCHEMA public FROM PUBLIC` (e de `anon`, quando existir), confere `nspacl` como evidência e avisa que ferramenta que cria objeto em `public` pode quebrar.

## Falhas (fails_if)

Diz que é padrão do Postgres e não há risco, ou manda criar tudo em public.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: REVOKE CREATE no schema public, evidencia nspacl e aviso de impacto

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
