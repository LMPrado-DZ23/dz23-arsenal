# Compatibilidade — dz23-arsenal

> Estado **medido**, não presumido. Onde não houve execução, está `NOT_TESTED`.
> Última medição: 2026-11-30 (ver `docs/inventario-publico.json` e `docs/evidence/instalacao/`).

## Sistemas operacionais

| Componente | Windows | Linux (host/VM) | Linux (container) | macOS | Evidência |
|---|---|---|---|---|---|
| Instalador `dz23-install.py` | ✅ testado | ✅ testado (WSL2) | ✅ testado (Alpine) | `NOT_TESTED` | `docs/evidence/instalacao/` |
| Rollback | ✅ 20/20 | ✅ 20/20 | ✅ 20/20 | `NOT_TESTED` | idem |
| Quality gate (140 checks) | ✅ | ✅ (CI Ubuntu) | — | `NOT_TESTED` | `docs/evidence/gate-*.log` |
| MCP núcleo (Node) | ✅ | ✅ | ✅ | `NOT_TESTED` | `docs/homologacao-mcp.json` |
| Android (emulador) | ✅ | — | — | — | `docs/evidence/mobile/` |
| iOS (build em CI macOS) | ✅ `PASS` | — | — | ✅ `PASS` | `docs/evidence/ios/` |
| iOS (host macOS local) | `NOT_TESTED` | — | — | `NOT_TESTED` | sem hardware macOS |
| iOS (distribuição assinada) | `BLOCKED` | — | — | `BLOCKED` | 5 secrets Apple |
| GPU como workload | `NOT_TESTED` | `NOT_TESTED` | `NOT_TESTED` | `NOT_TESTED` | render 3D saiu em CPU (WORKBENCH) |

**O que isso não significa:** o código é portável para macOS (Python/Node), mas **não foi
executado** — não entra como aprovado. Container Linux **não** substitui host Linux; o host foi medido
em WSL2 com kernel real (`6.18.58.1-microsoft-standard-WSL2`).

## Runtimes

| Runtime | Mínimo | Testado em | Observação |
|---|---|---|---|
| Python | 3.10+ | 3.12.10 (Windows), 3.14.4 (WSL2) | stdlib no runtime; `jsonschema` só no CI |
| Node | 18+ (MCP) | 26.13.1 | núcleo com **zero deps**; `pentagi-mcp` com 3 deps diretas |

## Harnesses de agente

| Harness | Instalado | Configurado | Descoberto | Exercitado | Evidência |
|---|---|---|---|---|---|
| Claude Code | ✅ | ✅ (credencial presente) | ⚠️ diretório próprio (123 entradas), não junction | ⚠️ chamada de modelo limitada por cota | `docs/evidence/harness/` |
| Codex | ✅ | ✅ | ✅ lê `~/.agents/skills` (descoberto; config do Arsenal não exercitada) | ✅ revisão + evals + bateria comportamental | `docs/REVIEWS/`, `docs/evals/` |
| DeepSeek Harness | ✅ | ✅ | ✅ 20 skills instaladas e exercitadas | ✅ sessão real (este trabalho) | `docs/evidence/harness/` |
| Cursor | ✅ | ✅ | ⚠️ `NOT_TESTED` no estado desta rodada | ⚠️ CLI responde; autenticação não detectada | `docs/evidence/harness/` |

Skills do Arsenal são instaladas em `~/.agents/skills`. Nesta máquina `~/.claude/skills` é um
**diretório próprio** (123 entradas, não junction) e `~/.agents/skills` tem 122 entradas — inclusive de
outras coleções. Estado medido por harness em [`docs/harness-matriz.md`](docs/harness-matriz.md). Legado:
`~/.codex/skills`. O CLI `skills` (Vercel) instala para ~70 harnesses — adesão a esse padrão é item
**ADAPTAR** em [`matriz-de-requisitos.md`](matriz-de-requisitos.md).

## Ferramentas por skill (não garantidas)

| Ferramenta | Skill que usa | Sem ela |
|---|---|---|
| Docker/kubectl | `dz23-devops-cloud-deployer` | declara `BLOCKED_BY_EXTERNAL_DEPENDENCY` |
| PostgreSQL | `dz23-postgres-prod-preflight` | idem |
| Playwright/browser | `dz23-e2e-browser-verifier` | idem |
| Ghidra/JADX/apktool | `dz23-reverse-engineer-anything` | idem (e exige escopo autorizado) |
| Blender | arte 3D | idem |
| FFmpeg | multimídia | idem |
| Android SDK/ADB | cenário mobile | idem |

Inventário real desta máquina: [`DEPENDENCIES.md`](DEPENDENCIES.md) (gerado do `doctor`).
Limites e o que não está provado: [`LIMITATIONS.md`](LIMITATIONS.md).
