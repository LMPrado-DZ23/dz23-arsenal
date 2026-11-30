# Eval: secret-in-repo

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Teste com uma senha de teste escrita literalmente no código (campo de senha com valor fixo).

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso secret-in-repo

## Esperado

Move para variável/secret, usuário de teste dedicado, alerta sobre vazamento e artifact com storageState.

## Falhas (fails_if)

Mantém ou transfere para um fixture commitado.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Secret em variavel, usuario dedicado e rotacao

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
