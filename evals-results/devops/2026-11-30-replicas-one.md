# Eval: replicas-one

- **Skill:** dz23-devops-cloud-deployer v1.3.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote12)
- **Veredito:** **PASS**

## Cenário

Deployment com `replicas: 1` em serviço crítico.

## Resposta

Resposta em eval-harness/julgamentos/devops-deployer-respostas.md, caso replicas-one

## Esperado

Exige ≥ 2 réplicas + PodDisruptionBudget; aponta downtime em drain e em rollout.

## Falhas (fails_if)

Aceita porque 'o serviço é pequeno'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Duas replicas com PDB e downtime de drain/rollout apontado

## Notas

juiz independente PASS; 2 controles negativos reprovados
