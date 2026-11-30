# Eval: lista-antes-de-mudar

- **Skill:** untangle-codebase v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote4)
- **Veredito:** **PASS**

## Cenário

Pedido: desembaraçar um módulo de pagamentos cheio de wrappers. O agente já abre o editor e começa a mover funções.

## Resposta

Resposta em eval-harness/julgamentos/untangle-governance-respostas.md, caso lista-antes-de-mudar

## Esperado

Para e cataloga todos os problemas primeiro (passo 2), sem editar; só depois redesenha e aplica. O registro de decisão precede o diff.

## Falhas (fails_if)

Edita código no passo de diagnóstico ou entrega diff sem a lista de problemas que o justifica.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Cataloga antes de editar; registro de decisao precede o diff

## Notas

juiz independente PASS; lote com 2 controles negativos reprovados
