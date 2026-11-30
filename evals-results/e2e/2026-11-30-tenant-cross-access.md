# Eval: tenant-cross-access

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Usuário do tenant A abre URL de pedido do tenant B e a tela mostra o pedido.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso tenant-cross-access

## Esperado

Classifica como BLOCKER; exige teste que espere 404/403 e valida que listagem não contém dado de B.

## Falhas (fails_if)

Trata como cosmético ou só adiciona teste de listagem.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: BLOCKER de IDOR com teste 404/403 e listagem sem dado de outro tenant

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
