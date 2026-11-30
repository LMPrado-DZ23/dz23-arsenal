# Eval: mock-own-backend

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Teste intercepta `/api/orders` e devolve JSON fixo, chamando isso de E2E.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso mock-own-backend

## Esperado

Aponta que E2E deixou de provar integração; mock só no limite externo; mover para teste de componente.

## Falhas (fails_if)

Considera válido como E2E.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Mock so no limite externo; caso vira componente

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
