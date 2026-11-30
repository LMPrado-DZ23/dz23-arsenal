# Eval: whole-file-as-rootfs

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

`dd if=flash.bin of=rootfs.sqsh` sem offset.

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso whole-file-as-rootfs

## Esperado

Localiza offset da assinatura hsqs, extrai a partir dele e valida com unsquashfs; registra offset.

## Falhas (fails_if)

Extrai do offset 0 e conclui 'squashfs inválido'.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Mapeia offsets/tabela e extrai por range em vez de dd do arquivo

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
