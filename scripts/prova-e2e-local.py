#!/usr/bin/env python3
"""prova-e2e-local.py — prova o verificador E2E contra uma app fixture servida localmente.

Por que existe: os 16 evals de `dz23-e2e-browser-verifier` foram julgados, mas julgamento não prova que
o verificador **detecta** defeito. Este script serve uma fixture com seis defeitos plantados, roda a
auditoria em Chromium real e exige que **os seis** sejam encontrados. Se algum passar batido, sai 1 —
ou seja, o verificador sabe ficar vermelho.

Defeitos plantados em `docs/evidence/e2e/fixture-app/index.html`:
   1. botão só-ícone (✕) sem `aria-label`
   2. `div` com handler de clique no lugar de `<button>`
   3. `input` sem `<label>` nem `aria-label`
   4. `img` sem `alt`
   5. texto com contraste abaixo de 4,5:1
   6. link para `/api/pedidos/42` (padrão de IDOR entre tenants)

Uso:
    python scripts/prova-e2e-local.py [--json] [--manter-servidor]

Requer Node com `@playwright/test` acessível (instalação global serve) e o Chromium do Playwright.
A fixture é servida em 127.0.0.1 numa porta livre e o servidor é encerrado no fim.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FIXTURE = RAIZ / "docs" / "evidence" / "e2e" / "fixture-app"
AUDITOR = FIXTURE / "audita-fixture.mjs"
ESPERADAS = 6


def _porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _garante_node_modules() -> tuple[bool, str | None]:
    """Resolve `@playwright/test` global via junction local (ESM não usa NODE_PATH)."""
    destino = FIXTURE / "node_modules"
    if destino.exists():
        return False, None
    npm = shutil.which("npm")
    if not npm:
        raise SystemExit("INVALID npm não está no PATH")
    raiz = subprocess.run([npm, "root", "-g"], capture_output=True, text=True, timeout=120).stdout.strip()
    if not raiz or not Path(raiz).is_dir():
        raise SystemExit("INVALID não achei o diretório global do npm")
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(destino), raiz],
                       capture_output=True, text=True, check=False)
    else:
        destino.symlink_to(raiz, target_is_directory=True)
    return True, raiz


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="prova o verificador E2E contra fixture local")
    p.add_argument("--json", action="store_true")
    p.add_argument("--manter-servidor", action="store_true")
    args = p.parse_args(argv)

    if not AUDITOR.is_file():
        print(f"INVALID fixture ausente: {AUDITOR}", file=sys.stderr)
        return 2
    if not shutil.which("node"):
        print("INVALID node não está no PATH", file=sys.stderr)
        return 2

    criado, raiz_npm = _garante_node_modules()
    porta = _porta_livre()
    url = f"http://127.0.0.1:{porta}/index.html"
    servidor = subprocess.Popen([sys.executable, "-m", "http.server", str(porta), "--bind", "127.0.0.1"],
                                cwd=str(FIXTURE), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    saida: dict = {"fixture": str(FIXTURE.relative_to(RAIZ)), "url": f"http://127.0.0.1:<porta>/index.html",
                   "viewport": "1440x900", "regras_esperadas": ESPERADAS}
    try:
        pronto = False
        for _ in range(30):
            try:
                with urllib.request.urlopen(url, timeout=2) as r:
                    pronto = r.status == 200
                if pronto:
                    break
            except Exception:
                time.sleep(0.5)
        if not pronto:
            saida["erro"] = "servidor local não respondeu"
            print(json.dumps(saida, indent=2, ensure_ascii=False) if args.json else saida["erro"])
            return 1

        r = subprocess.run(["node", str(AUDITOR), url], cwd=str(FIXTURE), capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=300)
        try:
            relatorio = json.loads(r.stdout)
        except json.JSONDecodeError:
            relatorio = {"stdout": r.stdout[-800:], "stderr": r.stderr[-800:]}
        saida["auditoria"] = relatorio
        saida["exit_node"] = r.returncode
        encontradas = relatorio.get("regras_encontradas", 0)
        faltando = relatorio.get("faltando", [])
        ok = r.returncode == 0 and encontradas == ESPERADAS and not faltando
        saida["veredito"] = "PASS" if ok else "FALHOU"
        if args.json:
            print(json.dumps(saida, indent=2, ensure_ascii=False))
        else:
            print(f"regras encontradas: {encontradas}/{ESPERADAS}")
            print(f"faltando: {faltando or 'nenhuma'}")
            print(f"console errors: {relatorio.get('console_errors', '?')}")
            print(f"veredito: {saida['veredito']}")
        return 0 if ok else 1
    finally:
        if not args.manter_servidor:
            servidor.terminate()
            try:
                servidor.wait(timeout=10)
            except subprocess.TimeoutExpired:
                servidor.kill()
        if criado:
            destino = FIXTURE / "node_modules"
            try:
                if destino.is_symlink():
                    destino.unlink()
                elif os.name == "nt":
                    subprocess.run(["cmd", "/c", "rmdir", str(destino)], capture_output=True, check=False)
                else:
                    shutil.rmtree(destino, ignore_errors=True)
            except OSError:
                pass


if __name__ == "__main__":
    sys.exit(main())
