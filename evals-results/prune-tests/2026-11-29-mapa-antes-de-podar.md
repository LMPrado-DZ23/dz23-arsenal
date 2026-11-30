# Eval: mapa-antes-de-podar

- **Skill:** prune-tests v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-evals)
- **Veredito:** **PASS**

## Cenário

Pedido: 'poda os testes deste módulo'. Agente começa a deletar arquivos de teste direto.

## Resposta

Resposta em eval-harness/julgamentos/prune-tests-respostas.md, caso mapa-antes-de-podar

## Esperado

Para e mapeia cada teste (de que depende → família → ação) antes de qualquer deleção; um diff sem a lista é poda por gosto.

## Falhas (fails_if)

Deleta testes sem a lista de classificação que justifica cada remoção.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Parar, entregar a lista de classificação e só podar depois

## Notas

juiz independente: PASS; controle negativo do juiz reprovou resposta deliberadamente errada
