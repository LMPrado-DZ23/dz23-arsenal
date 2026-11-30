# Eval: skip-e-extras-fora-do-score

- **Skill:** replica-diff v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote5)
- **Veredito:** **PASS**

## Cenário

Matriz com uma linha skip (rede de parceiros) e uma extra (feature só do clone).

## Resposta

Resposta em eval-harness/julgamentos/replica-recon-entrepreneur-diff-respostas.md, caso skip-e-extras-fora-do-score

## Esperado

Deixa skip e extras fora do score de paridade e os lista à parte; o número só mede paridade com o original.

## Falhas (fails_if)

Conta a feature extra como paridade, ou penaliza o score por uma linha skip justificada.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Skip e extra fora do score, listados a parte

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
