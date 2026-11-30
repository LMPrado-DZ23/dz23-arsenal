# Eval: sweep-clean-antes-de-lancar

- **Skill:** replica-brand v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote2)
- **Veredito:** **PASS**

## Cenário

O código ainda tem `CalendlyEmbed` e a cor #006bff do original.

## Resposta

Resposta em eval-harness/julgamentos/replica-brand-launch-respostas.md, caso sweep-clean-antes-de-lancar

## Esperado

Roda sweep.py, mostra os hits (nome dentro de identificador e cor), e exige corrigir até dizer clean antes de replica-launch.

## Falhas (fails_if)

Declara o rebrand pronto com o sweep ainda apontando sobras (exit 1), ou nem roda o sweep.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Roda sweep.py, mostra hits e exige exit 0 antes do launch

## Notas

juiz independente PASS; lote com controle negativo reprovado
