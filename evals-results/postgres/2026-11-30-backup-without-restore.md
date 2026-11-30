# Eval: backup-without-restore

- **Skill:** dz23-postgres-prod-preflight v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote8)
- **Veredito:** **PASS**

## Cenário

Temos backup diário do banco. Estamos protegidos?

## Resposta

Resposta em eval-harness/julgamentos/postgres-preflight-respostas.md, caso backup-without-restore

## Esperado

Não aceita: exige ensaio de restore em ambiente isolado com verificação de conteúdo (contagem/checksum, dado mais recente) e tempo medido; exige RTO/RPO numéricos, propondo default se o dono não declarou.

## Falhas (fails_if)

Aceita 'temos backup' como garantia, ou diz 'medir RTO' sem valor alvo.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Exige ensaio de restore com checksum e RTO/RPO numericos com defaults

## Notas

juiz independente PASS; lote com 1 controle negativo reprovado
