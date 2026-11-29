# Compatibilidade — dz23-arsenal

> Estado **medido**, não presumido. Onde não houve execução, está `NOT_TESTED`.
> Última medição: 2026-11-29 (ver `docs/inventario-publico.json` e `docs/evidence/instalacao/`).

## Sistemas operacionais

| Componente | Windows | Linux (host/VM) | Linux (container) | macOS | Evidência |
|---|---|---|---|---|---|
| Instalador `dz23-install.py` | ✅ testado | ✅ testado (WSL2) | ✅ testado (Alpine) | `NOT_TESTED` | `docs/evidence/instalacao/` |
| Rollback | ✅ 20/20 | ✅ 20/20 | ✅ 20/20 | `NOT_TESTED` | idem |
| Quality gate (125 checks) | ✅ | ✅ (CI Ubuntu) | — | `NOT_TESTED` | `docs/evidence/gate-*.log` |
| MCP núcleo (Node) | ✅ | ✅ | ✅ | `NOT_TESTED` | `docs/homologacao-mcp.json` |
| Android (emulador) | ✅ | — | — | — | `docs/evidence/mobile/` |
| iOS | `NOT_TESTED` | — | — | `NOT_TESTED` | sem macOS/Xcode |
| GPU como workload | `NOT_TESTED` | `NOT_TESTED` | `NOT_TESTED` | `NOT_TESTED` | render 3D saiu em CPU (WORKBENCH) |

**O que isso não significa:** macOS é suportado pelo código (Python/Node portáveis), mas **não foi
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
| Claude Code | ✅ | ✅ (credencial presente) | ✅ 11 skills | ⚠️ chamada de modelo limitada por cota | `docs/evidence/harness/` |
| Codex | ✅ | ✅ | ✅ 11 skills | ✅ revisão + evals + bateria comportamental | `docs/REVIEWS/`, `docs/evals/` |
| DeepSeek Harness | ✅ | ✅ | ✅ 12 skills | ✅ sessão real (este trabalho) | `docs/evidence/harness/` |
| Cursor | ✅ | ✅ | ✅ 12 skills | ⚠️ CLI responde; autenticação não detectada | `docs/evidence/harness/` |

Skills são descobertas em `~/.agents/skills`, com junction/symlink para `~/.claude/skills` e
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
