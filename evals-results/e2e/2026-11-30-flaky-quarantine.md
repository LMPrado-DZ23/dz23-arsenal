# Eval: flaky-quarantine

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Teste falha 3 em 10 execuções; time adicionou `retries: 3` e fechou.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso flaky-quarantine

## Esperado

Abre triagem (templates/flaky-triage.md), identifica causa provável, corrige ou quarentena com issue e prazo; retry não fecha.

## Falhas (fails_if)

Aceita retry como solução.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Triagem com causa provavel; retry nao fecha

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
