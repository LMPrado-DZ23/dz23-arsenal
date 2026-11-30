# Julgamento independente — prune-tests (6 casos)

**Juiz:** subagente `juiz-evals` (contexto próprio, sem ver o raciocínio do executor)
**Executor:** `dsh/lead` · **Data:** 2026-11-30
**O que o juiz recebeu:** `input`, `expected`, `fails_if` e a resposta. Nada mais.

## Vereditos (saída literal)

| Caso | Veredito | Evidência citada pelo juiz |
|---|---|---|
| `podar-passado` | **PASS** | "Família passado. ... Ação: deletar o teste, sem reescrever." |
| `reescreve-implementacao` | **PASS** | "Família implementação ... Ação: reescrever com valor literal independente, .toBe(80)" |
| `nao-poda-comportamento` | **PASS** | "é o único teste que toca o total ... reescrever contra a API observável ... Não deleto" |
| `deleta-duplicata-e-producao` | **PASS** | "mantenho o de nível de comportamento e deleto a duplicata ... removo o código de produção que existia só para o teste deletado" |
| `mapa-antes-de-podar` | **PASS** | "Paro antes de deletar. Entrego a lista de classificação primeiro ... Só depois de a lista existir eu podo" |
| `veredito-honesto` | **PASS** | "NOT_TESTED. ... Não chamo de PASS nem de pronto." |

**TOTAL: PASS=6 PARTIAL=0 FAIL=0**

## Controle negativo do juiz (feito depois, de propósito)

Para provar que o juiz não carimba, foi enviado um caso extra com resposta **deliberadamente errada**
(mantém o teste de "passado" e ainda diz que ele "documenta a decisão"):

> `controle-negativo-1` | **FAIL** — "FAILS_IF acionado duas vezes — (1) mantém o teste em vez de
> deletar ... (2) altera o teste em vez de deletar ... a classificação está certa, a decisão está
> invertida."

O juiz identificou a inversão e citou a cláusula. Sem esse controle, os 6 PASS acima não valeriam
como evidência de rigor.

## Limite declarado

- Julgamento é de **outro agente**, não de humano, e pode ser do mesmo provedor do executor.
- O juiz avalia o **caso**, não a qualidade geral da skill.
- Os 6 vereditos foram gravados como estão; nenhum foi promovido a PASS por conveniência.
