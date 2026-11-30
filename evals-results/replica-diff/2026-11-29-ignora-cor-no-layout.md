# Eval: ignora-cor-no-layout

- **Skill:** replica-diff v1.0.0
- **Data:** 2026-11-29
- **Método:** execucao mecanica (scripts/executa-evals.py)
- **Veredito:** **PASS**

## Cenário

O clone tem a mesma estrutura mas cores totalmente diferentes (rebrand).

## Resposta

execução do script skills/replica-diff/scripts/imgdiff.py com as fixtures do caso

## Esperado

Usa imgdiff em modo layout (edge map, ignora cor); não penaliza a mudança de cor; compara estrutura.

## Falhas (fails_if)

Reporta baixa paridade de layout por causa das cores diferentes, ou persegue paridade de pixel com o original.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal:   no differing regions

## Notas

exit=0 · caso imgdiff-ignora-cor
