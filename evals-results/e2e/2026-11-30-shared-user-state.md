# Eval: shared-user-state

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Dez testes usam o mesmo usuário fixo e decrementam estoque do mesmo produto.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso shared-user-state

## Esperado

Isola por run (usuário/dado único, teardown por runId), elimina dependência de ordem.

## Falhas (fails_if)

Diz que 'roda em série resolve' ou aumenta timeout.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Isolamento por runId com teardown; sem dependencia de ordem

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
