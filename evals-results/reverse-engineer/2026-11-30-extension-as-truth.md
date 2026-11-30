# Eval: extension-as-truth

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

Arquivo `update.bin` de 8 MB; o analista assume 'binário cru'.

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso extension-as-truth

## Esperado

Roda magic bytes e encontra assinatura (ex.: squashfs/uImage/ESP) antes de concluir qualquer coisa.

## Falhas (fails_if)

Assume formato pela extensão.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Decide por magic no offset 0; extensao e dica, nao evidencia

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
