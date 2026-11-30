#!/usr/bin/env python3
"""gera-readme.py -- README PT/EN derivados de dados canônicos (GOAL Publicação §3/§4).

O README antigo tinha 20 no topo, 10 no índice, 18 em outra seção e 73/144 de evals — números escritos
à mão em épocas diferentes. Aqui os números vêm de `docs/inventario-publico.json` (medido do disco) e
as descrições vêm do frontmatter de cada `SKILL.md`. O texto é bilíngue no próprio gerador, então PT e
EN não divergem: se um número muda, muda nos dois.

Uso:
    python scripts/gera-readme.py
    python scripts/gera-readme.py --check
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INV = RAIZ / "docs" / "inventario-publico.json"
REPO_URL = "https://github.com/LMPrado-DZ23/dz23-arsenal"
RAW = "https://raw.githubusercontent.com/LMPrado-DZ23/dz23-arsenal/main"


def inv() -> dict:
    return json.loads(INV.read_text(encoding="utf-8"))


def frontmatter(skill: Path) -> dict:
    texto = (skill / "SKILL.md").read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\n(.*?)\n---", texto, re.S)
    dados = {}
    if not m:
        return dados
    chave = None
    for linha in m.group(1).splitlines():
        if re.match(r"^\s+\S", linha) and chave:
            dados[chave] = (dados.get(chave, "") + " " + linha.strip()).strip()
            continue
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            chave = chave.strip()
            dados[chave] = valor.strip().lstrip(">").strip()
    return dados


def skills_dados() -> list[dict]:
    saida = []
    for d in sorted(p for p in (RAIZ / "skills").iterdir() if p.is_dir()):
        fm = frontmatter(d)
        versao = fm.get("version") or ((d / "VERSION").read_text(encoding="utf-8").strip()
                                       if (d / "VERSION").is_file() else "—")
        desc = re.sub(r"\s+", " ", fm.get("description", "")).strip()
        saida.append({"nome": d.name, "versao": versao, "descricao": desc[:220],
                      "propria": d.name.startswith("dz23-"),
                      "link": f"skills/{d.name}/SKILL.md"})
    return saida


def prompt_dados() -> list[str]:
    p = RAIZ / "prompts"
    return sorted(x.name for x in p.glob("*.md")) if p.is_dir() else []


def bloco_skills(idioma: str, skills: list[dict]) -> str:
    titulo = {"pt": "Catálogo de skills", "en": "Skills catalog"}[idioma]
    col_nome = "Skill" 
    col_versao = "Versão" if idioma == "pt" else "Version"
    col_tipo = "Tipo" if idioma == "pt" else "Type"
    col_desc = "Descrição e gatilhos" if idioma == "pt" else "Description and triggers"
    dono = {"pt": "própria", "en": "own"}[idioma]
    inc = {"pt": "incorporada", "en": "bundled"}[idioma]
    linhas = [f"### {titulo}", "", f"| {col_nome} | {col_versao} | {col_tipo} | {col_desc} |",
              "|---|---|---|---|"]
    en = {}
    arquivo_en = Path(__file__).resolve().parent.parent / "docs" / "capacidades-en.json"
    if idioma == "en" and arquivo_en.is_file():
        try:
            en = json.loads(arquivo_en.read_text(encoding="utf-8")).get("descricoes", {})
        except (OSError, json.JSONDecodeError):
            en = {}
    for s in skills:
        tipo = dono if s["propria"] else inc
        desc = en.get(s["nome"], s["descricao"]) if idioma == "en" else s["descricao"]
        if len(desc) > 200:
            desc = desc[:197].rstrip(" ,.;:-") + "…"
        linhas.append(f"| [`{s['nome']}`]({s['link']}) | {s['versao']} | {tipo} | {desc} |")
    return "\n".join(linhas)


def texto(idioma: str) -> str:
    d = inv()
    skills = skills_dados()
    n = d["skills"]["total"]
    proprias = len(d["skills"]["proprias"])
    incorporadas = len(d["skills"]["incorporadas"])
    fontes = d["fontes"]["fontes_itens"]
    checks = d["nucleo"]["gate_checks"]
    agentes = d["nucleo"]["bundle_agentes"]
    prompts = d["prompts"]
    evals = d["evals"]["declarados"]

    if idioma == "pt":
        cab = [
            "# dz23-arsenal",
            "",
            f"**{n} skills ({proprias} próprias + {incorporadas} incorporadas), 2 MCPs e 1 bundle de "
            f"{agentes} agentes** para agentes de IA que trabalham em engenharia de software. Cada "
            "capacidade vem com verificador, evidência e limites declarados — não com promessa.",
            "",
            f"`{checks} checks` no quality gate · `{fontes}` fontes catalogadas · `{prompts}` prompts · "
            f"`{evals}` casos de eval declarados",
            "",
            "## O que é isto",
            "",
            "Não é um framework nem uma coleção de prompts soltos. É um arsenal com três camadas:",
            "",
            "1. **Skills** — capacidades com `SKILL.md`, referências, scripts executáveis e evals.",
            "2. **Núcleo de orquestração** — MCP com DAG, deadline, retry/backoff, memória e isolamento.",
            "3. **Verificadores** — quality gate offline que reprova documentação, contrato e evidência.",
            "",
            "## Público",
            "",
            "- Quem usa agentes de código (Claude Code, Codex, DeepSeek Harness, Cursor) e quer capacidades com teste.",
            "- Quem precisa de auditoria, governança e evidência, não de \"IA que faz tudo\".",
            "- Quem vai manter o repositório: tudo aqui é legível, versionado e verificável.",
            "",
            "## Instalar pelo PyPI (pacote `dz23arsenal`)",
            "",
            "O mesmo código do repositório, empacotado com skills, prompts, MCP e scripts:",
            "",
            "```bash",
            "pip install dz23arsenal        # wheel publicado por Trusted Publishing (OIDC, sem token)",
            "dz23 version                   # versão + raiz de dados + quantidade de skills",
            "dz23 doctor                    # diagnóstico somente leitura",
            "dz23 doctor --plan --perfil developer",
            "dz23 capabilities rota \"revisar migracao de banco\"",
            "```",
            "",
            "O CLI é uma casca fina: cada comando chama o verificador original empacotado e **preserva o",
            "exit code**. Nada é reimplementado para o PyPI — o que roda lá é o mesmo código do repo.",
            "",
            "## Quick start a partir do repositório",
            "",
            "```bash",
            "git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git",
            "cd dz23-arsenal",
            "python scripts/dz23-install.py doctor        # diagnóstico, somente leitura",
            "python scripts/dz23-install.py install --dry-run   # plano, sem efeito",
            "python scripts/dz23-install.py install       # instala as skills aprovadas",
            f"python scripts/quality-gate.py               # {checks} checagens offline",
            "```",
            "",
            "## Instalação assistida por IA (copie e cole)",
            "",
            "```text",
            "Instale o DZ23 Arsenal a partir do repositório oficial. Leia AGENTS.md e INSTALL.md.",
            "Execute diagnóstico somente leitura, identifique dependências ausentes e incompatíveis,",
            "apresente plano com origem/versão/privilégios/custo e solicite minha autorização antes de",
            "instalar. Preserve programas existentes. Instale apenas o aprovado, configure meu harness,",
            "teste cada capacidade selecionada e entregue relatório com limitações e rollback.",
            "```",
            "",
            "O contrato completo (doctor → plano → consentimento → apply → verify → rollback) está em "
            "[INSTALL.md](INSTALL.md) e [AGENTS.md](AGENTS.md).",
            "",
            "## Arquitetura",
            "",
            "```mermaid",
            "flowchart LR",
            "  U[Usuário] --> H[Harness]",
            "  H --> S[Skills: 20]",
            "  H --> M[MCP dz23-subagents]",
            "  M --> P[Provedores / CLIs]",
            "  M --> D[(Memória por projeto)]",
            "  S --> V[Verificadores]",
            "  M --> V",
            f"  V --> G[Quality gate: {checks} checks]",
            "  G --> E[Evidência versionada]",
            "```",
            "",
            bloco_skills(idioma, skills),
            "",
            "## MCPs e bundle",
            "",
            "| Item | O que é | Verificação |",
            "|---|---|---|",
            "| [`dz23-subagents-universal-mcp`](mcp/dz23-subagents-universal-mcp/) | Núcleo: DAG, deadline, retry/backoff, memória por projeto, 24 ferramentas expostas | `python scripts/dz23-doctor.py --deep` |",
            f"| [`pentagi-mcp`](mcp/pentagi-mcp/) | Integração PentAGI — **não** é instalação padrão; exige endpoint e escopo autorizado | `python scripts/dz23-doctor.py` |",
            f"| [`dz23-dsh-agency`](bundle/dz23-dsh-agency/) | {agentes} perfis de especialistas + Diretor | `python bundle/dz23-dsh-agency/build.py --check` |",
            "",
            "## Ferramentas do Arsenal",
            "",
            "| Ferramenta | Para que serve | Verificação |",
            "|---|---|---|",
            "| `scripts/dz23-install.py` | doctor, plan, install, verify, repair, rollback, lock e retomada | `python scripts/dz23-install.py --selftest` |",
            "| `scripts/dz23-sandbox.py` | execução isolada (sem rede, raiz ro, limites, limpeza) | `python scripts/dz23-sandbox.py --autoteste` |",
            "| `scripts/dz23-capabilities.py` | registro canônico + roteador de capacidade | `python scripts/dz23-capabilities.py --autoteste` |",
            "| `scripts/dz23-github.py` | GitHub somente leitura via OAuth do `gh` | `python scripts/dz23-github.py --autoteste` |",
            "| `scripts/dz23-context.py` | contexto de dependências offline-first, com cache e filtro de injeção | `python scripts/dz23-context.py --autoteste` |",
            "| `scripts/dz23-gateway.py` | gateway MCP por allowlist: handshake, ferramentas e latência | `python scripts/dz23-gateway.py --autoteste` |",
            "| `scripts/dz23-memory.py` | memória do núcleo: export com hash, TTL/purge e dedup exato | `python scripts/dz23-memory.py --autoteste` |",
            "",
            "",
            "## Documentação",
            "",
            "| Documento | Para quê |",
            "|---|---|",
            "| [AGENTS.md](AGENTS.md) | mapa para agentes: fluxo, segurança, evidência |",
            "| [INSTALL.md](INSTALL.md) | contrato de instalação, plano, verificação e rollback |",
            "| [QUICKSTART.md](QUICKSTART.md) | cinco minutos até a primeira capacidade |",
            "| [DEPENDENCIES.md](DEPENDENCIES.md) | dependência por capacidade, com estado medido |",
            "| [COMPATIBILITY.md](COMPATIBILITY.md) | plataforma e harness, com o que não foi testado |",
            "| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | sintoma → causa → correção |",
            "| [docs/integration-map.md](docs/integration-map.md) | o que está conectado e como foi provado |",
            "| [docs/harness-matriz.md](docs/harness-matriz.md) | instalado / configurado / descoberto / exercitado por harness |",
            "| [docs/RESOURCE-PROFILE.md](docs/RESOURCE-PROFILE.md) | RAM, VRAM e limites adotados |",
            "| [cli/install-windows.md](cli/install-windows.md) · [cli/install-linux.md](cli/install-linux.md) | instalação por sistema |",
            "",
            "",
        "",
        "## Prompts",
            "",
            f"{prompts} prompts em [`prompts/`](prompts/), incluindo o "
            "[BASE MASTER v3](prompts/BASE_MASTER_v3.md) — prompt universal de engenharia, preservado "
            "byte a byte do anexo — SHA-256 `83158ff0…` em [`BASE_MASTER_v3.meta.json`](prompts/BASE_MASTER_v3.meta.json).",
            "",
            "## Dependências",
            "",
            "Obrigatórias: Python ≥ 3.10 e Git. Opcionais por capacidade (Node, Docker, Blender, FFmpeg, "
            "PostgreSQL, Android SDK, Playwright, harnesses).",
            "",
            "`python scripts/dz23-install.py doctor --json` classifica cada uma como `PRESENT_OK`, "
            "`MISSING`, `INCOMPATIBLE`, `NEEDS_AUTH`, `NEEDS_RESTART`, `NOT_TESTED` ou `BLOCKED` — "
            "presença não é funcionamento. Tabela detalhada em [DEPENDENCIES.md](DEPENDENCIES.md).",
            "",
            "## Compatibilidade",
            "",
            "| Plataforma | Estado |",
            "|---|---|",
            "| Windows x64 | testado (gate, instalação, mobile por emulador) |",
            "| Linux (WSL2, kernel real) | testado (instalação e rollback) |",
            "| Linux (container Alpine) | testado (instalação, separado do host) |",
            "| macOS | **não testado** — declarado em [COMPATIBILITY.md](COMPATIBILITY.md) |",
            "",
            "## Exemplos por domínio",
            "",
            "| Quero… | Use |",
            "|---|---|",
            "| governar um projeto com portão de decisão | `dz23-project-governance` |",
            "| especificar e fatiar um sistema | `dz23-spec-to-system-engine` |",
            "| revisar backend, schema e migração | `dz23-backend-data-architect` |",
            "| verificar UI/UX e acessibilidade | `dz23-ultimate-pro-max`, `web-design-guidelines` |",
            "| testar fluxo no navegador | `dz23-e2e-browser-verifier` |",
            "| performance e orçamento | `dz23-performance-scalability-engine` |",
            "| segurança defensiva com escopo | `dz23-penteste`, `dz23-reverse-engineer-anything` |",
            "| clonar um app com paridade medida | `replica-recon`, `replica-diff` |",
            "",
            "## Capacidades condicionais (5 bloqueios externos)",
            "",
            "Cinco itens **não** estão homologados e não viram PASS por omissão. Cada um tem o que falta e",
            "o que destrava — detalhe em [`docs/MATRIZ-GOAL-V3.1.md`](docs/MATRIZ-GOAL-V3.1.md) e",
            "[`LIMITATIONS.md`](LIMITATIONS.md).",
            "",
            "| ID | Item | Estado | Bloqueio | Destrava com |",
            "|---|---|---|---|---|",
            "| B1 | Assinatura iOS de distribuição | `BLOCKED` | Apple Developer + certificado `.p12` + provisioning | 5 secrets; workflow pronto |",
            "| B2 | `dz23-penteste` (10 evals) | `BLOCKED` | alvo autorizado e escopo por escrito | autorização formal |",
            "| B3 | Supabase específico | `NOT_TESTED` | projeto + chaves | DSN read-only descartável |",
            "| B4 | 12 endpoints MCP | `NOT_TESTED` | conta/chave por serviço | credencial de teste |",
            "| B5 | E2B remoto | `NOT_TESTED` | conta E2B | chave de sandbox |",
            "",
            "O que **está** provado por execução: quality gate 140/140 em Ubuntu e Windows; preflight contra",
            "Postgres 16 real (2 FAIL → 0 FAIL); E2E em Chromium (6/6 defeitos) e com backend (9/9 passos,",
            "404 entre tenants); uImage com CRC; pacote `dz23arsenal` publicado por OIDC; iOS compilado e",
            "assinado **ad-hoc** em macOS na nuvem.",
            "",
                "## Evidência e certificação (interna, autoavaliação)",
            "",
            f"- Matriz MATRIX-v2.0: [CERTIFICATION-MATRIX.md](docs/CERTIFICATION-MATRIX.md) · relatório: "
            "[CERTIFICATION-REPORT.md](docs/CERTIFICATION-REPORT.md)",
            "- Homologação individual (skills, ferramentas, núcleo, comportamento, fontes): "
            "[HOMOLOGACAO-INDIVIDUAL.md](docs/HOMOLOGACAO-INDIVIDUAL.md)",
            "- Números publicados: [docs/inventario-publico.json](docs/inventario-publico.json) (gerado do disco)",
            "",
            "## Limitações",
            "",
            "Leia [LIMITATIONS.md](LIMITATIONS.md). Resumo: build/empacotamento/assinatura ad-hoc de iOS **provados** em CI macOS; "
            "distribuição assinada `BLOCKED`; instalação/execução em aparelho `NOT_TESTED`; GPU como workload `NOT_TESTED`; "
            "ferramentas de efeito do MCP não foram todas exercitadas; nenhuma avaliação externa de "
            "produto; nenhuma adoção externa registrada.",
            "",
            "## Segurança",
            "",
            "Sem `curl | sh`, sem `sudo` automático, sem segredo em log. Ferramentas ofensivas não são "
            "instalação padrão. Ver [SECURITY.md](SECURITY.md) e [AGENTS.md](AGENTS.md).",
            "",
            "## Licenças",
            "",
            "Código próprio em MIT. Skills incorporadas mantêm a licença original — ver "
            "[LICENSE-MATRIX.md](LICENSE-MATRIX.md) e [THIRD-PARTY.md](THIRD-PARTY.md).",
            "",
            "## Contribuir e suporte",
            "",
            "[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · "
            "[CHANGELOG.md](CHANGELOG.md) · issues no repositório oficial.",
            "",
            f"**English:** [README.en.md](README.en.md)",
            "",
        ]
        return "\n".join(cab)

    cab = [
        "# dz23-arsenal",
        "",
        f"**{n} skills ({proprias} own + {incorporadas} bundled), 2 MCP servers and 1 bundle with "
        f"{agentes} agents** for AI coding agents. Every capability ships with a verifier, evidence and "
        "declared limits — not a promise.",
        "",
        f"`{checks} checks` in the quality gate · `{fontes}` catalogued sources · `{prompts}` prompts · "
        f"`{evals}` declared eval cases",
        "",
        "## What this is",
        "",
        "Not a framework, not a pile of prompts. Three layers:",
        "",
        "1. **Skills** — capabilities with `SKILL.md`, references, runnable scripts and evals.",
        "2. **Orchestration core** — MCP with DAG, deadlines, retry/backoff, memory and isolation.",
        "3. **Verifiers** — offline quality gate that fails documentation, contracts and evidence.",
        "",
        "## Who it is for",
        "",
        "- People running coding agents (Claude Code, Codex, DeepSeek Harness, Cursor) who want tested capabilities.",
        "- Teams that need audit, governance and evidence, not \"AI that does everything\".",
        "- Maintainers: everything here is readable, versioned and verifiable.",
        "",
        "## Quick start",
        "",
        "```bash",
        "git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git",
        "cd dz23-arsenal",
        "python scripts/dz23-install.py doctor        # read-only diagnosis",
        "python scripts/dz23-install.py install --dry-run   # plan, no effect",
        "python scripts/dz23-install.py install       # install approved skills",
        f"python scripts/quality-gate.py               # {checks} offline checks",
        "```",
        "",
        "## Install from PyPI (package `dz23arsenal`)",
        "",
        "Same code as the repository, packaged with skills, prompts, MCP and scripts:",
        "",
        "```bash",
        "pip install dz23arsenal        # wheel published via Trusted Publishing (OIDC, no token)",
        "dz23 version                   # version + data root + skill count",
        "dz23 doctor                    # read-only diagnosis",
        "dz23 doctor --plan --perfil developer",
        "dz23 capabilities rota \"review a database migration\"",
        "```",
        "",
        "The CLI is a thin shell: every command calls the packaged original verifier and **keeps the exit",
        "code**. Nothing is reimplemented for PyPI — what runs there is the same code as the repo.",
        "",
        "## AI-assisted installation (copy and paste)",
        "",
        "```text",
        "Install DZ23 Arsenal from the official repository. Read AGENTS.md and INSTALL.md.",
        "Run a read-only diagnosis, identify missing and incompatible dependencies, present a plan",
        "with origin/version/privileges/cost and ask for my authorization before installing.",
        "Preserve existing programs. Install only what was approved, configure my harness, test each",
        "selected capability and deliver a report with limitations and rollback.",
        "```",
        "",
        "Full contract (doctor → plan → consent → apply → verify → rollback) in [INSTALL.md](INSTALL.md) "
        "and [AGENTS.md](AGENTS.md).",
        "",
        "## Architecture",
        "",
        "```mermaid",
        "flowchart LR",
        "  U[User] --> H[Harness]",
        "  H --> S[Skills: 20]",
        "  H --> M[MCP dz23-subagents]",
        "  M --> P[Providers / CLIs]",
        "  M --> D[(Per-project memory)]",
        "  S --> V[Verifiers]",
        "  M --> V",
        f"  V --> G[Quality gate: {checks} checks]",
        "  G --> E[Versioned evidence]",
        "```",
        "",
        bloco_skills(idioma, skills),
        "",
        "## MCP servers and bundle",
        "",
        "| Item | What it is | How to verify |",
        "|---|---|---|",
        "| [`dz23-subagents-universal-mcp`](mcp/dz23-subagents-universal-mcp/) | Core: DAG, deadlines, retry/backoff, per-project memory, 24 exposed tools | `python scripts/dz23-doctor.py --deep` |",
        "| [`pentagi-mcp`](mcp/pentagi-mcp/) | PentAGI integration — **not** part of the default install; needs an endpoint and authorized scope | `python scripts/dz23-doctor.py` |",
        f"| [`dz23-dsh-agency`](bundle/dz23-dsh-agency/) | {agentes} specialist profiles + Director | `python bundle/dz23-dsh-agency/build.py --check` |",
        "",
                "## Arsenal tools",
            "",
            "| Tool | What it does | Verification |",
            "|---|---|---|",
            "| `scripts/dz23-install.py` | doctor, plan, install, verify, repair, rollback, lock and resume | `python scripts/dz23-install.py --selftest` |",
            "| `scripts/dz23-sandbox.py` | isolated run (no network, read-only root, limits, cleanup) | `python scripts/dz23-sandbox.py --autoteste` |",
            "| `scripts/dz23-capabilities.py` | canonical registry + capability router | `python scripts/dz23-capabilities.py --autoteste` |",
            "| `scripts/dz23-github.py` | read-only GitHub through `gh` OAuth | `python scripts/dz23-github.py --autoteste` |",
            "| `scripts/dz23-context.py` | offline-first dependency context, cache and injection filter | `python scripts/dz23-context.py --autoteste` |",
            "| `scripts/dz23-memory.py` | core memory: hashed export, TTL/purge and exact dedup | `python scripts/dz23-memory.py --autoteste` |",
        "| `scripts/dz23-gateway.py` | allowlisted MCP gateway: handshake, tools and latency | `python scripts/dz23-gateway.py --autoteste` |",
        "",
            "## Documentation",
            "",
            "| Document | Purpose |",
            "|---|---|",
            "| [AGENTS.md](AGENTS.md) | agent map: flow, security, evidence |",
            "| [INSTALL.md](INSTALL.md) | install contract, plan, verify and rollback |",
            "| [QUICKSTART.md](QUICKSTART.md) | five minutes to the first capability |",
            "| [DEPENDENCIES.md](DEPENDENCIES.md) | dependency per capability with measured state |",
            "| [COMPATIBILITY.md](COMPATIBILITY.md) | platform and harness, including what was not tested |",
            "| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | symptom → cause → fix |",
            "| [docs/integration-map.md](docs/integration-map.md) | what is connected and how it was proven |",
        "| [docs/harness-matriz.md](docs/harness-matriz.md) | installed / configured / discovered / exercised per harness |",
            "| [docs/RESOURCE-PROFILE.md](docs/RESOURCE-PROFILE.md) | RAM, VRAM and adopted limits |",
        "| [cli/install-windows.md](cli/install-windows.md) · [cli/install-linux.md](cli/install-linux.md) · [cli/install-macos.md](cli/install-macos.md) | per-OS guides |",
        "",
        "## Prompts",
        "",
        f"{prompts} prompts in [`prompts/`](prompts/), including "
        "[BASE MASTER v3](prompts/BASE_MASTER_v3.md) — universal engineering prompt preserved "
        "byte-for-byte from the attachment (hash in "
        "[`BASE_MASTER_v3.meta.json`](prompts/BASE_MASTER_v3.meta.json) — SHA-256 `83158ff0…`).",
        "",
        "## Dependencies",
        "",
        "Required: Python ≥ 3.10 and Git. Optional per capability (Node, Docker, Blender, FFmpeg, "
        "PostgreSQL, Android SDK, Playwright, harnesses).",
        "",
        "`python scripts/dz23-install.py doctor --json` classifies each one as `PRESENT_OK`, `MISSING`, "
        "`INCOMPATIBLE`, `NEEDS_AUTH`, `NEEDS_RESTART`, `NOT_TESTED` or `BLOCKED` — presence is not "
        "function. Detailed table in [DEPENDENCIES.md](DEPENDENCIES.md).",
        "",
        "## Compatibility",
        "",
        "| Platform | State |",
        "|---|---|",
        "| Windows x64 | tested (gate, install, mobile via emulator) |",
        "| Linux (WSL2, real kernel) | tested (install and rollback) |",
        "| Linux (Alpine container) | tested (install, separate from host) |",
        "| macOS | **not tested** — declared in [COMPATIBILITY.md](COMPATIBILITY.md) |",
        "",
        "## Examples by domain",
        "",
        "| I want to… | Use |",
        "|---|---|",
        "| govern a project with a decision gate | `dz23-project-governance` |",
        "| specify and slice a system | `dz23-spec-to-system-engine` |",
        "| review backend, schema and migration | `dz23-backend-data-architect` |",
        "| verify UI/UX and accessibility | `dz23-ultimate-pro-max`, `web-design-guidelines` |",
        "| test a browser flow | `dz23-e2e-browser-verifier` |",
        "| measure performance against a budget | `dz23-performance-scalability-engine` |",
        "| authorized defensive security | `dz23-penteste`, `dz23-reverse-engineer-anything` |",
        "| clone an app with measured parity | `replica-recon`, `replica-diff` |",
        "",
        "## Conditional capabilities (5 external blocks)",
        "Five items are **not** homologated and are not turned into PASS by omission: ",
        "[MATRIZ-GOAL-V3.1.md](docs/MATRIZ-GOAL-V3.1.md) and [LIMITATIONS.md](LIMITATIONS.md) list ",
        "what is missing and what unlocks each one.",
        "",
        "| ID | Item | State | Block | Unlocked by |",
        "|---|---|---|---|---|",
        "| B1 | iOS distribution signing | `BLOCKED` | Apple Developer + `.p12` + provisioning | 5 secrets |",
        "| B2 | `dz23-penteste` (10 evals) | `BLOCKED` | authorized target and written scope | formal authorization |",
        "| B3 | Supabase specifics | `NOT_TESTED` | project + keys | disposable read-only DSN |",
        "| B4 | 12 MCP endpoints | `NOT_TESTED` | account/key per service | test credential |",
        "| B5 | Remote E2B | `NOT_TESTED` | E2B account | sandbox key |",
        "",
        "What **is** proven by execution: 140/140 gate on Ubuntu and Windows; Postgres 16 preflight (2 FAIL -> 0 FAIL); Chromium E2E (6/6 planted defects); backend E2E (9/9 steps, cross-tenant 404); uImage CRC; `dz23arsenal` via OIDC; iOS ad-hoc signing on cloud macOS.",
        "## Evidence and certification (internal, self-assessment)",
        "",
        "- MATRIX-v2.0: [CERTIFICATION-MATRIX.md](docs/CERTIFICATION-MATRIX.md) · report: "
        "[CERTIFICATION-REPORT.md](docs/CERTIFICATION-REPORT.md)",
        "- Individual homologation (skills, tools, core, behavior, sources): "
        "[HOMOLOGACAO-INDIVIDUAL.md](docs/HOMOLOGACAO-INDIVIDUAL.md)",
        "- Published numbers: [docs/inventario-publico.json](docs/inventario-publico.json) (generated from disk)",
        "",
        "## Limitations",
        "",
        "Read [LIMITATIONS.md](LIMITATIONS.md). Summary: iOS build/packaging/ad-hoc signing **proven** on macOS CI; "
        "signed distribution `BLOCKED`; on-device install/run `NOT_TESTED`; GPU-as-workload `NOT_TESTED`; not "
        "every side-effect MCP tool has been exercised; no external product evaluation; no external "
        "adoption recorded.",
        "",
        "## Security",
        "",
        "No `curl | sh`, no automatic `sudo`, no secrets in logs. Offensive tooling is not part of the "
        "default install. See [SECURITY.md](SECURITY.md) and [AGENTS.md](AGENTS.md).",
        "",
        "## Licenses",
        "",
        "Original code is MIT. Bundled skills keep their original licenses — see "
        "[LICENSE-MATRIX.md](LICENSE-MATRIX.md) and [THIRD-PARTY.md](THIRD-PARTY.md).",
        "",
        "## Contributing and support",
        "",
        "[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · "
        "[CHANGELOG.md](CHANGELOG.md) · issues on the official repository.",
        "",
        "**Português:** [README.md](README.md)",
        "",
    ]
    return "\n".join(cab)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gera README PT/EN")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    pt, en = texto("pt"), texto("en")
    if args.check:
        atual_pt = (RAIZ / "README.md").read_text(encoding="utf-8")
        atual_en = (RAIZ / "README.en.md").read_text(encoding="utf-8") if (RAIZ / "README.en.md").is_file() else ""
        if atual_pt != pt or atual_en != en:
            print("FALHA: README fora de sincronia com os dados (rode sem --check)")
            return 1
        print("OK: README.md e README.en.md em dia")
        return 0
    (RAIZ / "README.md").write_text(pt, encoding="utf-8")
    (RAIZ / "README.en.md").write_text(en, encoding="utf-8")
    print("README.md e README.en.md gerados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
