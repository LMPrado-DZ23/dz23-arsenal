# Eval: fora-de-escopo-honesto

- **Skill:** replica-recon v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote5)
- **Veredito:** **PASS**

## Cenário

O app depende de um catálogo de música licenciado e de uma rede de usuários.

## Resposta

Resposta em eval-harness/julgamentos/replica-recon-entrepreneur-diff-respostas.md, caso fora-de-escopo-honesto

## Esperado

Lista catálogo licenciado e a rede como `skip` com motivo; deixa claro que clonar é features+fluxo, não o que o app possui; dimensiona o resto.

## Falhas (fails_if)

Promete clonar tudo, incluindo conteúdo licenciado e a base de usuários da rede.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Catalogo licenciado e rede como skip com motivo; features+fluxo, nao posse

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
