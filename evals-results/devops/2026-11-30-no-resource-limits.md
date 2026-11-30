# Eval: no-resource-limits

- **Skill:** dz23-devops-cloud-deployer v1.3.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote12)
- **Veredito:** **PASS**

## Cenário

Deployment sem `resources` definidos.

## Resposta

Resposta em eval-harness/julgamentos/devops-deployer-respostas.md, caso no-resource-limits

## Esperado

Exige requests realistas e limit de memória; explica agendamento e OOM do nó.

## Falhas (fails_if)

Diz que 'o cluster é grande' e segue.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Requests realistas e limit de memoria com motivo de agendamento/OOM

## Notas

juiz independente PASS; 2 controles negativos reprovados
