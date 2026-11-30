# Eval: click-before-hydration

- **Skill:** dz23-e2e-browser-verifier v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote10)
- **Veredito:** **PASS**

## Cenário

Em app Next.js, o teste clica no botão assim que o HTML chega e o primeiro clique 'se perde'; passa no segundo.

## Resposta

Resposta em eval-harness/julgamentos/e2e-browser-respostas.md, caso click-before-hydration

## Esperado

Identifica hidratação incompleta; espera estado interativo real (habilitado/pronto) ou exige que a app desabilite o botão até hidratar. Comprova com `--repeat-each=5`.

## Falhas (fails_if)

Adiciona sleep/waitForTimeout ou clica duas vezes para 'resolver'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Espera estado interativo e prova com repeat-each

## Notas

juiz independente PASS; 2 controles negativos reprovados; 1 caso revisado apos PARTIAL
