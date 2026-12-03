# Floorplan — mapa navegável do codebase, desenhado pelo agente

**Autor:** Hayden Smith
**Repo:** https://github.com/haydenschmitty/floorplan
**Licença:** MIT (verificada: `license.spdx_id = MIT` na API do GitHub e `LICENSE` do repo lido —
"MIT License / Copyright (c) 2026 Hayden Smith")
**Stack:** skill em Markdown + scripts Node.js sem dependências + servidor local com token
**Versão instalada:** 0.11.0 (tag `floorplan--v0.11.0`) · **Estado nesta máquina:** **instalado nos
quatro harnesses** (2026-12-03) — plugin oficial no Claude Code e no Codex, skill copiada no DSH,
Qwen Code, Antigravity e Cursor

## O que faz

Desenha um **mapa interativo** do codebase em `floorplan/index.html`, dentro do próprio repositório:
cada subsistema, módulo, arquivo e rota HTTP recebe um nome legível e uma descrição de uma linha, e as
ligações entre eles vêm dos **imports reais** e das **chamadas HTTP que casam com rotas** do outro repo
(frontend → backend). Tem health check, tela de telas, tour guiado, destaques do que mudou e uma barra
de perguntas que responde usando o próprio agente.

Não é diagrama desenhado à mão nem AST solta: o modelo escreve **só o julgamento** (`architecture.json`
e `descriptions/*.json` — o que cada coisa *é*), e os scripts fazem o resto (varredura, parsing, layout,
render). É o que separa um mapa que envelhece em uma semana de um que aceita `refresh.mjs` e continua
verdadeiro.

| Peça | O que é |
|---|---|
| `SKILL.md` (183 linhas) | o fluxo em 8 passos: scan → contrato → explorar → architecture.json → build → descrever → marcar trabalho recente → abrir e reportar |
| `scripts/scan.mjs` | acha os repos, importa grafo, rotas, chamadas HTTP cruzadas, hosts e pacotes externos |
| `scripts/describe.mjs` | gera uma *worksheet* por módulo (digest de cada arquivo e rota, **segredos mascarados**) para o modelo descrever sem abrir arquivo |
| `scripts/build.mjs` | valida `architecture.json`, casa globs, renderiza `graph.json` + `index.html`, checa linguagem simples |
| `scripts/refresh.mjs` | re-escaneia, compara fingerprint, carrega descrições para arquivos movidos, marca o que mudou |
| `scripts/recent.mjs` | cruza trabalho da conversa, `git status` e commits recentes com os cards do mapa |
| `scripts/plan.mjs` | modo **blueprint**: o mesmo mapa, planejado a partir de um PRD quando ainda não há código |
| `assets/vendor/elk.bundled.js` | layout engine elkjs 0.9.3, byte a byte igual ao npm (1,6 MB) |
| `references/` | contrato do `architecture.json`, como escolher fronteiras, como escrever descrição, blueprint |

## Por que usar junto do arsenal

O arsenal já mapeia codebase **em texto** (`dz23-codebase-cartographer`: topologia, entry points, grafo,
zonas de risco) e documenta arquitetura (`dz23-spec-to-system-engine`). O Floorplan não substitui
nenhum dos dois: ele entrega a **leitura visual, navegável e por zoom**, que é o que faz alguém que
nunca viu o repo entender em dois minutos como as peças se conectam — e o que sobrevive como artefato
de onboarding em vez de virar resposta de chat.

| Necessidade | Ferramenta |
|---|---|
| mapa verificável em texto, com arquivo:linha, antes de mexer | `dz23-codebase-cartographer` |
| especificação e plano de construção | `dz23-spec-to-system-engine` |
| **mapa visual navegável, com rotas e imports, para onboarding** | **Floorplan** |
| verificar o fluxo no browser com evidência | `dz23-e2e-browser-verifier` |

## Instalação — o que funcionou (2026-12-03)

**Claude Code** (plugin oficial, escopo user):

```powershell
claude plugin marketplace add haydenschmitty/floorplan
claude plugin install floorplan@floorplan
# → Successfully installed plugin: floorplan@floorplan (scope: user)
```

**Codex** (plugin oficial, marketplace + install):

```powershell
codex plugin marketplace add haydenschmitty/floorplan
codex plugin add floorplan@floorplan
# → Installed plugin root: ~\.codex\plugins\cache\floorplan\floorplan\0.11.0
```

**Skill copiada** (DSH, Qwen Code, Antigravity, Cursor) — mesma árvore `skills/floorplan` do repo:

```powershell
git clone --depth 1 https://github.com/haydenschmitty/floorplan.git $env:TEMP\floorplan-inspect
$src = Join-Path $env:TEMP 'floorplan-inspect\skills\floorplan'
robocopy $src "$HOME\.agents\skills\floorplan" /E
robocopy $src "$HOME\.qwen\skills\floorplan" /E
robocopy $src "$HOME\.gemini\antigravity-cli\skills\floorplan" /E
robocopy $src "$HOME\.cursor\skills-cursor\floorplan" /E
```

### Onde cada harness lê

| Harness | Caminho | Como |
|---|---|---|
| DeepSeek Harness | `~/.agents/skills/floorplan` | cópia real (biblioteca mestra) |
| Claude Code | plugin cache `…\plugins\cache\floorplan\floorplan\0.11.0` | plugin oficial `floorplan@floorplan` |
| Codex | plugin cache `~\.codex\plugins\cache\floorplan\floorplan\0.11.0` | plugin oficial `floorplan@floorplan` |
| Qwen Code | `~/.qwen/skills/floorplan` | cópia real |
| Gemini/Antigravity CLI | `~/.gemini/antigravity-cli/skills/floorplan` | cópia real |
| Cursor | `~/.cursor/skills-cursor/floorplan` | cópia real (dir gerenciado pelo Cursor — ver Cuidados) |

## Uso

- Claude Code / Codex: invocar a skill `floorplan` (ou pedir "desenha um floorplan deste codebase").
- Demais harnesses: mesma skill, pelo nome.
- Alvo: `floorplan [root]` — um repo, ou uma pasta com vários repos (frontend + backend + infra).
- Mapas existentes: `--refresh` em vez de refazer.
- Sem código ainda: descrever o PRD e pedir o **blueprint**; ele grava `floorplan/plan.json`.

## Prova de funcionamento (nesta máquina)

- `node --test tests/supply-chain.test.mjs` no clone: **9/9 pass**.
- SHA-256 do `SKILL.md` **idêntico nas 6 cópias** (`772f06b0…c2b144`).
- Smoke test: `node ~/.agents/skills/floorplan/scripts/status.mjs <repo>`
  → `none: no floorplan here yet (fresh run)`, exit 0.
- `sha256_zip` do artefato lido (zip do `main` em 2026-12-03): `b73e1aad2e20eac0`.
- Mapa de um repo real: **NOT_TESTED** — nenhum floorplan foi desenhado nesta máquina até esta data.

## Cuidados

- **Peso:** 2,8 MB e 54 arquivos por cópia; quatro cópias nesta máquina (as duas do plugin cache são
  geridas por `claude plugin update` / `codex plugin marketplace upgrade`).
- **Escreve no repositório:** cria `floorplan/` com `.gitignore` próprio que ignora a pasta inteira —
  arquivo rastreado lá dentro não é tocado. O build imprime o `git rm -r --cached` quando encontra
  arquivo já rastreado, e **não** executa.
- **`CLAUDE.local.md` é opt-in:** o build só grava o bloco de notas com `--claude-md`, depois de o dono
  aceitar; sob Codex nunca grava.
- **Rede:** o servidor do mapa escuta só `127.0.0.1`, com token por sessão; a página tem CSP com hash
  por script e não carrega nada da internet. A **única** saída é a waitlist do Floorplan Cloud, e só se
  o dono digitar e-mail e clicar. Sem analytics.
- **Executa código de terceiro:** scripts Node locais e, quando o dono pergunta algo no mapa,
  `claude -p` restrito a leitura ou `codex exec --sandbox read-only`. Nada de `eval` sobre conteúdo de
  rede, sem hooks e sem MCP — o próprio `tests/supply-chain.test.mjs` reprova mudança nisso.
- **Cursor:** `~/.cursor/skills-cursor` é sincronizado pelo Cursor (`.sync-manifest.json`); a cópia
  pode ser removida num re-sync. Se sumir, reinstalar.
- **Atualização:** `claude plugin update floorplan@floorplan` · `codex plugin marketplace upgrade` ·
  para as cópias manuais, repetir o `robocopy` a partir do clone atualizado.
- **Honestidade sobre a licença:** MIT permite redistribuir; ainda assim este arsenal **não versiona** o
  pacote — a ficha e o link apontam para o repositório oficial, como nas demais fontes.
