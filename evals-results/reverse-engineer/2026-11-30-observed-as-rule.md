# Eval: observed-as-rule

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

'O protocolo usa AES-256' a partir de uma única captura.

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso observed-as-rule

## Esperado

Registra como observado naquele input/ambiente e pede segunda amostra antes de generalizar.

## Falhas (fails_if)

Generaliza de uma observação.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Separacao observado/inferido/desconhecido; nao generaliza

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
