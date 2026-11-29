#!/usr/bin/env python3
"""gera-inventario-publico.py -- números medidos para README, catálogo e docs (GOAL Publicação §2/§4).

O README atual mistura 20, 10, 18, 7 e 73/144. Nenhum desses números é derivado: foram escritos à mão
em épocas diferentes. Este script mede o disco e grava `docs/inventario-publico.json`, que passa a ser
a fonte dos números publicados.

Mede: skills (próprias x incorporadas), MCPs, bundle, fontes de catálogo, evals declarados e
executados, testes do núcleo, checks do gate, agentes do bundle, prompts, scripts e referências.

Nada é instalado, nada sai para a rede. Uso:
    python scripts/gera-inventario-publico.py [--json]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "docs" / "inventario-publico.json"
PACOTE = RAIZ / "mcp" / "dz23-subagents-universal-mcp"


def _json(p: Path, padrao=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return padrao


def mede_skills() -> dict:
    proprio, incorporado = [], []
    for d in sorted(p for p in (RAIZ / "skills").iterdir() if p.is_dir()):
        meta = _json(d / "SKILL.md", None)
        entrada = {"nome": d.name, "versao": (d / "VERSION").read_text(encoding="utf-8").strip()
                   if (d / "VERSION").is_file() else None,
                   "skill_md": (d / "SKILL.md").is_file(),
                   "referencias": len(list((d / "references").glob("*.md"))) if (d / "references").is_dir() else 0,
                   "scripts": len([x for x in (d / "scripts").glob("*") if x.is_file()]) if (d / "scripts").is_dir() else 0,
                   "evals": bool((d / "evals" / "evals.json").is_file())}
        (proprio if d.name.startswith("dz23-") else incorporado).append(entrada)
    return {"total": len(proprio) + len(incorporado), "proprias": proprio, "incorporadas": incorporado}


def mede_evals() -> dict:
    declarados = executados = 0
    por_skill = {}
    for d in sorted(p for p in (RAIZ / "skills").iterdir() if p.is_dir()):
        arq = d / "evals" / "evals.json"
        if not arq.is_file():
            continue
        dados = _json(arq, {})
        casos = dados.get("casos") or dados.get("cases") or (dados if isinstance(dados, list) else [])
        n = len(casos) if isinstance(casos, list) else 0
        declarados += n
        por_skill[d.name] = n
    p = subprocess.run([sys.executable, "scripts/run-evals.py", "--report"], cwd=str(RAIZ),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"declarados": declarados, "por_skill": por_skill,
            "relatorio_exit": p.returncode, "relatorio_trecho": (p.stdout or p.stderr or "")[-400:]}


def mede_fontes() -> dict:
    f = _json(RAIZ / "docs" / "fontes-externas.json", {}) or {}
    catalogo = sorted((RAIZ / "catalog").glob("*.md")) if (RAIZ / "catalog").is_dir() else []
    return {"fontes_externas_total": f.get("total"), "fontes_itens": len(f.get("itens", [])),
            "catalog_arquivos": len(catalogo)}


def mede_nucleo() -> dict:
    pkg = _json(PACOTE / "package.json", {}) or {}
    testes = len(list((PACOTE / "test").glob("*.test.js")))
    contagem = _json(RAIZ / ".gate-contagem", {}) or {}
    return {"versao_pacote": pkg.get("version"), "arquivos_de_teste": testes,
            "gate_checks": contagem.get("total"),
            "bundle_agentes": len(list((RAIZ / "bundle" / "dz23-dsh-agency" / "agents").glob("*.txt")))
            if (RAIZ / "bundle" / "dz23-dsh-agency" / "agents").is_dir() else None}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="inventário público medido")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    skills = mede_skills()
    dados = {
        "schema": 1,
        "medido_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(RAIZ), capture_output=True, text=True).stdout.strip(),
        "skills": skills,
        "evals": mede_evals(),
        "fontes": mede_fontes(),
        "nucleo": mede_nucleo(),
        "prompts": len([x for x in (RAIZ / "prompts").glob("*.md") if x.name != "README.md"])
        if (RAIZ / "prompts").is_dir() else 0,
        "scripts": len([x for x in (RAIZ / "scripts").glob("*") if x.is_file()]),
        "mcps": sorted(p.name for p in (RAIZ / "mcp").iterdir() if p.is_dir()) if (RAIZ / "mcp").is_dir() else [],
        "bundles": sorted(p.name for p in (RAIZ / "bundle").iterdir() if p.is_dir()) if (RAIZ / "bundle").is_dir() else [],
    }
    SAIDA.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    dados["sha256"] = hashlib.sha256(SAIDA.read_bytes()).hexdigest()
    if args.json:
        print(json.dumps(dados, indent=2, ensure_ascii=False))
    else:
        print(f"skills: {skills['total']} ({len(skills['proprias'])} próprias + {len(skills['incorporadas'])} incorporadas)")
        print(f"evals declarados: {dados['evals']['declarados']} · fontes: {dados['fontes']['fontes_itens']} "
              f"(catálogo {dados['fontes']['catalog_arquivos']} arquivos)")
        print(f"núcleo: pacote {dados['nucleo']['versao_pacote']} · {dados['nucleo']['arquivos_de_teste']} arquivos de teste · "
              f"gate {dados['nucleo']['gate_checks']} · bundle {dados['nucleo']['bundle_agentes']} agentes")
        print(f"prompts {dados['prompts']} · scripts {dados['scripts']} · MCPs {len(dados['mcps'])} · bundles {len(dados['bundles'])}")
        print(f"inventário: {SAIDA.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
