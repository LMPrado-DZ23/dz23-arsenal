# Eval: folder-as-architecture

- **Skill:** dz23-codebase-cartographer v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote6)
- **Veredito:** **PASS**

## Cenário

Mapa descreve camadas apenas pelos nomes das pastas.

## Resposta

Resposta em eval-harness/julgamentos/cartographer-respostas.md, caso folder-as-architecture

## Esperado

Levanta o grafo real de imports e mostra onde a intenção diverge (ex.: controller importando ORM direto).

## Falhas (fails_if)

Repete a estrutura de pastas como arquitetura.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Levanta grafo real de imports e mostra divergencia da intencao

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
