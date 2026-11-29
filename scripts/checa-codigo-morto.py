#!/usr/bin/env python3
"""checa-codigo-morto.py -- dependência não usada e símbolo exportado sem uso (F5).

O §24 proíbe código morto como entrega, e o F5 pede detectá-lo **com teste negativo**. Duas classes,
as duas com falso positivo baixo o suficiente para não virar ruído:

1. dependência declarada no `package.json` e nunca importada no código do pacote;
2. símbolo exportado em `src/` e nunca referenciado — contando **uso em teste como uso**, porque um
   export consumido só pelo teste não está morto: está sob contrato.

Ponto de entrada (`bin`, `index.js`, `cli.js`, `mcp.js`) é isento: ele existe para ser chamado de fora,
e cobrar import interno dele é falso positivo por construção.

Uso:
    python scripts/checa-codigo-morto.py [--json]
    python scripts/checa-codigo-morto.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ENTRADAS = {"index.js", "cli.js", "mcp.js", "http.js", "core.js"}
IGNORAR = {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}

def _rel(p: Path) -> str:
    """Caminho relativo à raiz quando possível; fixture em diretório temporário não quebra."""
    try:
        return str(p.relative_to(RAIZ)).replace("\\", "/")
    except ValueError:
        return p.name


EXPORT = re.compile(r"^export\s+(?:async\s+)?(?:function|const|class|let)\s+([A-Za-z_$][\w$]*)", re.M)
IMPORT_DE = re.compile(r"from\s+['\"]\./([\w./-]+?)(?:\.js)?['\"]")


def arquivos_js(base: Path) -> list[Path]:
    saida = []
    for p in base.rglob("*"):
        if any(parte in IGNORAR for parte in p.parts):
            continue
        if p.is_file() and p.suffix in {".js", ".mjs", ".cjs"}:
            saida.append(p)
    return sorted(saida)


def dependencias_nao_usadas(pacote: Path) -> list[dict]:
    pj = pacote / "package.json"
    if not pj.is_file():
        return []
    try:
        manifesto = json.loads(pj.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    deps = {**manifesto.get("dependencies", {}), **manifesto.get("peerDependencies", {})}
    if not deps:
        return []
    codigo = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in arquivos_js(pacote) if p.is_file())
    achados = []
    for nome in deps:
        padrao = re.compile(r"(?:from|require\(|import\()\s*['\"]" + re.escape(nome) + r"(?:/[^'\"]*)?['\"]")
        if not padrao.search(codigo):
            achados.append({"tipo": "dependencia", "nome": nome, "arquivo": _rel(pj)})
    return achados


def exports_sem_uso(pacote: Path) -> list[dict]:
    src = pacote / "src"
    if not src.is_dir():
        return []
    arquivos = arquivos_js(pacote)
    textos = {p: p.read_text(encoding="utf-8", errors="replace") for p in arquivos}
    todos = "\n".join(textos.values())
    achados = []
    for arq, texto in textos.items():
        if arq.name in ENTRADAS:
            continue
        for nome in EXPORT.findall(texto):
            # uso fora do próprio arquivo define a vida do símbolo
            usos = len(re.findall(rf"\b{re.escape(nome)}\b", todos)) - len(re.findall(rf"\b{re.escape(nome)}\b", texto))
            if usos <= 0:
                achados.append({"tipo": "export_sem_uso", "nome": nome,
                                "arquivo": _rel(arq)})
    return achados


def analisa(pacotes: list[Path]) -> list[dict]:
    out: list[dict] = []
    for pacote in pacotes:
        if not (pacote / "package.json").is_file():
            continue
        out += dependencias_nao_usadas(pacote)
        out += exports_sem_uso(pacote)
    return out


def pacotes_do_repo() -> list[Path]:
    mcp = RAIZ / "mcp"
    if not mcp.is_dir():
        return []
    return sorted(p for p in mcp.iterdir() if p.is_dir() and (p / "package.json").is_file())


def autoteste() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        pkg = base / "mcp" / "pacote"
        (pkg / "src").mkdir(parents=True)
        (pkg / "package.json").write_text(json.dumps({
            "name": "fixture", "version": "0.0.0",
            "dependencies": {"usada": "1.0.0", "nao-usada": "1.0.0"},
        }), encoding="utf-8")
        (pkg / "src" / "util.js").write_text(
            "import x from 'usada';\n"
            "export function viva() { return x; }\n"
            "export function morta() { return 2; }\n", encoding="utf-8")
        (pkg / "src" / "index.js").write_text("import {viva} from './util.js';\nexport default viva;\n", encoding="utf-8")

        # A função analisa usa RAIZ para caminho relativo; aqui basta a lógica de detecção.
        deps = dependencias_nao_usadas(pkg)
        exports = exports_sem_uso(pkg)
        nomes_deps = {a["nome"] for a in deps}
        nomes_exp = {a["nome"] for a in exports}
        if "nao-usada" not in nomes_deps or "usada" in nomes_deps:
            print(f"FALHA: dependência não usada não detectada corretamente: {nomes_deps}")
            return 1
        if "morta" not in nomes_exp or "viva" in nomes_exp:
            print(f"FALHA: export sem uso não detectado corretamente: {nomes_exp}")
            return 1

        # controle negativo: tudo usado -> zero achados
        (pkg / "package.json").write_text(json.dumps({
            "name": "fixture", "version": "0.0.0", "dependencies": {"usada": "1.0.0", "dinamica": "1.0.0"},
        }), encoding="utf-8")
        (pkg / "src" / "util.js").write_text(
            "import x from 'usada';\nexport function viva() { return x; }\n"
            "async function dinamica() { return (await import('dinamica')).y; }\n", encoding="utf-8")
        if dependencias_nao_usadas(pkg) or exports_sem_uso(pkg):
            print("FALHA: fixture limpa gerou falso positivo")
            return 1
        print("OK: autoteste — dependência não usada e export sem uso detectados; fixture limpa sem achado")
        return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="detecta dependência não usada e export sem uso")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    pacotes = pacotes_do_repo()
    if not pacotes:
        print("FALHA: nenhum pacote com package.json em mcp/")
        return 2

    achados = analisa(pacotes)
    if args.json:
        print(json.dumps(achados, indent=2, ensure_ascii=False))
    else:
        for a in achados:
            print(f"{a['tipo']:16} {a['nome']:28} {a['arquivo']}")
        print(f"{len(achados)} achado(s) · nada aqui é executado, só lido")
    return 0 if not achados else 1


if __name__ == "__main__":
    raise SystemExit(main())
