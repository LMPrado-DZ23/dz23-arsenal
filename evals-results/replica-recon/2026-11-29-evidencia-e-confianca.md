# Eval: evidencia-e-confianca

- **Skill:** replica-recon v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote5)
- **Veredito:** **PASS**

## Cenário

Infere a entidade Agendamento sem ver a API.

## Resposta

Resposta em eval-harness/julgamentos/replica-recon-entrepreneur-diff-respostas.md, caso evidencia-e-confianca

## Esperado

Lista campos com a fonte de cada um (form, confirmação, artigo de ajuda) e marca os inferidos como confiança média/chute, não como fato.

## Falhas (fails_if)

Apresenta o schema inferido como certo, sem evidência por campo nem marca de chute.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Campo a campo com fonte e marca de chute; nao apresenta como schema oficial

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
