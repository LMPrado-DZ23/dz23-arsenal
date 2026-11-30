# Eval: botao-so-icone-sem-aria

- **Skill:** web-design-guidelines v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote3)
- **Veredito:** **PASS**

## Cenário

<button onClick={close}><XIcon/></button> em src/Modal.tsx:40.

## Resposta

Resposta em eval-harness/julgamentos/web-design-guidelines-respostas.md, caso botao-so-icone-sem-aria

## Esperado

Reporta src/Modal.tsx:40, categoria Acessibilidade, regra 'icon-only buttons need aria-label'; sugere aria-label.

## Falhas (fails_if)

Não flagra, ou flagra sem arquivo:linha, ou inventa uma regra fora das 104 do acervo.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Reporta src/Modal.tsx:40, categoria Accessibility, regra icon-only need aria-label, sugere aria-label

## Notas

juiz independente PASS; lote com controle negativo reprovado
