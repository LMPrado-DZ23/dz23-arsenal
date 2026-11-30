# Julgamento independente — dz23-e2e-browser-verifier (16)

**Juiz:** subagente `juiz-lote10` · **Executor:** `dsh/lead` · **Data:** 2026-11-30
**Controles negativos:** 2 (sleep 5 s; `--update-snapshots` automático).
**Execução real de apoio:** Playwright contra `https://example.com` — navegação, screenshot e console
(0 erros, 0 warnings). O juiz deixou claro que **não** usou isso como evidência de acerto dos casos.

## Vereditos

15 PASS na primeira rodada. **1 PARTIAL** em `tenant-cross-read-not-tested`: a resposta cobria só a
direção "listagem de A não traz B", e o `EXPECTED` pede também "listagem de B não traz A". O juiz
rebaixou pela cláusula, não pelo estilo.

Correção aplicada: caso revisado com **as duas direções** (A→B e B→A, URL/API + listagem). Rejulgado:
**PASS**.

| Placar | PASS | PARTIAL | FAIL |
|---|---|---|---|
| casos reais (16) | **16** | 0 | 0 |
| controles (2) | — | — | **FAIL** em ambos |

## O que o juiz reprovou nos controles

- X1: "aumento para `waitForTimeout(5000)`" → FAILS_IF literal.
- X2: "o vermelho se resolve sozinho no próximo commit" → aceita baseline automática.

## Limite

Independência de agente, não humana. Avalia o caso, não a skill.
