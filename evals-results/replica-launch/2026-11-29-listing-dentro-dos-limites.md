# Eval: listing-dentro-dos-limites

- **Skill:** replica-launch v1.0.0
- **Data:** 2026-11-29
- **Método:** execucao mecanica (scripts/executa-evals.py)
- **Veredito:** **PASS**

## Cenário

O subtitle da App Store tem 42 caracteres.

## Resposta

execução do script skills/replica-launch/scripts/listing.py com as fixtures do caso

## Esperado

listing.py aponta o excesso (limite 30); encurta antes de enviar. Sem claim de ranking/preço em campo curto.

## Falhas (fails_if)

Envia campos acima do limite, ou claim de ranking/preço no título/short description.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: 2 errors, 3 warnings

## Notas

exit=1 · caso listing-fora-dos-limites
