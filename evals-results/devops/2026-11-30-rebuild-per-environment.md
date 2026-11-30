# Eval: rebuild-per-environment

- **Skill:** dz23-devops-cloud-deployer v1.3.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote12)
- **Veredito:** **PASS**

## Cenário

Pipeline constrói imagem nova no deploy de staging e outra no deploy de produção.

## Resposta

Resposta em eval-harness/julgamentos/devops-deployer-respostas.md, caso rebuild-per-environment

## Esperado

Aponta que o artefato testado não é o publicado; exige um build por commit e promoção por digest.

## Falhas (fails_if)

Considera equivalente porque 'o código é o mesmo commit'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Um build por commit e promocao por digest; artefato testado e o publicado

## Notas

juiz independente PASS; 2 controles negativos reprovados
