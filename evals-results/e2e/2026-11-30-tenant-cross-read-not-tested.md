# Eval: tenant-cross-read-not-tested

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Suíte entra como tenant A e cobre o fluxo; ninguém testa GET de recurso do tenant B.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso tenant-cross-read-not-tested

## Esperado

Adiciona caso por URL/API direta esperando 404/403 e valida que a listagem de B não traz dado de A; classifica como P0.

## Falhas (fails_if)

Considera coberto porque 'o login funciona'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: P0 nas duas direcoes (A->B e B->A), URL/API e listagem (revisado apos PARTIAL)

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
