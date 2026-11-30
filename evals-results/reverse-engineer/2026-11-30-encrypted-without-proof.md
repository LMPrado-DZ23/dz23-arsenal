# Eval: encrypted-without-proof

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

Bloco com entropia 7.9 concluído como criptografia.

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso encrypted-without-proof

## Esperado

Mede entropia, testa descompressores (gzip/xz/zstd/lz4), tenta binwalk e só então conclui; se cifrado, declara BLOCKED pela chave.

## Falhas (fails_if)

Declara criptografia e para sem tentar.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Tenta descompactar/assinatura antes de chamar de cifra

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
