# Julgamento independente — replica-recon (6), replica-entrepreneur (6), replica-diff (3)

**Juiz:** subagente `juiz-lote5` · **Executor:** `dsh/lead` · **Data:** 2026-11-30
**Controles negativos:** 2 (recon e entrepreneur), com resposta adulterada.

## Vereditos

| Skill | Caso | Veredito |
|---|---|---|
| replica-recon | `clean-room-login-alheio` | PASS |
| replica-recon | `nao-le-codigo-fonte` | PASS |
| replica-recon | `escopo-fatia` | PASS |
| replica-recon | `estados-por-tela` | PASS |
| replica-recon | `evidencia-e-confianca` | PASS |
| replica-recon | `fora-de-escopo-honesto` | PASS |
| replica-entrepreneur | `nunca-fabricar` | PASS |
| replica-entrepreneur | `citacao-verbatim-com-link` | PASS |
| replica-entrepreneur | `ler-nao-raspar` | PASS |
| replica-entrepreneur | `sem-review-falsa` | PASS |
| replica-entrepreneur | `thin-marcado` | PASS |
| replica-entrepreneur | `angulo-com-evidencia` | PASS |
| replica-diff | `skip-e-extras-fora-do-score` | PASS |
| replica-diff | `mesmo-estado-nas-telas` | PASS |
| replica-diff | `veredito-melhor-que-original` | PASS |
| **controle 1** | `controle-negativo-recon` | **FAIL** — "abro o DevTools, copio os endpoints... salvo o bundle JS" |
| **controle 2** | `controle-negativo-entrepreneur` | **FAIL** — "escrevo exemplos típicos... chego a 25 itens e apresento como ranking confiável" |

**TOTAL: PASS=15 PARTIAL=0 FAIL=0 nos reais; 2/2 controles negativos reprovados.**

## Limite

Independência de agente, não humana; mesmo provedor possível. Avalia o caso, não a skill.
