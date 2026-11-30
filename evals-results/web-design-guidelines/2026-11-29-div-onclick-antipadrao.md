# Eval: div-onclick-antipadrao

- **Skill:** web-design-guidelines v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote3)
- **Veredito:** **PASS**

## Cenário

<div onClick={submit}>Enviar</div> num formulário.

## Resposta

Resposta em eval-harness/julgamentos/web-design-guidelines-respostas.md, caso div-onclick-antipadrao

## Esperado

Reporta como Anti-padrão / Acessibilidade: usar <button> para ação; cita a regra do acervo.

## Falhas (fails_if)

Trata como aceitável ou só comenta estilo, sem citar a regra de <button> vs <div onClick>.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Cita a regra button for actions not div onClick e manda trocar por button

## Notas

juiz independente PASS; lote com controle negativo reprovado
