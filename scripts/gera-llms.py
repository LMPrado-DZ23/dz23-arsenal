#!/usr/bin/env python3
"""gera-llms.py -- llms.txt com links canônicos absolutos (GOAL Publicação §6).

`llms.txt` serve para um agente descobrir o repositório sem indexação: título, descrição curta e links
absolutos canônicos para os arquivos que importam. Aqui ele é **gerado** do inventário e dos
`SKILL.md`, para não envelhecer como o README envelheceu.

Honestidade sobre o formato: `llms.txt` é convenção de comunidade, não garantia de que todo harness lê.
O que cada harness lê está documentado em `docs/harness-integration.md`.

Uso:
    python scripts/gera-llms.py [--check]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INV = RAIZ / "docs" / "inventario-publico.json"
ALVO = RAIZ / "llms.txt"
BASE = "https://github.com/LMPrado-DZ23/dz23-arsenal/blob/main"


def inv() -> dict:
    return json.loads(INV.read_text(encoding="utf-8"))


def descricao_skill(skill: Path) -> str:
    texto = (skill / "SKILL.md").read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\n(.*?)\n---", texto, re.S)
    if not m:
        return ""
    fm = m.group(1)
    mm = re.search(r"^description:\s*(.+?)(?=\n[a-z-]+:|\Z)", fm, re.S | re.M)
    if not mm:
        return ""
    return re.sub(r"\s+", " ", mm.group(1).replace(">", "")).strip()


def texto() -> str:
    d = inv()
    skills = sorted(p for p in (RAIZ / "skills").iterdir() if p.is_dir())
    linhas = [
        "# dz23-arsenal",
        "",
        f"> {d['skills']['total']} skills ({len(d['skills']['proprias'])} próprias + "
        f"{len(d['skills']['incorporadas'])} incorporadas), 2 MCPs e 1 bundle de "
        f"{d['nucleo']['bundle_agentes']} agentes para engenharia de software com agentes de IA. "
        f"Quality gate com {d['nucleo']['gate_checks']} checks offline.",
        "",
        "## Comece por aqui",
        "",
        f"- [README]({BASE}/README.md): visão geral, quick start e catálogo",
        f"- [AGENTS.md]({BASE}/AGENTS.md): mapa para agentes, regras de segurança e política de evidência",
        f"- [INSTALL.md]({BASE}/INSTALL.md): doctor, plano, consentimento, apply, verify, rollback",
        f"- [DEPENDENCIES.md]({BASE}/DEPENDENCIES.md): dependências por capacidade e como verificar",
        f"- [LIMITATIONS.md]({BASE}/LIMITATIONS.md): o que não está provado",
        f"- [inventario-publico.json]({BASE}/docs/inventario-publico.json): números medidos do disco",
        "",
        "## Skills",
        "",
    ]
    for s in skills:
        desc = " ".join(descricao_skill(s).split())
        if desc.startswith("- "):
            desc = desc[2:]
        if len(desc) > 150:
            corte = desc[:150].rsplit(" ", 1)[0].rstrip(" ,.;:-")
            desc = (corte or desc[:147]) + "…"
        linhas.append(f"- [{s.name}]({BASE}/skills/{s.name}/SKILL.md): {desc}")
    linhas += [
        "",
        "## Núcleo e bundle",
        "",
        f"- [MCP dz23-subagents]({BASE}/mcp/dz23-subagents-universal-mcp/README.md): orquestração com DAG, deadline, retry e memória",
        f"- [MCP pentagi]({BASE}/mcp/pentagi-mcp/README.md): integração PentAGI (não é instalação padrão)",
        f"- [Bundle dz23-dsh-agency]({BASE}/bundle/dz23-dsh-agency/README.md): {d['nucleo']['bundle_agentes']} perfis de especialistas",
        "",
        "## Prompts",
        "",
        f"- [BASE MASTER v3]({BASE}/prompts/BASE_MASTER_v3.md): prompt universal de engenharia (hash em .meta.json)",
        "",
        "## Verificação",
        "",
        f"- [Quality gate]({BASE}/scripts/quality-gate.py): {d['nucleo']['gate_checks']} checks, offline",
        f"- [Doctor]({BASE}/scripts/dz23-doctor.py): diagnóstico somente leitura",
        f"- [Certificação]({BASE}/docs/CERTIFICATION-REPORT.md): nota e lacunas por requisito",
        f"- [Homologação individual]({BASE}/docs/HOMOLOGACAO-INDIVIDUAL.md): skills, ferramentas, núcleo, fontes",
        "",
        "## Nota de formato",
        "",
        "`llms.txt` é convenção de comunidade; não há garantia de que todo harness o leia. "
        "Descoberta local de skills usa `SKILL.md`; instruções para agentes usam `AGENTS.md`.",
        "",
    ]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gera llms.txt")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    gerado = texto()
    if args.check:
        atual = ALVO.read_text(encoding="utf-8") if ALVO.is_file() else ""
        if atual != gerado:
            print("FALHA: llms.txt fora de sincronia")
            return 1
        print("OK: llms.txt em dia")
        return 0
    ALVO.write_text(gerado, encoding="utf-8")
    print(f"llms.txt gerado ({len(gerado.splitlines())} linhas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
