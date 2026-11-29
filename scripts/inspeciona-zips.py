#!/usr/bin/env python3
"""inspeciona-zips.py -- le o texto juridico e o codigo das fontes que o §5 manda inspecionar.

Ate aqui a matriz de absorcao media a fonte por API: licenca declarada em metadado, arquivamento,
ultimo push. O §27 diz que, para licenca, prevalece o **texto juridico aplicavel ao componente e a
versao** -- metadado da API nao substitui o LICENSE do pacote. Este script abre o ZIP que o
proprietario baixou, confere o hash, extrai **fora do repositorio** (nada de terceiro entra na
arvore do MIT), e registra:

- sha256 do ZIP (proveniencia: o que foi inspecionado, exatamente);
- licenca detectada no texto do LICENSE/COPYING e o caminho do arquivo;
- versao declarada pelo proprio pacote (package.json, pyproject, Cargo.toml, VERSION);
- quantidade de arquivos e presenca de testes.

Nao executa nada do conteudo extraido. Nao copia codigo para o repo.

Saida: docs/fontes-locais.json

Uso:
    python scripts/inspeciona-zips.py             # inspeciona e escreve o JSON
    python scripts/inspeciona-zips.py --check     # falha se o JSON no disco divergir
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALVO = RAIZ / "docs" / "fontes-locais.json"
DESTINO = Path(tempfile.gettempdir()) / "dz23-fontes"

# repositorio do §5 -> arquivo baixado. None = nao foi fornecido.
ZIPS = {
    "vxcontrol/pentagi": "pentagi-main.zip",
    "BaaRai/ARTEX": "ARTEX-main.zip",
    "gadievron/raptor": "raptor-main.zip",
    "morluto/rea": "rea-main.zip",
    "wonderwhy-er/DesktopCommanderMCP": "DesktopCommanderMCP-main.zip",
    "mobile-next/mobile-mcp": "mobile-mcp-main.zip",
    "google/artemis": "artemis-main.zip",
    "bytedance/UI-TARS-desktop": "UI-TARS-desktop-main.zip",
    "ayoubmep/omnibridge-mcp": "omnibridge-mcp-main.zip",
    "apify/apify-mcp-server": "apify-mcp-server-master.zip",
    "Pomerado/pomerado": "pomerado-main.zip",
    "JCodesMore/ai-website-cloner-template": "ai-website-cloner-template-master.zip",
    "obra/superpowers": "superpowers-main.zip",
    "affaan-m/ECC": "ECC-main.zip",
    "anthropics/claude-plugins-official": "claude-plugins-official-main.zip",
    "vercel-labs/skills": "skills-main.zip",
    "openai/codex-plugin-cc": "codex-plugin-cc-main.zip",
    "caldoai/skills": "skills-main (2).zip",
    "nexu-io/open-design": "open-design-main.zip",
    "shinyobjectz/raea": "raea-main.zip",
    "nextlevelbuilder/ui-ux-pro-max-skill": "ui-ux-pro-max-skill-main.zip",
    "Nutlope/hallmark": "hallmark-main.zip",
    "arjun988/blender-skills": "blender-skills-main.zip",
    "alibaba/open-code-review": "open-code-review-main.zip",
    "Human-Agent-Society/reef": "reef-main.zip",
    "mjmirza/app-store-compliance": "app-store-compliance-main.zip",
    "ob-f/OpenBot": "OpenBot-master.zip",
    "deepseek-ai/awesome-deepseek-integration": "awesome-deepseek-integration-main.zip",
}

# Onde os pacotes foram baixados. Configuravel para nao fixar caminho de usuário no código.
DOWNLOADS = Path(os.environ.get("DZ23_FONTES_DIR") or (Path.home() / "Downloads"))

# Pacotes fora da lista do §5 que o proprietário forneceu. Entram separados para não inflar
# o denominador de 28 nem fingir que são fonte obrigatória.
EXTRAS = {
    "mcp-memory-service": "mcp-memory-service-main.zip",
    "cc-switch": "cc-switch-main.zip",
}

LICENCAS = [
    ("AGPL-3.0", [r"gnu affero general public license", r"version 3"]),
    ("GPL-3.0", [r"gnu general public license", r"version 3"]),
    ("LGPL-3.0", [r"gnu lesser general public license", r"version 3"]),
    ("Apache-2.0", [r"apache license", r"version 2\.0"]),
    ("MPL-2.0", [r"mozilla public license", r"2\.0"]),
    ("MIT", [r"permission is hereby granted, free of charge"]),
    ("BSD-3-Clause", [r"redistribution and use in source and binary forms"]),
    ("ISC", [r"permission to use, copy, modify, and/or distribute this software"]),
    ("CC0-1.0", [r"creative commons", r"cc0"]),
    ("Unlicense", [r"this is free and unencumbered software released into the public domain"]),
    # Licença própria, fonte disponível com royalty por faixa de receita e restrição de treino de IA.
    # Não é OSI: o texto tem de aparecer como está no registro, não como "MIT" ou "UNKNOWN".
    ("LicenseRef-OpenRoots-ORA-2.3", [r"openroots agent license"]),
]

NOMES_LICENCA = re.compile(r"^(licen[cs]e|copying|copyright|notice)(\.[a-z0-9]+)?$", re.I)
IGNORAR = {".git", "node_modules", "__pycache__", ".venv", "dist", "build", ".next"}


def classifica(texto: str) -> str:
    t = texto.lower()
    for nome, padroes in LICENCAS:
        if all(re.search(p, t) for p in padroes):
            return nome
    return "UNKNOWN"


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def extrai(zip_path: Path, destino: Path) -> Path:
    if destino.exists():
        shutil.rmtree(destino, ignore_errors=True)
    destino.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            alvo = (destino / info.filename).resolve()
            if not str(alvo).startswith(str(destino.resolve())):
                raise RuntimeError(f"zip-slip em {info.filename}")
        z.extractall(destino)
    return destino


def raiz_do_pacote(extraido: Path) -> Path:
    filhos = [p for p in extraido.iterdir() if p.is_dir()]
    arquivos = [p for p in extraido.iterdir() if p.is_file()]
    if len(filhos) == 1 and not arquivos:
        return filhos[0]
    return extraido


def versao(raiz: Path) -> dict:
    pj = raiz / "package.json"
    if pj.is_file():
        try:
            d = json.loads(pj.read_text(encoding="utf-8", errors="replace"))
            return {"fonte": "package.json", "valor": d.get("version") or d.get("name")}
        except json.JSONDecodeError:
            pass
    for py in (raiz / "pyproject.toml", raiz / "setup.py"):
        if py.is_file():
            m = re.search(r'version\s*=\s*["\']([^"\']+)', py.read_text(encoding="utf-8", errors="replace"))
            if m:
                return {"fonte": py.name, "valor": m.group(1)}
    for car in (raiz / "Cargo.toml",):
        if car.is_file():
            m = re.search(r'^version\s*=\s*"([^"]+)"', car.read_text(encoding="utf-8", errors="replace"), re.M)
            if m:
                return {"fonte": "Cargo.toml", "valor": m.group(1)}
    for v in (raiz / "VERSION", raiz / "version.txt"):
        if v.is_file():
            return {"fonte": v.name, "valor": v.read_text(encoding="utf-8", errors="replace").strip()[:40]}
    return {"fonte": None, "valor": None}


def inspeciona(repo: str, nome_zip: str | None) -> dict:
    base = {"repositorio": repo, "zip_fornecido": nome_zip}
    if not nome_zip:
        return {**base, "inspecionado": False, "motivo": "ZIP nao fornecido pelo proprietario"}
    zip_path = DOWNLOADS / nome_zip
    if not zip_path.is_file():
        return {**base, "inspecionado": False, "motivo": f"arquivo ausente: {zip_path}"}

    slug = repo.replace("/", "__")
    try:
        extraido = extrai(zip_path, DESTINO / slug)
    except (zipfile.BadZipFile, RuntimeError, OSError) as exc:
        return {**base, "inspecionado": False, "motivo": f"nao extraiu: {exc}", "sha256_zip": sha256(zip_path)}

    raiz = raiz_do_pacote(extraido)
    # Prioridade explícita: LICENSE vale mais que NOTICE. Em Windows a comparação de Path é
    # case-insensitive, então `sorted()` põe `knowledge/NOTICE` antes de `LICENSE` e o pacote ARTEX
    # saía como UNKNOWN lendo um aviso de terceiros em vez da AGPL. O critério agora é o nome.
    def prioridade(p: Path) -> tuple:
        nome = p.name.upper()
        if nome.startswith("LICENSE") or nome.startswith("LICENCE"):
            ordem = 0
        elif nome.startswith("COPYING"):
            ordem = 1
        elif nome.startswith("NOTICE"):
            ordem = 3
        else:
            ordem = 2
        return (ordem, len(p.relative_to(raiz).parts), str(p).lower())

    candidatos = [p for p in raiz.rglob("*")
                  if p.is_file() and len(p.relative_to(raiz).parts) <= 2 and NOMES_LICENCA.match(p.name)]
    licenca_arquivo = min(candidatos, key=prioridade) if candidatos else None

    texto = licenca_arquivo.read_text(encoding="utf-8", errors="replace") if licenca_arquivo else ""
    detectada = classifica(texto) if texto else "AUSENTE"

    arquivos = 0
    testes = 0
    for p in raiz.rglob("*"):
        if any(parte in IGNORAR for parte in p.parts):
            continue
        if p.is_file():
            arquivos += 1
            if re.search(r"(^|/)(tests?|__tests__|spec)(/|$)", str(p.relative_to(raiz)).replace("\\", "/")) \
               or re.search(r"\.(test|spec)\.[a-z]+$", p.name):
                testes += 1

    return {
        **base,
        "inspecionado": True,
        "sha256_zip": sha256(zip_path),
        "bytes_zip": zip_path.stat().st_size,
        "arquivos": arquivos,
        "arquivos_de_teste": testes,
        "licenca_detectada": detectada,
        "licenca_arquivo": str(licenca_arquivo.relative_to(raiz)).replace("\\", "/") if licenca_arquivo else None,
        "licenca_sha256": sha256(licenca_arquivo) if licenca_arquivo else None,
        "versao": versao(raiz),
        "extraido_em": str(raiz),
    }


def mede() -> dict:
    itens = [inspeciona(repo, nome) for repo, nome in ZIPS.items()]
    extras = [{**inspeciona(nome, zipname), "fora_do_goal": True} for nome, zipname in EXTRAS.items()]
    return {
        "schema": 1,
        "secao": "5 - inspecao local dos ZIPs fornecidos pelo proprietario",
        "politica": "texto juridico do pacote prevalece sobre metadado da API (§27); extracao fora do repositorio",
        "total": len(itens),
        "inspecionados": sum(1 for i in itens if i["inspecionado"]),
        "itens": itens,
        "extras": extras,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="inspeciona os ZIPs das fontes do Goal Master")
    ap.add_argument("--check", action="store_true", help="compara com o JSON do disco")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    dados = mede()
    if args.check:
        if not ALVO.is_file():
            print(f"FALHA: {ALVO.relative_to(RAIZ)} ausente")
            return 1
        disco = json.loads(ALVO.read_text(encoding="utf-8"))
        if disco.get("itens") != dados["itens"]:
            print("FALHA: inspecao local divergiu do disco")
            return 1
        print(f"OK: {dados['inspecionados']}/{dados['total']} fontes inspecionadas conferem")
        return 0

    ALVO.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"inspecao escrita em {ALVO.relative_to(RAIZ)} · {dados['inspecionados']}/{dados['total']} fontes")
    for i in dados["itens"]:
        if not i["inspecionado"]:
            print(f"  sem inspecao: {i['repositorio']} ({i['motivo']})")
        elif i["licenca_detectada"] == "AUSENTE":
            print(f"  licenca ausente no pacote: {i['repositorio']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
