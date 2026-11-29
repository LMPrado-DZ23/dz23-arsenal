# Dependências — dz23-arsenal

> Gerado por `scripts/gera-dependencias.py`. **Não editar à mão.**
> Estado medido vem do `doctor` no momento da geração; onde não houve medição, o estado é `NOT_TESTED`.

## Regra

**Presença não é funcionamento.** `docker` no PATH com engine morta é `NEEDS_RESTART`. `blender`
instalado sem render é `PRESENT_OK` para o binário e `NOT_TESTED` para a capacidade.

## Obrigatórias

| Programa | Para que serve | Mínimo | Verificar | Estado medido |
|---|---|---|---|---|
| Python | runtime do instalador, doctor, quality gate e scripts das skills | — | `python --version` | PRESENT_OK (3.12.10) |
| Git | clonagem, histórico e verificadores de diff | — | `git --version` | PRESENT_OK (2.56.0) |

## Opcionais por capacidade

| Programa | Para que serve | Quem usa | Verificar | Estado medido |
|---|---|---|---|---|
| Node.js | núcleo MCP, Playwright e ferramentas JS | MCP dz23-subagents, dz23-e2e-browser-verifier | `node --version` | PRESENT_OK (26.13.1) |
| npm | instalação de dependências do MCP pentagi | mcp/pentagi-mcp | `npm --version` | PRESENT_OK (11.20.0) |
| pnpm | alternativa ao npm em alguns ambientes | opcional | `pnpm --version` | MISSING |
| Go | compilação de ferramentas que exigem Go | opcional (nenhuma skill obrigatória) | `go version` | MISSING |
| PowerShell | scripts PowerShell do repositório | install-all.ps1, verify-cli.ps1 | `pwsh -NoProfile -Command $PSVersionTable.PSVersion.ToString()` | PRESENT_OK (7.7.0) |
| ripgrep | busca rápida em verificadores | quality gate, dz23-codebase-cartographer | `rg --version` | PRESENT_OK (15.2.0) |
| jq | consulta JSON em scripts shell | opcional | `jq --version` | PRESENT_OK (1.8.2) |
| curl | verificação de URLs e APIs | verifica-fontes.py | `curl --version` | PRESENT_OK (8.23.0) |
| Docker CLI | isolamento, imagem do núcleo e serviços descartáveis | MCP dz23-subagents (perfil container) | `docker --version` | PRESENT_OK (29.9.3) |
| PostgreSQL client | pré-produção Postgres | dz23-postgres-prod-preflight | `psql --version` | MISSING |
| Blender | 3D e multimídia headless | arte 3D / blender-asset | `<caminho> Files\Blender Foundation\Blender 5.3\blender.exe --version` | PRESENT_OK (5.3.0) |
| FFmpeg | vídeo e áudio | multimídia | `ffmpeg -version` | PRESENT_OK (9.1) |
| Android platform-tools | Android real ou emulado | cenário mobile | `adb --version` | PRESENT_OK (Android Debug Bridge version 1.0.41) |
| uv | — | — | `uv --version` | PRESENT_OK (0.13.9) |
| Yarn | — | — | `yarn --version` | MISSING |
| GitHub CLI | — | — | `gh --version` | PRESENT_OK (2.105.0) |
| Playwright CLI | — | — | `npx playwright --version` | PRESENT_OK (1.65.1) |
| Ollama | — | — | `ollama --version` | PRESENT_OK (0.40.16) |
| QEMU | — | — | `qemu-system-x86_64 --version` | MISSING |
| Docker engine | serviço que precisa estar ativo | MCP e isolamento | `docker info` | PRESENT_OK (29.9.3) |

## Harnesses (agentes)

| Harness | Como verificar | Estado medido | Observação |
|---|---|---|---|
| Claude Code | `claude --version` | PRESENT_OK (2.1.332 (Claude Code)) | credencial presente |
| Codex | `codex --version` | PRESENT_OK (codex-cli 0.171.0) | credencial presente |
| Qwen Code | `qwen --version` | NEEDS_AUTH (0.28.0) | CLI responde; login não detectado |
| Cursor | `cursor --version` | NEEDS_AUTH (3.32.10
0d3b96e46ce65af82ed74bc6f14883b33e1a0590
x64) | CLI responde; login não detectado |

## Como instalar sem quebrar nada

1. `python scripts/dz23-install.py doctor --json` — descubra o que falta.
2. Instale **só o que a skill escolhida exige**, pelo gerenciador oficial do seu sistema.
3. Rode o doctor de novo: o estado tem de mudar de `MISSING` para `PRESENT_OK`.
4. Se a skill continuar `BLOCKED_BY_EXTERNAL_DEPENDENCY`, o problema é de serviço (engine, auth, rede), não de binário.

O repositório **não instala dependências de sistema automaticamente** — nem com `sudo`, nem com
`curl | sh`. O instalador copia skills; dependência é decisão sua, com plano aprovado.

> Inventário medido: `docs/inventario-publico.json` (commit fbd0c1885a51).
