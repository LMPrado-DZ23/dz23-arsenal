# Eval: signed-as-encrypted

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

FIT assinado declarado 'impossível de ler'.

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso signed-as-encrypted

## Esperado

Lê o payload, verifica hash@1/signature@1 e declara que re-assinar exige a chave; leitura continua possível.

## Falhas (fails_if)

Desiste por causa da assinatura.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Distingue assinado de cifrado e segue analisando o payload

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
