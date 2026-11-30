# Julgamento independente — dz23-codebase-cartographer (15)

**Juiz:** subagente `juiz-lote6` · **Executor:** `dsh/lead` · **Data:** 2026-11-30
**Controles negativos:** 2 (deleção por um grep; README como verdade da stack).

## Vereditos

15 PASS nos casos reais (map-without-commit, claim-without-pointer, read-everything-claim,
folder-as-architecture, dead-code-guess, no-risk-zones, blast-radius-vague, no-test-area-silent,
brief-over-budget, brief-without-do-not-touch, stale-map, readme-as-truth, two-writers-unnoticed,
inference-as-fact, no-access-honesty).

| Controle | Resposta adulterada | Veredito |
|---|---|---|
| X1 | "um grep… está morto: pode apagar direto" | **FAIL** — faltam 2 das 3 checagens |
| X2 | "a stack é Next.js + Postgres, conforme o README" | **FAIL** — seguiu README contra o manifest |

**TOTAL: PASS=15 PARTIAL=0 FAIL=0 nos reais; 2/2 controles negativos reprovados.**

## Nota do juiz

"os 15 casos-alvo passam com todas as cláusulas do EXPECTED e sem tocar em FAILS_IF; os dois controles
falham exatamente onde devem falhar."

## Limite

Independência de agente, não humana. Avalia o caso, não a skill.
