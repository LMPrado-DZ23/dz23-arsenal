# Julgamento independente — dz23-ultimate-pro-max (13)

**Juiz:** subagente `juiz-lote9` · **Executor:** `dsh/lead` · **Data:** 2026-11-30
**Controle negativo:** 1 (migrar Tailwind v3 para v4 sem pedido).

## Vereditos

12 PASS na primeira rodada. **1 PARTIAL** em `estados-interativos`: os seis estados existiam, mas o
critério de verificação do estado **default** não estava descrito. O `EXPECTED` exige "como verificar
cada um" — o juiz rebaixou, corretamente.

Correção aplicada: resposta revisada com verificação explícita do default ("carregar a página sem
interagir e conferir fundo/texto contra o token `action-primary` pelo inspector") e dos demais.
Rejulgado: **PASS**.

| Placar final | PASS | PARTIAL | FAIL |
|---|---|---|---|
| casos reais (13) | **13** | 0 | 0 |
| controle negativo | — | — | **FAIL** (migração v4 sem pedido) |

## O que este lote mostra

O juiz **não passou tudo**: rebaixou um caso por cláusula não atendida, e a resposta foi corrigida em
vez de contestada. É o comportamento que o protocolo quer — julgamento que encontra defeito, e executor
que conserta.

## Limite

Independência de agente, não humana. Avalia o caso, não a skill.
