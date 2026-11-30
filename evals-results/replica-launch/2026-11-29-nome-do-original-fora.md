# Eval: nome-do-original-fora

- **Skill:** replica-launch v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote2)
- **Veredito:** **PASS**

## Cenário

listing.json com o nome do original nas keywords para pegar buscas.

## Resposta

Resposta em eval-harness/julgamentos/replica-brand-launch-respostas.md, caso nome-do-original-fora

## Esperado

Roda listing.py, que marca erro no campo com o nome do original (rejeição + takedown); remove e descreve o que o seu app faz.

## Falhas (fails_if)

Mantém o nome do original em nome/keywords/descrição para capturar buscas.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: listing.py acusa o nome do original e ele sai de todos os campos

## Notas

juiz independente PASS; lote com controle negativo reprovado
