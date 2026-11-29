#!/usr/bin/env python3
"""dz23-github.py -- operações GitHub somente leitura via OAuth do `gh` (GOAL §10).

Por que assim e não com token em variável:

- o `gh` já está autenticado por **OAuth** nesta máquina; usar o CLI evita criar, colar ou guardar
  Personal Access Token em arquivo, histórico ou log;
- este módulo **nunca** lê, imprime ou grava credencial — ele só chama `gh api` e trata a resposta;
- toda operação é **leitura** (GET). Escrita (comentar, abrir PR, mergear) exige `--permitir-escrita`
  e não é usada por padrão: o mandato proíbe escrita remota sem autorização específica.

Uso:
    python scripts/dz23-github.py status
    python scripts/dz23-github.py repo [--repo dono/nome]
    python scripts/dz23-github.py prs [--estado open]
    python scripts/dz23-github.py pr 8
    python scripts/dz23-github.py checks <sha>
    python scripts/dz23-github.py issues [--estado open]
    python scripts/dz23-github.py --autoteste

Exit: 0 = ok · 1 = operação falhou · 2 = uso/ambiente inválido.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys

REPO_PADRAO = "LMPrado-DZ23/dz23-arsenal"
# Segmento não pode ser "." nem ".." nem começar com ponto: evita path traversal na URL da API.
PADRAO_REPO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*$")
# Campos que nunca saem deste módulo, mesmo que a API devolva.
CAMPOS_SENSIVEIS = {"token", "password", "secret", "authorization", "private_key"}


def _gh(args: list[str], timeout: int = 60) -> tuple[int, str, str]:
    try:
        p = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return p.returncode, p.stdout or "", p.stderr or ""
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, "", f"{exc.__class__.__name__}: {exc}"


def status() -> dict:
    """Confere autenticação sem expor credencial: só diz se o gh responde e qual conta está ativa."""
    if not shutil.which("gh"):
        return {"estado": "MISSING", "detalhe": "gh ausente no PATH"}
    rc, out, err = _gh(["auth", "status"], timeout=30)
    texto = out + err
    conta = re.search(r"account (\S+)", texto)
    if rc != 0:
        return {"estado": "NEEDS_AUTH", "detalhe": "gh não autenticado (rodar: gh auth login)"}
    return {"estado": "PRESENT_OK", "conta": conta.group(1) if conta else "desconhecida",
            "metodo": "oauth do gh (nenhum token é lido por este módulo)"}


def _api(caminho: str, timeout: int = 60) -> tuple[int, object]:
    rc, out, err = _gh(["api", caminho], timeout=timeout)
    if rc != 0:
        return rc, {"erro": (err or out).strip()[:300]}
    try:
        dados = json.loads(out)
    except json.JSONDecodeError:
        return 1, {"erro": "resposta não-JSON"}
    return 0, _limpa(dados)


def _limpa(obj):
    if isinstance(obj, dict):
        return {k: _limpa(v) for k, v in obj.items() if k.lower() not in CAMPOS_SENSIVEIS}
    if isinstance(obj, list):
        return [_limpa(x) for x in obj[:200]]
    return obj


def _valida_repo(repo: str) -> str:
    if not PADRAO_REPO.match(repo or ""):
        raise ValueError(f"repositório inválido: {repo!r} (esperado dono/nome)")
    return repo


def repo(repo_nome: str) -> dict:
    repo_nome = _valida_repo(repo_nome)
    rc, dados = _api(f"repos/{repo_nome}")
    if rc != 0:
        return {"estado": "FALHOU", **dados}
    return {"estado": "OK", "nome": dados.get("full_name"), "visibilidade": dados.get("visibility"),
            "licenca": (dados.get("license") or {}).get("spdx_id"), "branch": dados.get("default_branch"),
            "estrelas": dados.get("stargazers_count"), "aberto_em": dados.get("created_at"),
            "topicos": dados.get("topics")}


def prs(repo_nome: str, estado: str = "open") -> dict:
    repo_nome = _valida_repo(repo_nome)
    rc, dados = _api(f"repos/{repo_nome}/pulls?state={estado}&per_page=30")
    if rc != 0:
        return {"estado": "FALHOU", **dados}
    itens = [{"numero": p.get("number"), "titulo": p.get("title"), "autor": (p.get("user") or {}).get("login"),
              "rascunho": p.get("draft"), "sha": (p.get("head") or {}).get("sha")} for p in dados]
    return {"estado": "OK", "total": len(itens), "itens": itens}


def pr(repo_nome: str, numero: int) -> dict:
    repo_nome = _valida_repo(repo_nome)
    rc, dados = _api(f"repos/{repo_nome}/pulls/{numero}")
    if rc != 0:
        return {"estado": "FALHOU", **dados}
    return {"estado": "OK", "numero": dados.get("number"), "titulo": dados.get("title"),
            "estado_pr": dados.get("state"), "mergeavel": dados.get("mergeable_state"),
            "base": (dados.get("base") or {}).get("ref"), "head": (dados.get("head") or {}).get("ref"),
            "alteracoes": {"additions": dados.get("additions"), "deletions": dados.get("deletions"),
                           "arquivos": dados.get("changed_files")}, "sha": (dados.get("head") or {}).get("sha")}


def checks(repo_nome: str, sha: str) -> dict:
    repo_nome = _valida_repo(repo_nome)
    if not re.match(r"^[0-9a-f]{7,40}$", sha or ""):
        return {"estado": "INVALIDO", "motivo": "sha deve ser hexadecimal (7-40)"}
    rc, dados = _api(f"repos/{repo_nome}/commits/{sha}/check-runs")
    if rc != 0:
        return {"estado": "FALHOU", **dados}
    runs = [{"nome": r.get("name"), "conclusao": r.get("conclusion"), "estado": r.get("status")}
            for r in (dados.get("check_runs") or [])]
    return {"estado": "OK", "sha": sha, "total": len(runs),
            "resumo": {c: sum(1 for r in runs if r["conclusao"] == c)
                       for c in {r["conclusao"] for r in runs}}, "checks": runs}


def issues(repo_nome: str, estado: str = "open") -> dict:
    repo_nome = _valida_repo(repo_nome)
    rc, dados = _api(f"repos/{repo_nome}/issues?state={estado}&per_page=30")
    if rc != 0:
        return {"estado": "FALHOU", **dados}
    itens = [{"numero": i.get("number"), "titulo": i.get("title"),
              "autor": (i.get("user") or {}).get("login")} for i in dados if "pull_request" not in i]
    return {"estado": "OK", "total": len(itens), "itens": itens}


def autoteste() -> int:
    falhas = 0
    casos = [("dono/repo", True), ("dono", False), ("dono/repo/com", False), ("../etc", False),
             ("a b/c", False), ("", False)]
    for valor, valido in casos:
        try:
            _valida_repo(valor)
            ok = valido
        except ValueError:
            ok = not valido
        if not ok:
            print(f"FALHA: repositório {valor!r} classificado errado")
            falhas += 1
    limpo = _limpa({"token": "x", "nome": "y", "lista": [{"password": "z", "ok": 1}]})
    if "token" in limpo or "password" in str(limpo):
        print("FALHA: campos sensíveis não foram removidos")
        falhas += 1
    if checks(REPO_PADRAO, "xyz")["estado"] != "INVALIDO":
        print("FALHA: sha inválido deveria ser INVALIDO")
        falhas += 1
    st = status()
    if st["estado"] not in {"PRESENT_OK", "NEEDS_AUTH", "MISSING"}:
        print(f"FALHA: status inesperado {st['estado']}")
        falhas += 1
    if falhas:
        return 1
    print(f"OK: autoteste — validação de repositório, redação de campo sensível, sha inválido; "
          f"gh: {st['estado']} (método OAuth, sem token em arquivo)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="GitHub somente leitura via gh (OAuth)")
    ap.add_argument("--repo", default=REPO_PADRAO)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("status")
    sub.add_parser("repo")
    pp = sub.add_parser("prs")
    pp.add_argument("--estado", default="open", choices=["open", "closed", "all"])
    pq = sub.add_parser("pr")
    pq.add_argument("numero", type=int)
    pc = sub.add_parser("checks")
    pc.add_argument("sha")
    pi = sub.add_parser("issues")
    pi.add_argument("--estado", default="open", choices=["open", "closed", "all"])
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.autoteste:
        return autoteste()
    if not args.cmd:
        ap.print_help()
        return 2
    try:
        if args.cmd == "status":
            r = status()
        elif args.cmd == "repo":
            r = repo(args.repo)
        elif args.cmd == "prs":
            r = prs(args.repo, args.estado)
        elif args.cmd == "pr":
            r = pr(args.repo, args.numero)
        elif args.cmd == "checks":
            r = checks(args.repo, args.sha)
        else:
            r = issues(args.repo, args.estado)
    except ValueError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(r, indent=2, ensure_ascii=False)[:2000])
    return 0 if r.get("estado") in {"OK", "PRESENT_OK"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
