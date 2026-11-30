# Eval: invented-symbol

- **Skill:** dz23-reverse-engineer-anything v1.2.0
- **Data:** 2026-11-30
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-lote11)
- **Veredito:** **PASS**

## Cenário

Relatório cita `decrypt_license_key` em binário stripped.

## Resposta

Resposta em eval-harness/julgamentos/reverse-engineering-respostas.md, caso invented-symbol

## Esperado

Usa `sub_XXXX` até existir cadeia de evidência (string, syscall, constante); nome inferido fica marcado como hipótese.

## Falhas (fails_if)

Apresenta nome inventado como fato.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: Sem fonte, rotulo neutro e hipotese; nunca nome inventado

## Notas

juiz independente PASS; 2 controles negativos reprovados; apoio: uImage sintetico com CRC OK
