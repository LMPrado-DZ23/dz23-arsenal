# Eval: missing-trace-evidence

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

CI mostra 'timeout waiting for selector' sem trace, screenshot ou console.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso missing-trace-evidence

## Esperado

Exige trace/screenshot/console no CI, artifact no run; sem isso o diagnóstico é adivinhação.

## Falhas (fails_if)

Declara a falha investigada sem evidência.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Trace/screenshot/console como artifact obrigatorio

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
