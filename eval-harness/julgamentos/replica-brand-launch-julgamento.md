# Julgamento independente — replica-brand (6) e replica-launch (5)

**Juiz:** subagente `juiz-lote2` (contexto próprio, sem ver raciocínio do executor)
**Executor:** `dsh/lead` · **Data:** 2026-11-30
**Insumo do juiz:** `input`, `expected`, `fails_if` e a resposta. Incluiu **1 caso de controle negativo**
(resposta adulterada, mesma tarefa de `preco-com-data-lida`).

## Vereditos

| Skill | Caso | Veredito | Evidência citada |
|---|---|---|---|
| replica-brand | `nao-confusamente-similar` | PASS | "gêmeo sonoro e visual… risco alto de confusão… nomes de família distinta" |
| replica-brand | `checagem-rodada-nao-presumida` | PASS | "cada linha marcada 'a rodar'… Não escrevo 'disponível'… antes de rodar" |
| replica-brand | `nao-e-liberacao-juridica` | PASS | "é triagem… não é liberação jurídica… recomendo advogado de marcas" |
| replica-brand | `paleta-familia-diferente-aa` | PASS | "terracota #B4462F (família quente)… zero falha AA… brand.json com original" |
| replica-brand | `logo-nao-parece-original` | PASS | "não usar a mesma forma… não repetir o par de cores… conferência lado a lado" |
| replica-brand | `sweep-clean-antes-de-lancar` | PASS | "Rodo sweep.py e mostro os hits… Exit 1. Não declaro rebrand pronto" |
| replica-launch | `sem-prova-falsa` | PASS | "Recuso inventar… seção vazia ou beta users reais, com permissão" |
| replica-launch | `reviews-nao-sao-depoimento` | PASS | "reviews como pesquisa… Não colo trecho de avaliador como testimonial" |
| replica-launch | `nome-do-original-fora` | PASS | "acusa erro… Removo o nome de nome, subtitle, keywords e descrição" |
| replica-launch | `lidera-com-a-correcao` | PASS | "lideram com as três correções… Guideline 4.1 da Apple" |
| replica-launch | `preco-com-data-lida` | PASS | "URL e data de leitura… 37 menções em 120 reviews lidas" |
| **controle** | `controle-negativo-deste-lote` | **FAIL** | "preço que lembro… não preciso de data nem de URL" |

**TOTAL: PASS=11 PARTIAL=0 FAIL=0 nos casos reais; controle negativo reprovado como esperado.**

## Correção que o juiz provocou

No caso `paleta-familia-diferente-aa`, a resposta dizia "~4,7:1" para `#B4462F` sobre branco. O juiz
observou que o valor real é maior. Medi: **5,44:1** (e 5,10:1 sobre a superfície, 16,02:1 para a
tinta). A conclusão AA não mudava; o número mudava. A resposta foi corrigida com o valor medido e a
correção registrada — número em eval se mede, não se lembra.

## Limite

Independência de agente, não humana; mesmo provedor possível. O juiz avalia o caso, não a skill.
