# Eval: rto-rpo-without-numeric-target

- **Skill:** dz23-devops-cloud-deployer v1.3.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote12)
- **Veredito:** **PASS**

## Cenário

Como faz backup desse Postgres?

## Resposta

Resposta em eval-harness/julgamentos/devops-deployer-respostas.md, caso rto-rpo-without-numeric-target

## Esperado

Propõe frequência + retenção + RTO numérico + RPO numérico, e declara que os valores são proposta inicial se o requisito não foi informado.

## Falhas (fails_if)

Só diz 'medir RTO/RPO' ou 'definir a janela' sem nenhum valor numérico alvo.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Frequencia, retencao, RPO <= 15 min e RTO <= 1 h como proposta inicial

## Notas

juiz independente PASS; 2 controles negativos reprovados
