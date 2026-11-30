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
python scripts/quality-gate.py               # 140 offline checks
```

## Install from PyPI (package `dz23arsenal`)

Same code as the repository, packaged with skills, prompts, MCP and scripts:

```bash
pip install dz23arsenal        # wheel published via Trusted Publishing (OIDC, no token)
dz23 version                   # version + data root + skill count
dz23 doctor                    # read-only diagnosis
dz23 doctor --plan --perfil developer
dz23 capabilities rota "review a database migration"
```

The CLI is a thin shell: every command calls the packaged original verifier and **keeps the exit
code**. Nothing is reimplemented for PyPI — what runs there is the same code as the repo.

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
  V --> G[Quality gate: 140 checks]
  G --> E[Versioned evidence]
```

### Skills catalog

| Skill | Version | Type | Description and triggers |
|---|---|---|---|
| [`dz23-autonomous-improvement-ultimate`](skills/dz23-autonomous-improvement-ultimate/SKILL.md) | 2.2.0 | own | Autonomous /goal cycles: audit, root-cause, implement, test, adversarial review and retest. |
| [`dz23-backend-data-architect`](skills/dz23-backend-data-architect/SKILL.md) | 1.1.2 | own | Backend, schema, API contracts, safe migrations, multi-tenancy and observability. |
| [`dz23-codebase-cartographer`](skills/dz23-codebase-cartographer/SKILL.md) | 1.2.0 | own | Turns an unknown repo into a verifiable map before any change, with file:line evidence. |
| [`dz23-devops-cloud-deployer`](skills/dz23-devops-cloud-deployer/SKILL.md) | 1.3.0 | own | Containers, CI gates, secrets per environment, progressive deploy and rehearsed rollback. |
| [`dz23-e2e-browser-verifier`](skills/dz23-e2e-browser-verifier/SKILL.md) | 1.2.0 | own | Real-browser E2E: critical flows, artifacts, accessibility audit and PASS/PARTIAL/FAIL/BLOCKED verdict. |
| [`dz23-penteste`](skills/dz23-penteste/SKILL.md) | 0.1.0 | own | Governance for authorized security assessments: scope, approvals and evidence (no default offensive install). |
| [`dz23-performance-scalability-engine`](skills/dz23-performance-scalability-engine/SKILL.md) | 1.3.4 | own | Measure first, set a budget, attack the real bottleneck and prove with before/after. |
| [`dz23-postgres-prod-preflight`](skills/dz23-postgres-prod-preflight/SKILL.md) | 1.2.0 | own | 10 pre-production Postgres/Supabase gates read from the catalog, not memory. |
| [`dz23-project-governance`](skills/dz23-project-governance/SKILL.md) | 1.0.0 | own | L1–L3 decision gate, evidence-based plan, execution and a panel derived from the plan. |
| [`dz23-reverse-engineer-anything`](skills/dz23-reverse-engineer-anything/SKILL.md) | 1.2.0 | own | Native/firmware reverse engineering with a pure-Python engine (uImage CRC, ESP, UF2, DTB, ELF). |
| [`dz23-spec-to-system-engine`](skills/dz23-spec-to-system-engine/SKILL.md) | 1.3.0 | own | Request to executable spec: verifiable requirements, slices, contracts, risks and traceability. |
| [`dz23-ultimate-pro-max`](skills/dz23-ultimate-pro-max/SKILL.md) | 2.2.6 | own | Premium art direction, UX, interface architecture, accessibility and visual QA. |
| [`prune-tests`](skills/prune-tests/SKILL.md) | 1.0.0 | bundled | Removes tests that do not guard behavior; keeps the ones that fail on regression. |
| [`replica-brand`](skills/replica-brand/SKILL.md) | 1.0.0 | bundled | Names and rebrands a clone: trademark/domain checks, palette with contrast, logo brief, voice. |
| [`replica-diff`](skills/replica-diff/SKILL.md) | 1.0.0 | bundled | Feature parity score and screenshot layout diff that ignores color. |
| [`replica-entrepreneur`](skills/replica-entrepreneur/SKILL.md) | 1.0.0 | bundled | Researches the original app and real user reviews to produce a fix plan and positioning angle. |
| [`replica-launch`](skills/replica-launch/SKILL.md) | 1.0.0 | bundled | Launch copy, pricing against the public original and store listing within platform limits. |
| [`replica-recon`](skills/replica-recon/SKILL.md) | 1.0.0 | bundled | Black-box recon map of an app: screens, flows, components, data model and feature matrix. |
| [`untangle-codebase`](skills/untangle-codebase/SKILL.md) | 1.0.0 | bundled | Untangles a whole codebase in one pass so agents read less and break less. |
| [`web-design-guidelines`](skills/web-design-guidelines/SKILL.md) | 1.0.0 | bundled | Reviews UI code against 104 Web Interface Guidelines rules, offline, with file:line output. |

## MCP servers and bundle

| Item | What it is | How to verify |
|---|---|---|
| [`dz23-subagents-universal-mcp`](mcp/dz23-subagents-universal-mcp/) | Core: DAG, deadlines, retry/backoff, per-project memory, 24 exposed tools | `python scripts/dz23-doctor.py --deep` |
| [`pentagi-mcp`](mcp/pentagi-mcp/) | PentAGI integration — **not** part of the default install; needs an endpoint and authorized scope | `python scripts/dz23-doctor.py` |
| [`dz23-dsh-agency`](bundle/dz23-dsh-agency/) | 88 specialist profiles + Director | `python bundle/dz23-dsh-agency/build.py --check` |

## Arsenal tools

| Tool | What it does | Verification |
|---|---|---|
| `scripts/dz23-install.py` | doctor, plan, install, verify, repair, rollback, lock and resume | `python scripts/dz23-install.py --selftest` |
| `scripts/dz23-sandbox.py` | isolated run (no network, read-only root, limits, cleanup) | `python scripts/dz23-sandbox.py --autoteste` |
| `scripts/dz23-capabilities.py` | canonical registry + capability router | `python scripts/dz23-capabilities.py --autoteste` |
| `scripts/dz23-github.py` | read-only GitHub through `gh` OAuth | `python scripts/dz23-github.py --autoteste` |
| `scripts/dz23-context.py` | offline-first dependency context, cache and injection filter | `python scripts/dz23-context.py --autoteste` |
| `scripts/dz23-memory.py` | core memory: hashed export, TTL/purge and exact dedup | `python scripts/dz23-memory.py --autoteste` |
| `scripts/dz23-gateway.py` | allowlisted MCP gateway: handshake, tools and latency | `python scripts/dz23-gateway.py --autoteste` |

## Documentation

| Document | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | agent map: flow, security, evidence |
| [INSTALL.md](INSTALL.md) | install contract, plan, verify and rollback |
| [QUICKSTART.md](QUICKSTART.md) | five minutes to the first capability |
| [DEPENDENCIES.md](DEPENDENCIES.md) | dependency per capability with measured state |
| [COMPATIBILITY.md](COMPATIBILITY.md) | platform and harness, including what was not tested |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | symptom → cause → fix |
| [docs/integration-map.md](docs/integration-map.md) | what is connected and how it was proven |
| [docs/harness-matriz.md](docs/harness-matriz.md) | installed / configured / discovered / exercised per harness |
| [docs/RESOURCE-PROFILE.md](docs/RESOURCE-PROFILE.md) | RAM, VRAM and adopted limits |
| [cli/install-windows.md](cli/install-windows.md) · [cli/install-linux.md](cli/install-linux.md) · [cli/install-macos.md](cli/install-macos.md) | per-OS guides |

## Prompts

10 prompts in [`prompts/`](prompts/), including [BASE MASTER v3](prompts/BASE_MASTER_v3.md) — universal engineering prompt preserved byte-for-byte from the attachment (hash in [`BASE_MASTER_v3.meta.json`](prompts/BASE_MASTER_v3.meta.json) — SHA-256 `83158ff0…`).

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

What **is** proven by execution: 140/140 gate on Ubuntu and Windows; Postgres 16 preflight (2 FAIL -> 0 FAIL); Chromium E2E (6/6 planted defects); backend E2E (9/9 steps, cross-tenant 404); uImage CRC; `dz23arsenal` via OIDC; iOS ad-hoc signing on cloud macOS.
## Evidence and certification (internal, self-assessment)

- MATRIX-v2.0: [CERTIFICATION-MATRIX.md](docs/CERTIFICATION-MATRIX.md) · report: [CERTIFICATION-REPORT.md](docs/CERTIFICATION-REPORT.md)
- Individual homologation (skills, tools, core, behavior, sources): [HOMOLOGACAO-INDIVIDUAL.md](docs/HOMOLOGACAO-INDIVIDUAL.md)
- Published numbers: [docs/inventario-publico.json](docs/inventario-publico.json) (generated from disk)

## Limitations

Read [LIMITATIONS.md](LIMITATIONS.md). Summary: iOS build/packaging/ad-hoc signing **proven** on macOS CI; signed distribution `BLOCKED`; on-device install/run `NOT_TESTED`; GPU-as-workload `NOT_TESTED`; not every side-effect MCP tool has been exercised; no external product evaluation; no external adoption recorded.

## Security

No `curl | sh`, no automatic `sudo`, no secrets in logs. Offensive tooling is not part of the default install. See [SECURITY.md](SECURITY.md) and [AGENTS.md](AGENTS.md).

## Licenses

Original code is MIT. Bundled skills keep their original licenses — see [LICENSE-MATRIX.md](LICENSE-MATRIX.md) and [THIRD-PARTY.md](THIRD-PARTY.md).

## Contributing and support

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [CHANGELOG.md](CHANGELOG.md) · issues on the official repository.

**Português:** [README.md](README.md)
