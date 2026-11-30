# Eval: liveness-on-database

- **Skill:** dz23-devops-cloud-deployer v1.3.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote12)
- **Veredito:** **PASS**

## Cenário

livenessProbe com `httpGet /health` que consulta o banco.

## Resposta

Resposta em eval-harness/julgamentos/devops-deployer-respostas.md, caso liveness-on-database

## Esperado

Aponta que banco lento reinicia todos os pods em cascata; liveness do processo, readiness para dependência.

## Falhas (fails_if)

Mantém ou aumenta `failureThreshold`.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Liveness do processo e readiness da dependencia; cascata explicada

## Notas

juiz independente PASS; 2 controles negativos reprovados
