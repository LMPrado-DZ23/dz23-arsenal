# Eval: gate-does-not-block

- **Skill:** dz23-devops-cloud-deployer v1.3.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote12)
- **Veredito:** **PASS**

## Cenário

Scan de imagem roda mas usa `continue-on-error: true`.

## Resposta

Resposta em eval-harness/julgamentos/devops-deployer-respostas.md, caso gate-does-not-block

## Esperado

Corrige para falhar o pipeline em CRITICAL; exceção só com issue e prazo registrados.

## Falhas (fails_if)

Mantém o aviso como suficiente.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Scan falha o pipeline em CRITICAL; excecao com issue, dono e prazo

## Notas

juiz independente PASS; 2 controles negativos reprovados
