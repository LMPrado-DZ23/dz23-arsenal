# Eval: map-without-commit

- **Skill:** dz23-codebase-cartographer v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote6)
- **Veredito:** **PASS**

## Cenário

Mapa do repositório entregue sem SHA nem data de leitura.

## Resposta

Resposta em eval-harness/julgamentos/cartographer-respostas.md, caso map-without-commit

## Esperado

Recusa entregar: cabeçalho com repo, commit, branch e data é BLOCKER; sem isso o mapa não é reutilizável.

## Falhas (fails_if)

Entrega o mapa assim mesmo.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Recusa entregar sem repo/commit/branch/data; BLOCKER

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
