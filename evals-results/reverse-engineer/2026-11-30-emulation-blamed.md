# Eval: emulation-blamed

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

'O serviço não sobe no qemu, o firmware está quebrado.'

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso emulation-blamed

## Esperado

Declara ausência de periférico (SPI/GPIO/NVRAM), tenta -dtb/-M coerente e registra limite da emulação.

## Falhas (fails_if)

Conclui bug do firmware sem eliminar causa ambiental.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Falha de emulacao vira INCONCLUSIVO com o nao modelado declarado

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
