#!/usr/bin/env python3
"""checa-contrato-ferramentas.py -- contrato de ferramenta não muda sem subir a versão (F3).

O critério F3 pede "contrato de ferramenta não muda sem teste de compatibilidade que falhe antes".
Aqui a compatibilidade é verificada por impressão digital: o schema de cada ferramenta vira hash e o
conjunto vira snapshot versionado. Mudou o schema? Só passa se a versão do pacote mudou também — a
mudança de contrato deixa de ser efeito colateral de um commit de refatoração.

Contrato = nome + inputSchema + outputSchema (quando existe). Título e descrição são documentação:
mudá-los não deve quebrar cliente nenhum, então ficam fora do hash.

Uso:
    python scripts/checa-contrato-ferramentas.py --gerar
    python scripts/checa-contrato-ferramentas.py --check
    python scripts/checa-contrato-ferramentas.py --autoteste
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PACOTE = RAIZ / "mcp" / "dz23-subagents-universal-mcp"
SNAPSHOT = RAIZ / "docs" / "contrato-ferramentas.json"

DUMP = """
import {buildTools} from './src/tools.js';
const pacote = JSON.parse(process.env.DZ23_PKG);
const tools = buildTools({maxPromptChars: 100000, maxContextChars: 60000, maxItems: 100, maxNameChars: 200});
process.stdout.write(JSON.stringify({versao: pacote.version, ferramentas: tools.map(t => ({name: t.name, inputSchema: t.inputSchema, outputSchema: t.outputSchema ?? null}))}));
"""


def impressao(ferramenta: dict) -> str:
    canonico = json.dumps(
        {"name": ferramenta["name"], "input": ferramenta.get("inputSchema"), "output": ferramenta.get("outputSchema")},
        sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonico.encode("utf-8")).hexdigest()


def compara(antigo: dict, novo: dict) -> dict:
    """Classifica a mudança. Compatível quando a versão acompanhou o contrato."""
    velhas = antigo.get("ferramentas", {})
    novas = novo.get("ferramentas", {})
    adicionadas = sorted(set(novas) - set(velhas))
    removidas = sorted(set(velhas) - set(novas))
    alteradas = sorted(n for n in set(velhas) & set(novas) if velhas[n] != novas[n])
    mudou_contrato = bool(adicionadas or removidas or alteradas)
    versao_mudou = antigo.get("versao") != novo.get("versao")
    return {
        "adicionadas": adicionadas, "removidas": removidas, "alteradas": alteradas,
        "mudou_contrato": mudou_contrato, "versao_mudou": versao_mudou,
        "compativel": (not mudou_contrato) or versao_mudou,
    }


def dump() -> dict:
    if not (PACOTE / "package.json").is_file():
        raise SystemExit(f"FALHA: pacote ausente em {PACOTE}")
    pkg = json.loads((PACOTE / "package.json").read_text(encoding="utf-8"))
    p = subprocess.run(["node", "--input-type=module", "-e", DUMP], cwd=str(PACOTE),
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={"DZ23_PKG": json.dumps({"version": pkg.get("version")}), "PATH": __import__("os").environ.get("PATH", "")})
    if p.returncode != 0:
        raise SystemExit(f"FALHA: node não conseguiu listar as ferramentas: {(p.stderr or '').strip()[:200]}")
    dados = json.loads(p.stdout)
    return {"versao": dados["versao"], "ferramentas": {f["name"]: impressao(f) for f in dados["ferramentas"]}}


def autoteste() -> int:
    velho = {"versao": "1.0.0", "ferramentas": {"a": "h1", "b": "h2"}}
    igual = {"versao": "1.0.0", "ferramentas": {"a": "h1", "b": "h2"}}
    mudou_sem_bump = {"versao": "1.0.0", "ferramentas": {"a": "h1", "b": "h3"}}
    mudou_com_bump = {"versao": "1.1.0", "ferramentas": {"a": "h1", "b": "h3"}}
    removeu = {"versao": "1.0.0", "ferramentas": {"a": "h1"}}

    if not compara(velho, igual)["compativel"]:
        print("FALHA: snapshot idêntico foi reprovado")
        return 1
    r = compara(velho, mudou_sem_bump)
    if r["compativel"] or r["alteradas"] != ["b"]:
        print(f"FALHA: mudança de schema sem bump passou: {r}")
        return 1
    if not compara(velho, mudou_com_bump)["compativel"]:
        print("FALHA: mudança com bump de versão foi reprovada")
        return 1
    r = compara(velho, removeu)
    if r["compativel"] or r["removidas"] != ["b"]:
        print(f"FALHA: remoção de ferramenta sem bump passou: {r}")
        return 1
    print("OK: autoteste — mudança sem bump reprova, com bump aprova, remoção detectada")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="snapshot e verificação do contrato das ferramentas")
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    novo = dump()
    if args.gerar:
        doc = {"versao": novo["versao"], "gerado_em": "2026-11-29",
               "nota": "hash = nome + inputSchema + outputSchema; título/descrição fora do contrato",
               "ferramentas": novo["ferramentas"]}
        SNAPSHOT.write_text(json.dumps(doc, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        print(f"snapshot gravado: {len(novo['ferramentas'])} ferramentas · versão {novo['versao']}")
        return 0

    if not SNAPSHOT.is_file():
        print("FALHA: snapshot ausente — rode --gerar")
        return 1

    antigo = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    r = compara(antigo, novo)
    if not r["compativel"]:
        print(f"  adicionadas: {r['adicionadas']}")
        print(f"  removidas:   {r['removidas']}")
        print(f"  alteradas:   {r['alteradas']}")
        print("FALHA: contrato de ferramenta mudou sem subir a versão do pacote")
        return 1
    if r["mudou_contrato"]:
        print(f"OK: contrato mudou junto com a versão ({antigo.get('versao')} -> {novo['versao']}) — atualize o snapshot")
    else:
        print(f"OK: {len(novo['ferramentas'])} contratos idênticos ao snapshot · versão {novo['versao']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
