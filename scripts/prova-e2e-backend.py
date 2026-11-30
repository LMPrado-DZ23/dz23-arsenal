#!/usr/bin/env python3
"""prova-e2e-backend.py — prova E2E contra um backend real com isolamento entre tenants.

Por que existe: a fixture estática prova detecção de defeito no DOM, mas não prova fluxo autenticado
nem isolamento de dados. Este script sobe um **backend de verdade** (`docs/evidence/e2e/fixture-app-full/app.py`,
com login por token e autorização por tenant) e roda **nove passos** em Chromium: login pela UI,
listagem filtrada, 404 para pedido de outro tenant, 200 para o próprio, 401 sem token, isolamento na
direção inversa, estado vazio de um tenant sem pedidos, link cruzado bloqueado na UI e acessibilidade
da tela de login.

Sai 0 só quando os nove passos passam; 1 se qualquer um falhar. É o mesmo desenho do preflight de
Postgres: ferramenta que precisa conseguir ficar vermelha.

Uso:
    python scripts/prova-e2e-backend.py [--json]

Requer Node com `@playwright/test` (instalação global serve) e Chromium do Playwright.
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
FIXTURE = RAIZ / "docs" / "evidence" / "e2e" / "fixture-app-full"
APP = FIXTURE / "app.py"
SPEC = FIXTURE / "e2e-backend.mjs"
PASSOS_ESPERADOS = 9


def _porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _garante_node_modules() -> bool:
    destino = FIXTURE / "node_modules"
    if destino.exists():
        return False
    npm = shutil.which("npm")
    if not npm:
        raise SystemExit("INVALID npm não está no PATH")
    raiz = subprocess.run([npm, "root", "-g"], capture_output=True, text=True, timeout=120).stdout.strip()
    if not raiz or not Path(raiz).is_dir():
        raise SystemExit("INVALID não achei o diretório global do npm")
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(destino), raiz], capture_output=True, check=False)
    else:
        destino.symlink_to(raiz, target_is_directory=True)
    return True


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="prova E2E contra backend fixture com isolamento entre tenants")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    if not APP.is_file() or not SPEC.is_file():
        print(f"INVALID fixture incompleta em {FIXTURE}", file=sys.stderr)
        return 2
    if not shutil.which("node"):
        print("INVALID node não está no PATH", file=sys.stderr)
        return 2

    criado = _garante_node_modules()
    porta = _porta_livre()
    base = f"http://127.0.0.1:{porta}"
    app = subprocess.Popen([sys.executable, str(APP), "--porta", str(porta)], cwd=str(FIXTURE),
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    saida: dict = {"fixture": str(FIXTURE.relative_to(RAIZ)), "base": "http://127.0.0.1:<porta>",
                   "passos_esperados": PASSOS_ESPERADOS}
    try:
        pronto = False
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"{base}/health", timeout=2) as r:
                    pronto = r.status == 200
                if pronto:
                    break
            except Exception:
                time.sleep(0.25)
        if not pronto:
            saida["erro"] = "backend não respondeu em /health"
            print(json.dumps(saida, indent=2, ensure_ascii=False) if args.json else saida["erro"])
            return 1

        r = subprocess.run(["node", str(SPEC), base], cwd=str(FIXTURE), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
        try:
            relatorio = json.loads(r.stdout)
        except json.JSONDecodeError:
            relatorio = {"stdout": r.stdout[-800:], "stderr": r.stderr[-800:]}
        saida["relatorio"] = relatorio
        saida["exit_node"] = r.returncode
        ok = (r.returncode == 0 and relatorio.get("falharam", 1) == 0
              and relatorio.get("passos") == PASSOS_ESPERADOS)
        saida["veredito"] = "PASS" if ok else "FALHOU"
        if args.json:
            print(json.dumps(saida, indent=2, ensure_ascii=False))
        else:
            print(f"passos: {relatorio.get('passaram', '?')}/{relatorio.get('passos', '?')} "
                  f"· console errors: {relatorio.get('console_errors', '?')}")
            for passo in relatorio.get("resultados", []):
                print(f"  {'OK ' if passo['ok'] else 'FAIL'} {passo['passo']}: {passo['detalhe']}")
            print(f"veredito: {saida['veredito']}")
        return 0 if ok else 1
    finally:
        app.terminate()
        try:
            app.wait(timeout=10)
        except subprocess.TimeoutExpired:
            app.kill()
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
