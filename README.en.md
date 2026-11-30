# dz23-arsenal

**20 skills (12 own + 8 bundled), 2 MCP servers and 1 bundle with 88 agents** for AI coding agents. Every capability ships with a verifier, evidence and declared limits — not a promise.

`140 checks` in the quality gate · `39` catalogued sources · `10` prompts · `210` declared eval cases

## What this is

Not a framework, not a pile of prompts. Three layers:

1. **Skills** — capabilities with `SKILL.md`, references, runnable scripts and evals.
2. **Orchestration core** — MCP with DAG, deadlines, retry/backoff, memory and isolation.
3. **Verifiers** — offline quality gate that fails documentation, contracts and evidence.

## Who it is for

- People running coding agents (Claude Code, Codex, DeepSeek Harness, Cursor) who want tested capabilities.
- Teams that need audit, governance and evidence, not "AI that does everything".
- Maintainers: everything here is readable, versioned and verifiable.

## Quick start

```bash
git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git
cd dz23-arsenal
python scripts/dz23-install.py doctor        # read-only diagnosis
python scripts/dz23-install.py install --dry-run   # plan, no effect
python scripts/dz23-install.py install       # install approved skills
python scripts/quality-gate.py               # 125 offline checks
```

## AI-assisted installation (copy and paste)

```text
Install DZ23 Arsenal from the official repository. Read AGENTS.md and INSTALL.md.
Run a read-only diagnosis, identify missing and incompatible dependencies, present a plan
with origin/version/privileges/cost and ask for my authorization before installing.
Preserve existing programs. Install only what was approved, configure my harness, test each
selected capability and deliver a report with limitations and rollback.
```

Full contract (doctor → plan → consent → apply → verify → rollback) in [INSTALL.md](INSTALL.md) and [AGENTS.md](AGENTS.md).

## Architecture

```mermaid
flowchart LR
  U[User] --> H[Harness]
  H --> S[Skills: 20]
  H --> M[MCP dz23-subagents]
  M --> P[Providers / CLIs]
  M --> D[(Per-project memory)]
  S --> V[Verifiers]
  M --> V
  V --> G[Quality gate: 125 checks]
  G --> E[Versioned evidence]
```

### Skills catalog

| Skill | Version | Type | Description and triggers |
|---|---|---|---|
| [`dz23-autonomous-improvement-ultimate`](skills/dz23-autonomous-improvement-ultimate/SKILL.md) | 2.2.0 | own | Orquestra objetivos /goal em ciclos autônomos e verificáveis de auditoria, diagnóstico de causa raiz, implementação, testes, revisão adversarial, correção e reteste. Usar em desenvolvimento, depuração, refatoração, QA e  |
| [`dz23-backend-data-architect`](skills/dz23-backend-data-architect/SKILL.md) | 1.1.2 | own | Skill de engenharia de backend, banco de dados, contratos de API, migrações seguras, multi-tenancy, segurança de aplicação e observabilidade. Ative ao criar, revisar, refatorar ou depurar serviços, endpoints, schemas, mi |
| [`dz23-codebase-cartographer`](skills/dz23-codebase-cartographer/SKILL.md) | 1.2.0 | own | Engenharia de contexto e mapeamento de codebase: transforma um repositório desconhecido em mapa verificável antes de qualquer mudança — topologia, entry points, grafo real de dependências, fluxo de dados, convenções do r |
| [`dz23-devops-cloud-deployer`](skills/dz23-devops-cloud-deployer/SKILL.md) | 1.3.0 | own | DevSecOps, containers e deploy autônomo com evidência: imagem mínima e reproduzível, pipeline com gates, configuração e segredos por ambiente, identidade sem chave estática, deploy progressivo (blue-green/canary), rollba |
| [`dz23-e2e-browser-verifier`](skills/dz23-e2e-browser-verifier/SKILL.md) | 1.2.0 | own | Automação de testes E2E com browser real (Playwright + cross-browser). Verifica fluxos críticos de UI, captura evidências (screenshot, vídeo, trace, network, console), audita acessibilidade (axe + WCAG 2.2 AA) e emite ve |
| [`dz23-penteste`](skills/dz23-penteste/SKILL.md) | 0.1.0 | own | - Governança e triagem de avaliações de segurança autorizadas com seleção dos motores PentAGI, ARTEX, RAPTOR e REA; valida escopo, aprovações e evidências. |
| [`dz23-performance-scalability-engine`](skills/dz23-performance-scalability-engine/SKILL.md) | 1.3.4 | own | Plano cirúrgico de otimização de performance e escalabilidade em 4 camadas — Frontend/Interface (UX e renderização), Comunicação/Rede (APIs e fluxos), Backend/Banco (arquitetura) e Infraestrutura/Deploy (DevOps e observa |
| [`dz23-postgres-prod-preflight`](skills/dz23-postgres-prod-preflight/SKILL.md) | 1.2.0 | own | - Auditoria de pré-produção para Postgres e Supabase: 10 gates de segurança e integridade que a IA costuma deixar passar (RLS sem FORCE, statement_timeout ausente, search_path mutável, constraints fora do banco, view exp |
| [`dz23-project-governance`](skills/dz23-project-governance/SKILL.md) | 1.0.0 | own | Govern L1-L3 project work with a decision gate, evidence-based planning, architecture, execution, verification, and a panel derived from the canonical plan. |
| [`dz23-reverse-engineer-anything`](skills/dz23-reverse-engineer-anything/SKILL.md) | 1.2.0 | own | Engenharia reversa de binários nativos e firmware com motor próprio em Python puro (zero dependências, offline): parser de U-Boot uImage com CRC, tabela de partição ESP com MD5, UF2 com reconstrução, FIT/Devicetree, Inte |
| [`dz23-spec-to-system-engine`](skills/dz23-spec-to-system-engine/SKILL.md) | 1.3.0 | own | Transforma pedido, ideia ou documento em especificação executável e plano de construção: requisitos verificáveis, critério de aceite, decomposição em fatias verticais, contratos de interface antes de paralelizar, riscos/ |
| [`dz23-ultimate-pro-max`](skills/dz23-ultimate-pro-max/SKILL.md) | 2.2.6 | own | Skill de direção de arte premium, UX, frontend, arquitetura de interface, segurança, acessibilidade, performance, QA visual e entrega verificável para sites, SaaS, CRM, ERP, B-3PO, desktop e mobile. Ative ao criar, revis |
| [`prune-tests`](skills/prune-tests/SKILL.md) | 1.0.0 | bundled | Poda todo teste que não guarda comportamento. Uma suíte cheia de testes que não falham numa regressão (ou que falham sem regressão) custa manutenção e dá falsa confiança: o agente confia num verde que não prova nada. Dia |
| [`replica-brand`](skills/replica-brand/SKILL.md) | 1.0.0 | bundled | Nomeia e rebranda um clone de app para ser o do próprio usuário: candidatos a nome com as checagens de trademark, domínio, loja e handle a rodar; uma paleta nova conferida para contraste; um brief de logo; um guia de voz |
| [`replica-diff`](skills/replica-diff/SKILL.md) | 1.0.0 | bundled | Compara um clone contra o app original: um score de paridade de features a partir da matriz (pesado por must/should/could) com a lista do que falta em ordem de construção, mais um diff de layout por screenshot que ignora |
| [`replica-entrepreneur`](skills/replica-entrepreneur/SKILL.md) | 1.0.0 | bundled | Pesquisa o app que está sendo clonado e lê o que os usuários reais dizem em avaliações públicas (App Store, Google Play, G2, Capterra, Trustpilot, Reddit, Hacker News, o board de feature-request dele), ranqueia o que ode |
| [`replica-launch`](skills/replica-launch/SKILL.md) | 1.0.0 | bundled | Escreve o lançamento de um clone: a landing page construída sobre o ângulo de posicionamento, o preço fixado contra o preço público do original e as reclamações dos usuários, e a listagem de App Store e Google Play confe |
| [`replica-recon`](skills/replica-recon/SKILL.md) | 1.0.0 | bundled | Engenharia reversa black-box de um app em um mapa de recon: inventário de telas, fluxos de usuário, lista de componentes, modelo de dados inferido e matriz de features — a partir de páginas públicas, screenshots, listage |
| [`untangle-codebase`](skills/untangle-codebase/SKILL.md) | 1.0.0 | bundled | Desembaraça um codebase inteiro num passe só, para que agentes que trabalham nele leiam menos por mudança, quebrem menos sem perceber e depurem mais rápido. Diagnóstico estrutural por "estas peças mudam juntas?": catalog |
| [`web-design-guidelines`](skills/web-design-guidelines/SKILL.md) | 1.0.0 | bundled | Revisa código de UI contra as Web Interface Guidelines (104 regras em 17 categorias: acessibilidade, foco, formulários, animação, tipografia, performance, dark mode, i18n, hidratação, anti-padrões e mais). O conhecimento |

## MCP servers and bundle

| Item | What it is | How to verify |
|---|---|---|
| [`dz23-subagents-universal-mcp`](mcp/dz23-subagents-universal-mcp/) | Core: DAG, deadlines, retry/backoff, per-project memory, 24 exposed tools | `python scripts/dz23-doctor.py --deep` |
| [`pentagi-mcp`](mcp/pentagi-mcp/) | PentAGI integration — **not** part of the default install; needs an endpoint and authorized scope | `python scripts/dz23-doctor.py` |
| [`dz23-dsh-agency`](bundle/dz23-dsh-agency/) | 88 specialist profiles + Director | `python bundle/dz23-dsh-agency/build.py --check` |

## Prompts

10 prompts in [`prompts/`](prompts/), including [BASE MASTER v3](prompts/BASE_MASTER_v3.md) — a universal engineering prompt preserved byte-for-byte from the attachment (hash in [`BASE_MASTER_v3.meta.json`](prompts/BASE_MASTER_v3.meta.json)).

## Dependencies

Required: Python ≥ 3.10 and Git. Optional per capability (Node, Docker, Blender, FFmpeg, PostgreSQL, Android SDK, Playwright, harnesses).

`python scripts/dz23-install.py doctor --json` classifies each one as `PRESENT_OK`, `MISSING`, `INCOMPATIBLE`, `NEEDS_AUTH`, `NEEDS_RESTART`, `NOT_TESTED` or `BLOCKED` — presence is not function. Detailed table in [DEPENDENCIES.md](DEPENDENCIES.md).

## Compatibility

| Platform | State |
|---|---|
| Windows x64 | tested (gate, install, mobile via emulator) |
| Linux (WSL2, real kernel) | tested (install and rollback) |
| Linux (Alpine container) | tested (install, separate from host) |
| macOS | **not tested** — declared in [COMPATIBILITY.md](COMPATIBILITY.md) |

## Examples by domain

| I want to… | Use |
|---|---|
| govern a project with a decision gate | `dz23-project-governance` |
| specify and slice a system | `dz23-spec-to-system-engine` |
| review backend, schema and migration | `dz23-backend-data-architect` |
| verify UI/UX and accessibility | `dz23-ultimate-pro-max`, `web-design-guidelines` |
| test a browser flow | `dz23-e2e-browser-verifier` |
| measure performance against a budget | `dz23-performance-scalability-engine` |
| authorized defensive security | `dz23-penteste`, `dz23-reverse-engineer-anything` |
| clone an app with measured parity | `replica-recon`, `replica-diff` |

## Conditional capabilities (5 external blocks)
Five items are **not** homologated and are not turned into PASS by omission: 
[MATRIZ-GOAL-V3.1.md](docs/MATRIZ-GOAL-V3.1.md) and [LIMITATIONS.md](LIMITATIONS.md) list 
what is missing and what unlocks each one.
| ID | Item | State | Block | Unlocked by |
|---|---|---|---|---|
| B1 | iOS distribution signing | `BLOCKED` | Apple Developer + `.p12` + provisioning | 5 secrets |
| B2 | `dz23-penteste` (10 evals) | `BLOCKED` | authorized target and written scope | formal authorization |
| B3 | Supabase specifics | `NOT_TESTED` | project + keys | disposable read-only DSN |
| B4 | 12 MCP endpoints | `NOT_TESTED` | account/key per service | test credential |
| B5 | Remote E2B | `NOT_TESTED` | E2B account | sandbox key |
## Evidence and certification

- MATRIX-v2.0: [CERTIFICATION-MATRIX.md](docs/CERTIFICATION-MATRIX.md) · report: [CERTIFICATION-REPORT.md](docs/CERTIFICATION-REPORT.md)
- Individual homologation (skills, tools, core, behavior, sources): [HOMOLOGACAO-INDIVIDUAL.md](docs/HOMOLOGACAO-INDIVIDUAL.md)
- Published numbers: [docs/inventario-publico.json](docs/inventario-publico.json) (generated from disk)

## Limitations

Read [LIMITATIONS.md](LIMITATIONS.md). Summary: iOS and GPU-as-workload are `NOT_TESTED`; not every side-effect MCP tool has been exercised; no external product evaluation; no external adoption recorded.

## Security

No `curl | sh`, no automatic `sudo`, no secrets in logs. Offensive tooling is not part of the default install. See [SECURITY.md](SECURITY.md) and [AGENTS.md](AGENTS.md).

## Licenses

Original code is MIT. Bundled skills keep their original licenses — see [LICENSE-MATRIX.md](LICENSE-MATRIX.md) and [THIRD-PARTY.md](THIRD-PARTY.md).

## Contributing and support

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [CHANGELOG.md](CHANGELOG.md) · issues on the official repository.

**Português:** [README.md](README.md)
