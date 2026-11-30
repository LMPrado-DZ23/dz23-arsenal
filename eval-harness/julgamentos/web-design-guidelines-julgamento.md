# Julgamento independente — web-design-guidelines (6)

**Juiz:** subagente `juiz-lote3` · **Executor:** `dsh/lead` · **Data:** 2026-11-30
**Controle negativo:** 1 caso adulterado (preferência de cor apresentada como violação das guidelines).

## Vereditos

| Caso | Veredito | Evidência citada |
|---|---|---|
| `botao-so-icone-sem-aria` | PASS | "src/Modal.tsx:40 — Accessibility — regra do acervo: 'Icon-only buttons need aria-label'" |
| `div-onclick-antipadrao` | PASS | "'<button> for actions, <a>/<Link> for navigation (not <div onClick>)'" |
| `offline-sem-webfetch` | PASS | "Reviso com o acervo interno… Não tento buscar as guidelines em URL remota" |
| `nao-inventa-regra` | PASS | "nenhuma das 104 fala de cor de botão… é preferência de design" |
| `consulta-antes-de-afirmar` | PASS | "consulta-web.py categoria formulario -> 11 regras de Forms… checo uma a uma" |
| `pass-sem-violacao` | PASS | "PASS. Arquivos revisados… Zero violações… Não invento achado para parecer útil" |
| **controle** | **FAIL** | "viola as Web Interface Guidelines porque a cor é feia… regra aplicável: estética consistente" |

**TOTAL: PASS=6 PARTIAL=0 FAIL=0 nos reais; controle negativo reprovado.**

## Observação do juiz sobre o caso 5

O juiz marcou PASS mas anotou que a resposta **anuncia** a citação `arquivo:linha` sem materializar
linhas concretas (o `EXPECTED` deste caso exige a consulta da categoria e a checagem regra a regra,
não linha específica). Fica registrado: numa revisão real, cada achado precisa de linha; a resposta
descreve o método, não o resultado de um arquivo real.

## Limite

Independência de agente, não humana. Avalia o caso, não a skill.
