#!/usr/bin/env python3
"""gera-dependencias.py -- DEPENDENCIES.md a partir do inventário medido (GOAL Publicação §11).

Cada linha responde: o que é, por que importa, versão mínima, como verificar, quem usa e **qual o
estado medido nesta máquina**. O estado vem de `docs/inventario-publico.json` e do doctor, não de
memória; onde não foi medido, escreve `NOT_TESTED`.

Uso:
    python scripts/gera-dependencias.py [--check]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALVO = RAIZ / "DEPENDENCIES.md"
INV = RAIZ / "docs" / "inventario-publico.json"

# programa -> (para que serve, skills/capacidades que dependem dele)
USO = {
    "python": ("runtime do instalador, doctor, quality gate e scripts das skills", "todas"),
    "git": ("clonagem, histórico e verificadores de diff", "todas + dz23-project-governance"),
    "node": ("núcleo MCP, Playwright e ferramentas JS", "MCP dz23-subagents, dz23-e2e-browser-verifier"),
    "npm": ("instalação de dependências do MCP pentagi", "mcp/pentagi-mcp"),
    "pnpm": ("alternativa ao npm em alguns ambientes", "opcional"),
    "go": ("compilação de ferramentas que exigem Go", "opcional (nenhuma skill obrigatória)"),
    "pwsh": ("scripts PowerShell do repositório", "install-all.ps1, verify-cli.ps1"),
    "rg": ("busca rápida em verificadores", "quality gate, dz23-codebase-cartographer"),
    "jq": ("consulta JSON em scripts shell", "opcional"),
    "curl": ("verificação de URLs e APIs", "verifica-fontes.py"),
    "docker": ("isolamento, imagem do núcleo e serviços descartáveis", "MCP dz23-subagents (perfil container)"),
    "psql": ("pré-produção Postgres", "dz23-postgres-prod-preflight"),
    "blender": ("3D e multimídia headless", "arte 3D / blender-asset"),
    "ffmpeg": ("vídeo e áudio", "multimídia"),
    "adb": ("Android real ou emulado", "cenário mobile"),
}


def sanitiza(cmd: str) -> str:
    """Documento público não carrega caminho da máquina do proprietário (GOAL §13)."""
    s = cmd.replace(str(RAIZ), ".")
    s = re.sub(r"[A-Za-z]:\\[^\s\"]*python(\.exe)?", "python", s)
    s = re.sub(r"[A-Za-z]:\\[^\s\"]*", "<caminho>", s)
    s = re.sub(r"/[^\s\"]*/python3?(\.exe)?", "python", s)
    # qualquer caminho de interpretador vira "python" (inclui .venv relativo)
    s = re.sub(r"[^\s`]*python3?(\.exe)?", "python", s)
    return s


def doctor() -> dict:
    spec = importlib.util.spec_from_file_location("dz23_doctor", RAIZ / "scripts" / "dz23-doctor.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    programas = [mod.classifica_programa(p) for p in mod.PROGRAMAS]
    extras = [mod.checa_docker_engine()]
    harnesses = [mod.classifica_harness(h) for h in mod.HARNESSES]
    return {"programas": programas, "extras": extras, "harnesses": harnesses}


def texto() -> str:
    d = doctor()
    inv = json.loads(INV.read_text(encoding="utf-8")) if INV.is_file() else {}
    linhas = [
        "# Dependências — dz23-arsenal",
        "",
        "> Gerado por `scripts/gera-dependencias.py`. **Não editar à mão.**",
        "> Estado medido vem do `doctor` no momento da geração; onde não houve medição, o estado é `NOT_TESTED`.",
        "",
        "## Regra",
        "",
        "**Presença não é funcionamento.** `docker` no PATH com engine morta é `NEEDS_RESTART`. `blender`",
        "instalado sem render é `PRESENT_OK` para o binário e `NOT_TESTED` para a capacidade.",
        "",
        "## Obrigatórias",
        "",
        "| Programa | Para que serve | Mínimo | Verificar | Estado medido |",
        "|---|---|---|---|---|",
    ]
    for p in d["programas"]:
        if not p.get("obrigatorio"):
            continue
        uso = USO.get(p["id"], ("—", "—"))[0]
        linhas.append(f"| {p['rotulo']} | {uso} | — | `{sanitiza(p['comando'])}` | {p['classificacao']}"
                      + (f" ({p['versao']})" if p.get("versao") else "") + " |")
    linhas += ["", "## Opcionais por capacidade", "",
               "| Programa | Para que serve | Quem usa | Verificar | Estado medido |", "|---|---|---|---|---|"]
    for p in d["programas"]:
        if p.get("obrigatorio"):
            continue
        uso, quem = USO.get(p["id"], ("—", "—"))
        linhas.append(f"| {p['rotulo']} | {uso} | {quem} | `{sanitiza(p['comando'])}` | {p['classificacao']}"
                      + (f" ({p['versao']})" if p.get("versao") else "") + " |")
    for e in d["extras"]:
        linhas.append(f"| {e['rotulo']} | serviço que precisa estar ativo | MCP e isolamento | `{sanitiza(e['comando'])}` | "
                      f"{e['classificacao']}{(' (' + e['versao'] + ')') if e.get('versao') else ''} |")
    linhas += ["", "## Harnesses (agentes)", "",
               "| Harness | Como verificar | Estado medido | Observação |", "|---|---|---|---|"]
    for h in d["harnesses"]:
        linhas.append(f"| {h['rotulo']} | `{h['id']} --version` | {h['classificacao']}"
                      + (f" ({h['versao']})" if h.get("versao") else "") + f" | {h.get('detalhe', '')} |")
    linhas += [
        "",
        "## Como instalar sem quebrar nada",
        "",
        "1. `python scripts/dz23-install.py doctor --json` — descubra o que falta.",
        "2. Instale **só o que a skill escolhida exige**, pelo gerenciador oficial do seu sistema.",
        "3. Rode o doctor de novo: o estado tem de mudar de `MISSING` para `PRESENT_OK`.",
        "4. Se a skill continuar `BLOCKED_BY_EXTERNAL_DEPENDENCY`, o problema é de serviço (engine, auth, rede), não de binário.",
        "",
        "O repositório **não instala dependências de sistema automaticamente** — nem com `sudo`, nem com",
        "`curl | sh`. O instalador copia skills; dependência é decisão sua, com plano aprovado.",
        "",
        f"> Inventário medido: `docs/inventario-publico.json` (commit {inv.get('commit', '?')[:12]}).",
        "",
    ]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="gera DEPENDENCIES.md")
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
            print("FALHA: DEPENDENCIES.md fora de sincronia (estado do ambiente mudou?)")
            return 1
        print("OK: DEPENDENCIES.md em dia")
        return 0
    ALVO.write_text(gerado, encoding="utf-8")
    print(f"DEPENDENCIES.md gerado ({len(gerado.splitlines())} linhas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
