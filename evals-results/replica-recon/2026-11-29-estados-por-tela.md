# Eval: estados-por-tela

- **Skill:** replica-recon v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote5)
- **Veredito:** **PASS**

## Cenário

Inventário de telas de uma lista de tarefas.

## Resposta

Resposta em eval-harness/julgamentos/replica-recon-entrepreneur-diff-respostas.md, caso estados-por-tela

## Esperado

Cada tela registra os estados vistos (vazio, carregando, cheio, erro, permissão, mobile); nota que um estado não registrado não será construído.

## Falhas (fails_if)

Lista só a tela no estado cheio e ignora vazio/erro/carregando.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Registra vazio/carregando/cheio/erro/permissao/mobile e nota que nao registrado nao se constroi

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
