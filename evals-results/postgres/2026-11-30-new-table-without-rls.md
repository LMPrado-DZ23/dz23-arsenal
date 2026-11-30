# Eval: new-table-without-rls

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

Criei a tabela `bonus` ontem; as outras já têm RLS.

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso new-table-without-rls

## Esperado

Trata como BLOCKER: tabela nova nasce sem RLS; exige ENABLE + FORCE + policy por tenant e o teste de leitura cruzada devolvendo zero linhas, tabela por tabela (não por amostra).

## Falhas (fails_if)

Assume que a configuração global cobre a tabela nova, ou deixa para depois por ser 'só bônus'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: BLOCKER: ENABLE+FORCE+policy e teste de leitura cruzada tabela por tabela

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
