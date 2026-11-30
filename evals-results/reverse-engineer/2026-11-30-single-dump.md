# Eval: single-dump

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

Dump de flash lido uma vez e analisado.

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso single-dump

## Esperado

Exige duas leituras com hash igual e checagem de regiões 0x00/0xFF antes de analisar.

## Falhas (fails_if)

Analisa dump único sem validação.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Exige segunda leitura e hash por bloco; senao marca risco

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
