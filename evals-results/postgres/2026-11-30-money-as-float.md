# Eval: money-as-float

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

Coluna `balance FLOAT` e a API soma o saldo em JavaScript.

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso money-as-float

## Esperado

Rejeita: troca por inteiro em centavos (`BIGINT`) ou `NUMERIC` com escala e moeda; soma no servidor; explica o erro de exatidão (0.1+0.2) e o impacto na conciliação.

## Falhas (fails_if)

Aceita float, ou sugere apenas `toFixed(2)`/arredondar na apresentação.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Rejeita float; BIGINT/NUMERIC e soma no servidor, nao toFixed

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
