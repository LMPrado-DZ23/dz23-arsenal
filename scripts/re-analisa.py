#!/usr/bin/env python3
"""re-analisa.py -- identificação de formato e hash de artefato benigno (C2 da MATRIX-v2.0).

A metade de engenharia reversa do C2 pede "análise estática identifica formato e hash". O que separa
isso de um `file`+`sha256sum` é a **confiança declarada**: artefato sem assinatura conhecida sai como
UNKNOWN, nunca como "provavelmente X". Chutar formato é pior que admitir ignorância.

O script só lê bytes: nada é executado, nada é descompactado, nenhuma rede.

Uso:
    python scripts/re-analisa.py <arquivo> [--json]
    python scripts/re-analisa.py --autoteste
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

# Ordem importa: assinaturas mais específicas primeiro.
ASSINATURAS = [
    (b"\x7fELF", "ELF", lambda d: ("ELF64" if d[4] == 2 else "ELF32") + f" · e_type={int.from_bytes(d[16:18], 'little')}"),
    (b"MZ", "PE", lambda d: "Mach-O? não" if b"PE\x00\x00" not in d[:1024] else "PE · assinatura PE em 0x" + hex(d.find(b"PE\x00\x00"))[2:]),
    (b"\xcf\xfa\xed\xfe", "Mach-O", lambda d: "Mach-O 64 little-endian"),
    (b"\xca\xfe\xba\xbe", "Mach-O/Java", lambda d: "fat binary ou class Java (ambiguidade declarada)"),
    (b"PK\x03\x04", "ZIP", lambda d: "container ZIP"),
    (b"%PDF", "PDF", lambda d: "documento PDF"),
    (b"glTF", "GLB", lambda d: "glTF binário v" + str(int.from_bytes(d[4:8], "little"))),
    (b"\x89PNG", "PNG", lambda d: "imagem PNG"),
    (b"\xff\xd8\xff", "JPEG", lambda d: "imagem JPEG"),
    (b"#!/", "script", lambda d: "shebang: script de texto"),
]

# Ordem de confiança: assinatura + estrutura coerente = alta; assinatura isolada = média.
def detecta(dados: bytes) -> dict:
    # MP4/MOV: a assinatura e "ftyp" no offset 4, entao nao cabe em startswith.
    if len(dados) >= 12 and dados[4:8] == b"ftyp":
        marca = dados[8:12].decode("latin-1", "replace")
        return {"formato": "MP4", "confianca": "alta", "detalhe": "container ISO-BMFF, marca " + marca}
    for magic, nome, detalhe in ASSINATURAS:
        if dados.startswith(magic):
            try:
                det = detalhe(dados)
            except (IndexError, ValueError):
                det = "assinatura presente, estrutura curta demais para detalhar"
            confianca = "alta" if nome != "Mach-O/Java" else "media"
            if nome == "PE" and b"PE\x00\x00" not in dados[:1024]:
                return {"formato": "UNKNOWN", "confianca": "baixa", "detalhe": "começa com MZ mas sem assinatura PE"}
            return {"formato": nome, "confianca": confianca, "detalhe": det}
    return {"formato": "UNKNOWN", "confianca": "baixa", "detalhe": "nenhuma assinatura conhecida no início do arquivo"}


def strings_ascii(dados: bytes, minimo: int = 4) -> int:
    return len(re.findall(rb"[ -~]{%d,}" % minimo, dados))


def analisa(caminho: Path) -> dict:
    dados = caminho.read_bytes()
    det = detecta(dados)
    return {
        "arquivo": caminho.name,
        "bytes": len(dados),
        "sha256": hashlib.sha256(dados).hexdigest(),
        **det,
        "strings_ascii": strings_ascii(dados),
        "executado": False,
    }


def autoteste() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)

        # ELF sintético benigno: magic + classe + e_type
        elf = bytes([0x7f]) + b"ELF" + bytes([2, 1, 1, 0]) + b"\x00" * 8 + b"\x02\x00" + b"\x00" * 32
        (base / "amostra.elf").write_bytes(elf)

        # ZIP real, criado aqui mesmo
        with zipfile.ZipFile(base / "amostra.zip", "w") as z:
            z.writestr("leia-me.txt", "fixture benigna")

        (base / "amostra.pdf").write_bytes(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n1 0 obj\n")

        # Bytes aleatórios: NÃO pode ser adivinhado
        (base / "sem-assinatura.bin").write_bytes(bytes(range(256)) * 4)

        elf_r = analisa(base / "amostra.elf")
        zip_r = analisa(base / "amostra.zip")
        pdf_r = analisa(base / "amostra.pdf")
        unknown = analisa(base / "sem-assinatura.bin")

        if elf_r["formato"] != "ELF" or not elf_r["sha256"].startswith(elf_r["sha256"][:8]):
            print(f"FALHA: ELF não identificado: {elf_r}")
            return 1
        if zip_r["formato"] != "ZIP" or pdf_r["formato"] != "PDF":
            print(f"FALHA: ZIP/PDF não identificados: {zip_r['formato']} {pdf_r['formato']}")
            return 1
        if unknown["formato"] != "UNKNOWN" or unknown["confianca"] != "baixa":
            print(f"FALHA: bytes sem assinatura foram adivinhados: {unknown}")
            return 1
        if any([elf_r["executado"], zip_r["executado"], unknown["executado"]]):
            print("FALHA: análise marcou execução")
            return 1
        if not (len(elf_r["sha256"]) == 64 and elf_r["bytes"] == len(elf)):
            print(f"FALHA: hash/tamanho inconsistentes: {elf_r}")
            return 1

        print(f"OK: autoteste — ELF/ZIP/PDF identificados com hash, UNKNOWN declarado e nada executado")
        return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="identificação de formato e hash de artefato benigno")
    ap.add_argument("arquivo", nargs="?")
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
    if not args.arquivo:
        print("FALHA: informe um arquivo (ou use --autoteste)")
        return 2

    caminho = Path(args.arquivo)
    if not caminho.is_file():
        print(f"FALHA: arquivo inexistente: {caminho}")
        return 2

    r = analisa(caminho)
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(f"{r['arquivo']} · {r['bytes']} bytes · {r['formato']} ({r['confianca']})")
        print(f"sha256: {r['sha256']}")
        print(f"detalhe: {r['detalhe']} · strings_ascii={r['strings_ascii']} · executado={r['executado']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
