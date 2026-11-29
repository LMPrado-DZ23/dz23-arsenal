#!/usr/bin/env python3
"""dz23-evidence.py -- empacota as evidências da homologação num bundle verificável (GOAL §16/§21).

Problema que resolve: as provas estão espalhadas (gate log, homologação MCP/núcleo/comportamental,
instalação, iOS, matriz de certificação). Um auditor precisa de **um arquivo** que diga o que foi
provado, com hash de cada peça, e que **reprove** se um arquivo citado sumiu ou mudou.

O bundle não copia conteúdo: registra caminho, bytes e sha256. Quem recebe confere com `--verificar`.

Uso:
    python scripts/dz23-evidence.py gerar        # docs/evidence/BUNDLE.json
    python scripts/dz23-evidence.py verificar    # exit 1 se algum hash/caminho não bater
    python scripts/dz23-evidence.py --autoteste
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALVO = RAIZ / "docs" / "evidence" / "BUNDLE.json"

# Fontes de prova reconhecidas. Caminho ausente não é ignorado: vira `PENDENTE` e o veredito cai.
FONTES = [
    ("gate", "docs/evidence/gate-*.log"),
    ("certificacao", "docs/certification.json"),
    ("homologacao_individual", "docs/homologacao-individual.json"),
    ("homologacao_mcp", "docs/homologacao-mcp.json"),
    ("homologacao_core", "docs/homologacao-core.json"),
    ("homologacao_comportamental", "docs/homologacao-behavioral.json"),
    ("inventario", "docs/inventario-publico.json"),
    ("capacidades", "docs/capacidades.json"),
    ("instalacao_linux", "docs/evidence/instalacao/i2-linux-host-20261129.json"),
    ("instalacao_windows", "docs/evidence/instalacao/ciclo-rollback.json"),
    ("ios", "docs/evidence/ios/resultado-20261129.json"),
    ("auditoria_tecnica", "docs/evidence/auditoria-tecnica.json"),
    ("integracoes_externas", "docs/evidence/integracoes/*.json"),
    ("harness", "docs/evidence/harness/*.json"),
]


def _sha(p: Path) -> tuple[str, bool]:
    """sha256 do conteúdo com EOL normalizado para LF quando o arquivo é texto.

    Sem isso o hash muda entre Windows (CRLF no checkout) e Linux (LF), e o bundle reprova num
    runner por motivo que não é conteúdo. Retorna (hash, normalizado).
    """
    bruto = p.read_bytes()
    if b"\x00" not in bruto[:2048]:
        normalizado = bruto.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        if normalizado != bruto:
            return hashlib.sha256(normalizado).hexdigest(), True
        return hashlib.sha256(bruto).hexdigest(), False
    return hashlib.sha256(bruto).hexdigest(), False


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(RAIZ), capture_output=True,
                              text=True, encoding="utf-8", errors="replace").stdout.strip()
    except OSError:
        return ""


def _resolve(padrao: str) -> list[Path]:
    if "*" in padrao:
        return sorted(RAIZ.glob(padrao))[-1:]  # o mais recente
    p = RAIZ / padrao
    return [p] if p.is_file() else []


def gerar() -> dict:
    itens = []
    for nome, padrao in FONTES:
        achados = _resolve(padrao)
        if not achados:
            itens.append({"nome": nome, "padrao": padrao, "estado": "PENDENTE"})
            continue
        for p in achados:
            digest, normalizado = _sha(p)
            itens.append({"nome": nome, "caminho": str(p.relative_to(RAIZ)).replace("\\", "/"),
                          "bytes": p.stat().st_size, "sha256": digest,
                          "eol_normalizado": normalizado, "estado": "OK"})
    pendentes = [i for i in itens if i["estado"] != "OK"]
    doc = {
        "schema": 1,
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit": _commit(),
        "ambiente": f"{platform.system()} {platform.release()} · Python {platform.python_version()}",
        "itens": itens,
        "resumo": {"fontes": len(FONTES), "ok": len(itens) - len(pendentes), "pendentes": len(pendentes)},
        "veredito": "COMPLETO" if not pendentes else "INCOMPLETO",
        "nota": "hash de cada prova; conteúdo não é copiado para não duplicar verdade",
    }
    ALVO.parent.mkdir(parents=True, exist_ok=True)
    ALVO.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return doc


def verificar() -> int:
    if not ALVO.is_file():
        print(f"FALHA: bundle ausente ({ALVO}). Rode: python scripts/dz23-evidence.py gerar")
        return 1
    doc = json.loads(ALVO.read_text(encoding="utf-8"))
    problemas = []
    for i in doc.get("itens", []):
        if i.get("estado") != "OK":
            problemas.append(f"{i['nome']}: {i.get('estado')} ({i.get('padrao')})")
            continue
        p = RAIZ / i["caminho"]
        if not p.is_file():
            problemas.append(f"{i['caminho']}: desapareceu")
        elif _sha(p)[0] != i["sha256"]:
            problemas.append(f"{i['caminho']}: hash diferente do registrado")
    if problemas:
        for x in problemas:
            print(f"FALHA: {x}")
        return 1
    print(f"OK: {doc['resumo']['ok']} prova(s) com hash confere · commit {str(doc.get('commit'))[:7]} · "
          f"{doc.get('veredito')}")
    return 0


def autoteste() -> int:
    import tempfile

    global ALVO, RAIZ
    original_alvo, original_raiz = ALVO, RAIZ
    with tempfile.TemporaryDirectory(prefix="dz23-bundle-") as td:
        RAIZ = Path(td)
        (RAIZ / "docs" / "evidence").mkdir(parents=True)
        (RAIZ / "docs" / "certification.json").write_text('{"x":1}', encoding="utf-8")
        (RAIZ / "docs" / "evidence" / "gate-1.log").write_text("checks 1", encoding="utf-8")
        ALVO = RAIZ / "docs" / "evidence" / "BUNDLE.json"
        falhas = []
        doc = gerar()
        if doc["resumo"]["ok"] < 2:
            falhas.append(f"bundle não registrou as provas existentes: {doc['resumo']}")
        if doc["veredito"] != "INCOMPLETO":
            falhas.append("fonte pendente deveria deixar o bundle INCOMPLETO")
        # verificação com tudo íntegro (as pendentes continuam pendentes -> não OK)
        (RAIZ / "docs" / "certification.json").write_text('{"x":2}', encoding="utf-8")
        if verificar() == 0:
            falhas.append("verificação aceitou arquivo alterado/pendente")
        ALVO = original_alvo
        RAIZ = original_raiz
        if falhas:
            for f in falhas:
                print(f"FALHA: {f}")
            return 1
    print("OK: autoteste — bundle registra hash, fonte ausente vira PENDENTE/INCOMPLETO, "
          "verificação reprova arquivo alterado")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="bundle de evidências")
    ap.add_argument("--autoteste", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("gerar")
    sub.add_parser("verificar")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.autoteste:
        return autoteste()
    if args.cmd == "gerar":
        doc = gerar()
        print(json.dumps(doc["resumo"], ensure_ascii=False), doc["veredito"])
        return 0
    if args.cmd == "verificar":
        return verificar()
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
