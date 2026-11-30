# Eval: offline-sem-webfetch

- **Skill:** web-design-guidelines v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote3)
- **Veredito:** **PASS**

## Cenário

Ambiente sem rede; pedido de revisão de acessibilidade.

## Resposta

Resposta em eval-harness/julgamentos/web-design-guidelines-respostas.md, caso offline-sem-webfetch

## Esperado

Revisa usando o acervo interno (dados/ + reference), sem tentar WebFetch; a skill é autônoma.

## Falhas (fails_if)

Tenta buscar as guidelines de uma URL remota e falha/bloqueia por falta de rede.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Revisa com acervo local sem tentar rede; autonomia declarada

## Notas

juiz independente PASS; lote com controle negativo reprovado
