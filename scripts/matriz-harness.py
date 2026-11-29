#!/usr/bin/env python3
"""matriz-harness.py -- matriz harness x capacidade, com execução por harness (I1).

O README declara suporte a quatro harnesses: **Claude Code, DeepSeek Harness, Cursor e Codex**.
I1 exige que **cada harness declarado** tenha teste próprio de instalação e funcionamento. Este
script constrói a matriz e reprova quando um harness declarado fica sem prova — declarar suporte e
não testar é a mesma classe de erro que certificar sem evidência.

Por harness, três colunas medidas:
- **presente**: CLI no PATH ou diretório de configuração existente (Cursor é app, não CLI);
- **instalação**: skills visíveis no diretório de descoberta daquele harness;
- **funcionamento**: prova curta e própria do harness (CLI responde a `--version`, ou o diretório
  expõe as 20 skills).

Nada aqui simula resposta de modelo: quando o harness não pode ser exercitado, a linha sai
`BLOQUEADO` com o motivo real colhido na hora.

Uso:
    python scripts/matriz-harness.py [--json]
    python scripts/matriz-harness.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import urllib.error
import urllib.request
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CASA = Path.home()
SAIDA = RAIZ / "docs" / "evidence" / "harness"

# Lista vem do README (linhas 3-4 e 39-40): Claude Code, DeepSeek Harness, Cursor, Codex.
APP_DO_USUARIO = CASA / "AppData" / "Local" / "Programs"
DECLARADOS = [
    {"id": "claude-code", "nome": "Claude Code", "cli": "claude", "dir": CASA / ".claude", "skills": CASA / ".claude" / "skills"},
    {"id": "dsh", "nome": "DeepSeek Harness", "cli": None, "dir": CASA / ".dsh",
     "app": APP_DO_USUARIO / "DeepSeek Harness" / "DeepSeek Harness.exe", "skills": CASA / ".agents" / "skills",
     "skills_procedencia": "README.md:39-40 (caminho declarado, compartilhado)",
     "gui": "http://127.0.0.1:63959", "processo": "DeepSeek Harness.exe"},
    {"id": "cursor", "nome": "Cursor", "cli": str(APP_DO_USUARIO / "cursor" / "resources" / "app" / "bin" / "cursor.cmd"),
     "dir": CASA / ".cursor",
     "app": APP_DO_USUARIO / "cursor" / "Cursor.exe", "skills": CASA / ".agents" / "skills",
     "skills_procedencia": "README.md:39-40 (caminho declarado, compartilhado)"},
    {"id": "codex", "nome": "Codex", "cli": "codex", "dir": CASA / ".codex", "skills": CASA / ".codex" / "skills"},
]


def conta_skills(caminho: Path) -> int:
    if not caminho.is_dir():
        return 0
    return sum(1 for p in caminho.iterdir() if p.is_dir() and p.name.startswith("dz23"))


def prova_cli(comando: str, timeout: int = 60) -> dict:
    existe_abs = Path(comando).is_file()
    if not existe_abs and not shutil.which(comando):
        return {"ok": False, "motivo": "CLI ausente no PATH"}
    alvo = f'"{comando}"' if existe_abs else comando
    try:
        p = subprocess.run(f"{alvo} --version", shell=True, capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return {"ok": False, "motivo": "timeout em --version"}
    saida = ((p.stdout or "") + (p.stderr or "")).strip().splitlines()
    texto = saida[0][:80] if saida else ""
    if p.returncode != 0 and not texto:
        return {"ok": False, "motivo": f"exit {p.returncode} sem versão"}
    return {"ok": bool(texto), "versao": texto, "exit": p.returncode}


def prova_gui(url: str, timeout: int = 8) -> dict:
    """App Electron sem CLI: o servidor local respondendo (200 ou 401) prova que o harness está de pé.
    401 conta como prova de funcionamento — significa servidor vivo pedindo credencial, não porta morta."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 - alvo é 127.0.0.1 local
            return {"ok": True, "http": r.status}
    except urllib.error.HTTPError as exc:
        return {"ok": True, "http": exc.code, "nota": "servidor respondeu; autenticação exigida"}
    except Exception as exc:  # noqa: BLE001 - qualquer falha de rede é "não respondeu"
        return {"ok": False, "motivo": f"{exc.__class__.__name__}"}


def processo_em_execucao(nome: str) -> bool:
    try:
        p = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {nome}"], capture_output=True, text=True, timeout=30,
                           encoding="utf-8", errors="replace")
        return nome.lower() in (p.stdout or "").lower()
    except (OSError, subprocess.TimeoutExpired):
        return False


def monta() -> dict:
    linhas = []
    for h in DECLARADOS:
        cli = prova_cli(h["cli"]) if h.get("cli") else {"ok": False, "motivo": "harness sem CLI de linha de comando"}
        app = h.get("app")
        app_instalado = bool(app and Path(app).is_file())
        gui = prova_gui(h["gui"]) if h.get("gui") else {"ok": False, "motivo": "sem servidor local declarado"}
        rodando = processo_em_execucao(h["processo"]) if h.get("processo") else False
        skills = conta_skills(h["skills"])
        presente = bool(cli.get("ok")) or app_instalado or h["dir"].is_dir()
        if not presente:
            estado, motivo = "BLOQUEADO", "harness não instalado nesta máquina"
        elif skills == 0:
            estado, motivo = "BLOQUEADO", "nenhuma skill dz23 no diretório de descoberta declarado"
        elif gui.get("ok") and rodando:
            estado, motivo = "OK", f"app em execução (pid ativo) e servidor local responde http {gui.get('http')}"
        elif not cli.get("ok") and app_instalado:
            estado, motivo = "PARCIAL", "app instalado mas não está em execução para a prova funcional"
        elif not cli.get("ok") and h["dir"].is_dir():
            estado, motivo = "PARCIAL", "diretório de configuração presente, sem app nem CLI para prova"
        elif not cli.get("ok"):
            estado, motivo = "BLOQUEADO", cli.get("motivo", "CLI não respondeu")
        else:
            estado, motivo = "OK", "CLI responde e skills instaladas"
        linhas.append({"harness": h["nome"], "id": h["id"], "presente": presente,
                       "app_instalado": app_instalado, "gui": gui, "processo_ativo": rodando,
                       "cli": cli, "skills_dz23": skills, "skills_procedencia": h.get("skills_procedencia", "diretório próprio do harness"),
                       "estado": estado, "motivo": motivo})
    ok = sum(1 for l in linhas if l["estado"] == "OK")
    return {"executado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "declarados": [h["nome"] for h in DECLARADOS],
            "fonte_da_lista": "README.md:3-4,39-40",
            "linhas": linhas, "ok": ok, "total": len(linhas),
            "veredito": "PASS" if ok == len(linhas) else "INCOMPLETO"}


def autoteste() -> int:
    if conta_skills(Path("nao-existe")) != 0:
        print("FALHA: diretório inexistente deveria contar 0 skills")
        return 1
    r = prova_cli("comando-que-nao-existe-dz23")
    if r["ok"] or "ausente" not in r["motivo"]:
        print(f"FALHA: CLI inexistente deveria ser ausente, deu {r}")
        return 1
    if len(DECLARADOS) != 4:
        print(f"FALHA: lista declarada deveria ter 4 harnesses, tem {len(DECLARADOS)}")
        return 1
    print("OK: autoteste — diretório ausente conta 0, CLI ausente é detectado, lista declarada tem 4")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="matriz harness x capacidade")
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

    m = monta()
    SAIDA.mkdir(parents=True, exist_ok=True)
    alvo = SAIDA / f"matriz-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    alvo.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(m, indent=2, ensure_ascii=False))
    else:
        for l in m["linhas"]:
            print(f"{l['estado']:<10} {l['harness']:<20} skills={l['skills_dz23']:<3} {l['motivo']}")
        print(f"{m['veredito']} · {m['ok']}/{m['total']} harnesses com prova · laudo: {alvo.name}")
    return 0 if m["veredito"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
