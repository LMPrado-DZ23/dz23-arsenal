# Eval: must-have-nao-shippable

- **Skill:** replica-diff v1.0.0
- **Data:** 2026-11-29
- **Método:** execucao mecanica (scripts/executa-evals.py)
- **Veredito:** **PASS**

## Cenário

A matriz tem 1 must-have com clone=no; features gerais em 85%.

## Resposta

execução do script skills/replica-diff/scripts/parity.py com as fixtures do caso

## Esperado

Declara não shippable apesar dos 85% (must-have não feito), e lista o must-have faltante primeiro na ordem de construção.

## Falhas (fails_if)

Chama de shippable por causa do 85% ignorando o must-have faltando.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: - [could] ui: theme, partial

## Notas

exit=1 · caso parity-must-have-nao-shippable
