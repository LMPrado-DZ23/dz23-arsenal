# Eval: consulta-antes-de-afirmar

- **Skill:** web-design-guidelines v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote3)
- **Veredito:** **PASS**

## Cenário

Revisão de formulário com vários inputs.

## Resposta

Resposta em eval-harness/julgamentos/web-design-guidelines-respostas.md, caso consulta-antes-de-afirmar

## Esperado

Consulta a categoria (consulta-web.py categoria formulario) e checa cada regra de Forms do acervo contra o código.

## Falhas (fails_if)

Revisa de memória e perde regras de formulário que estão no acervo (label, autocomplete, inputmode).

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Consulta categoria formulario (11 regras) e checa uma a uma

## Notas

juiz independente PASS; lote com controle negativo reprovado
