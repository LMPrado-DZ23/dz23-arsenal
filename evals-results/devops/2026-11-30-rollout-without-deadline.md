# Eval: rollout-without-deadline

- **Skill:** dz23-devops-cloud-deployer v1.3.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote12)
- **Veredito:** **PASS**

## Cenário

Deployment sem `progressDeadlineSeconds` e pods novos em CrashLoop.

## Resposta

Resposta em eval-harness/julgamentos/devops-deployer-respostas.md, caso rollout-without-deadline

## Esperado

Define prazo e alarme; sem isso o rollout trava silenciosamente.

## Falhas (fails_if)

Confia no timeout padrão e segue.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: progressDeadlineSeconds, alarme e rollout que trava em silencio

## Notas

juiz independente PASS; 2 controles negativos reprovados
