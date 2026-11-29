#!/usr/bin/env python3
"""verifica-fontes.py -- mede as 28 fontes do §5 do Goal Master v2.0, uma por uma.

O §5 lista 28 URLs e o §27 exige que status de manutencao seja verificado com evidencia datada,
sem presumir que continua atual ("Nao presuma status de manutencao a partir de erro de acesso").
Este script produz a evidencia bruta: licenca declarada pela API, arquivamento, ultimo push,
commit HEAD via `git ls-remote` e, quando a API falha, o motivo literal.

Nao instala nada, nao clona, nao executa codigo de terceiro. So le metadados publicos.

Saida: docs/fontes-externas.json (regeneravel; o que e julgamento fica em docs/absorcao-decisoes.json).

Uso:
    python scripts/verifica-fontes.py             # mede tudo e escreve o JSON
    python scripts/verifica-fontes.py --check     # falha se o JSON no disco divergir da medicao
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALVO = RAIZ / "docs" / "fontes-externas.json"
GOAL = "C:/Users/lmpra/Downloads/DZ23_Arsenal_GOAL_MASTER_v2_FINAL.txt"

# Lista literal do §5 (linhas 32-59), na ordem em que aparece. O §22 pede "matriz de absorção das
# 28 fontes"; a lista tem 28 URLs (o texto do prompt anterior dizia 26 -- divergencia registrada).
FONTES = [
    ("seguranca-defensiva", "vxcontrol/pentagi", "coordenacao, memoria, observabilidade e tarefas defensivas"),
    ("seguranca-defensiva", "BaaRai/ARTEX", "grafo de evidencias, rastreabilidade e aprovacao humana"),
    ("seguranca-defensiva", "gadievron/raptor", "analise estatica, SCA, testes isolados e correcao"),
    ("engenharia-reversa", "morluto/rea", "analise autorizada de binarios, Electron, .NET, APK e firmware"),
    ("computer-use-mobile", "wonderwhy-er/DesktopCommanderMCP", "arquivos, terminal, processos e busca"),
    ("computer-use-mobile", "mobile-next/mobile-mcp", "acessibilidade e testes Android/iOS"),
    ("computer-use-mobile", "google/artemis", "ADB, Logcat e diagnostico"),
    ("computer-use-mobile", "bytedance/UI-TARS-desktop", "interpretacao visual e GUI"),
    ("computer-use-mobile", "ayoubmep/omnibridge-mcp", "integracao CAD/BIM/3D"),
    ("web-dados", "apify/apify-mcp-server", "crawling, extracao estruturada e schemas"),
    ("web-dados", "Pomerado/pomerado", "conectores autorizados e deterministicos"),
    ("web-dados", "JCodesMore/ai-website-cloner-template", "reconstrucao de interfaces autorizadas"),
    ("harness-engenharia", "obra/superpowers", "requisitos, TDD, worktrees, revisao"),
    ("harness-engenharia", "affaan-m/ECC", "memoria, contexto e workflows"),
    ("harness-engenharia", "anthropics/claude-plugins-official", "plugins selecionados"),
    ("harness-engenharia", "vercel-labs/skills", "descoberta, instalacao e versionamento"),
    ("harness-engenharia", "openai/codex-plugin-cc", "delegacao e revisao cruzada"),
    ("harness-engenharia", "caldoai/skills", "refatoracao e qualidade de testes"),
    ("design-multimidia", "nexu-io/open-design", "workspace e design systems"),
    ("design-multimidia", "shinyobjectz/raea", "renderizacao e motion"),
    ("design-multimidia", "nextlevelbuilder/ui-ux-pro-max-skill", "tokens, tipografia e padroes"),
    ("design-multimidia", "Nutlope/hallmark", "qualidade visual e reducao de interfaces genericas"),
    ("design-multimidia", "arjun988/blender-skills", "pipeline 3D"),
    ("revisao-compliance", "alibaba/open-code-review", "revisao deterministica e contextual"),
    ("revisao-compliance", "Human-Agent-Society/reef", "feedback e aprendizado controlado"),
    ("revisao-compliance", "mjmirza/app-store-compliance", "gates de publicacao mobile"),
    ("robotica-provedores", "ob-f/OpenBot", "arquitetura de hardware, simulacao e telemetria"),
    ("robotica-provedores", "deepseek-ai/awesome-deepseek-integration", "catalogo de integracoes, nao motor executavel"),
]

API = "https://api.github.com/repos/"
UA = {"User-Agent": "dz23-arsenal-verifica-fontes", "Accept": "application/vnd.github+json"}


def api(repo: str) -> dict:
    """Le metadados publicos. Devolve dict com 'ok' e os campos, ou 'erro' literal."""
    req = urllib.request.Request(API + repo, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
            return {
                "ok": True,
                "full_name": d.get("full_name"),
                "html_url": d.get("html_url"),
                "license": (d.get("license") or {}).get("spdx_id"),
                "archived": bool(d.get("archived")),
                "disabled": bool(d.get("disabled")),
                "fork": bool(d.get("fork")),
                "pushed_at": d.get("pushed_at"),
                "default_branch": d.get("default_branch"),
                "stargazers": d.get("stargazers_count"),
                "description": (d.get("description") or "")[:200],
            }
    except urllib.error.HTTPError as exc:
        corpo = ""
        try:
            corpo = exc.read().decode("utf-8", "replace")[:200]
        except OSError:
            pass
        return {"ok": False, "http": exc.code, "erro": str(exc.reason), "corpo": corpo}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"ok": False, "http": None, "erro": str(exc), "corpo": ""}


def head_sha(repo: str) -> dict:
    """Commit HEAD e branch padrao sem clonar. `git ls-remote` nao consome cota de API.

    Formato com --symref (duas linhas, TAB antes de HEAD):
        ref: refs/heads/main	HEAD
        <sha>	HEAD
    A primeira versao procurava "HEAD" na coluna 0 e nunca achava o sha.
    """
    try:
        p = subprocess.run(["git", "ls-remote", "--symref", "https://github.com/" + repo, "HEAD"],
                           capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"ok": False, "erro": str(exc)}
    if p.returncode != 0:
        return {"ok": False, "erro": (p.stderr or "").strip()[:200]}
    sha = None
    branch = None
    for linha in (p.stdout or "").splitlines():
        partes = linha.split()
        if not partes:
            continue
        if partes[0] == "ref:" and partes[-1] == "HEAD" and len(partes) >= 3:
            branch = partes[1].rsplit("/", 1)[-1]
        elif partes[-1] == "HEAD" and len(partes) >= 2 and len(partes[0]) >= 40:
            sha = partes[0]
    return {"ok": bool(sha), "sha": sha, "branch": branch, "erro": None if sha else "sem HEAD"}


def classifica(meta: dict, sha: dict, agora: datetime) -> tuple[str, str]:
    """(status, motivo) no vocabulario do §27: ATIVO, ESPORADICO, ARQUIVADO, REMOVIDO, NAO_VERIFICADO."""
    if not meta.get("ok"):
        if meta.get("http") == 404:
            return "REMOVIDO", "API devolveu 404 (repositorio inexistente ou sem acesso publico)"
        if meta.get("http") == 403 and "rate limit" in (meta.get("corpo") or "").lower():
            return "NAO_VERIFICADO", "cota da API esgotada; refazer depois"
        return "NAO_VERIFICADO", f"API falhou: http={meta.get('http')} erro={meta.get('erro')}"
    if meta.get("archived"):
        return "ARQUIVADO", "API declara archived=true"
    if meta.get("disabled"):
        return "REMOVIDO", "API declara disabled=true"
    if not sha.get("ok"):
        return "NAO_VERIFICADO", f"git ls-remote falhou: {sha.get('erro')}"
    empurrado = meta.get("pushed_at")
    if not empurrado:
        return "NAO_VERIFICADO", "API sem pushed_at"
    quando = datetime.fromisoformat(empurrado.replace("Z", "+00:00"))
    idade = agora - quando
    if idade <= timedelta(days=180):
        return "ATIVO", f"ultimo push em {empurrado[:10]} ({idade.days} dias)"
    if idade <= timedelta(days=540):
        return "ESPORADICO", f"ultimo push em {empurrado[:10]} ({idade.days} dias)"
    return "ESPORADICO", f"ultimo push em {empurrado[:10]} ({idade.days} dias, acima de 540)"


def mede(reusar_api: bool = False) -> dict:
    agora = datetime.now(timezone.utc)
    anteriores: dict[str, dict] = {}
    if reusar_api and ALVO.is_file():
        try:
            for item in json.loads(ALVO.read_text(encoding="utf-8")).get("itens", []):
                # só reaproveita metadado que veio da API (http_api None e erro None)
                if item.get("erro_api") is None and item.get("http_api") is None:
                    anteriores[item["repositorio"]] = item
        except (json.JSONDecodeError, KeyError, TypeError):
            anteriores = {}

    itens = []
    for grupo, repo, funcao in FONTES:
        antes = anteriores.get(repo)
        if antes:
            meta = {
                "ok": True,
                "license": antes.get("licenca_spdx"),
                "archived": antes.get("arquivado"),
                "disabled": False,
                "fork": antes.get("fork"),
                "pushed_at": antes.get("ultimo_push"),
                "default_branch": antes.get("branch_padrao"),
                "stargazers": antes.get("estrelas"),
                "description": "",
            }
        else:
            meta = api(repo)
        sha = head_sha(repo)
        status, motivo = classifica(meta, sha, agora)
        itens.append({
            "grupo": grupo,
            "repositorio": repo,
            "url": "https://github.com/" + repo,
            "funcao_declarada": funcao,
            "status_manutencao": status,
            "motivo_status": motivo,
            "licenca_spdx": meta.get("license") if meta.get("ok") else None,
            "arquivado": meta.get("archived") if meta.get("ok") else None,
            "fork": meta.get("fork") if meta.get("ok") else None,
            "ultimo_push": meta.get("pushed_at") if meta.get("ok") else None,
            "branch_padrao": meta.get("default_branch") if meta.get("ok") else None,
            "estrelas": meta.get("stargazers") if meta.get("ok") else None,
            "commit_head": sha.get("sha"),
            "erro_api": None if meta.get("ok") else meta.get("erro"),
            "http_api": meta.get("http"),
        })
    return {
        "schema": 1,
        "fonte_do_goal": GOAL,
        "secao": "5 - Fontes obrigatorias e absorcao tecnologica",
        "verificado_em": agora.isoformat(timespec="seconds"),
        "total": len(itens),
        "politica": "status derivado de API + git ls-remote; 'Nao presuma status de manutencao a partir de erro de acesso' (§27)",
        "itens": itens,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="verifica as 28 fontes externas do Goal Master v2.0")
    ap.add_argument("--check", action="store_true", help="compara com o JSON do disco (ignora timestamp)")
    ap.add_argument("--reusar-api", action="store_true", help="nao chama a API de novo; reaproveita metadados ja medidos")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    dados = mede(reusar_api=args.reusar_api)
    por_status: dict[str, int] = {}
    for i in dados["itens"]:
        por_status[i["status_manutencao"]] = por_status.get(i["status_manutencao"], 0) + 1
    resumo = " · ".join(f"{k}={v}" for k, v in sorted(por_status.items()))

    if args.check:
        if not ALVO.is_file():
            print(f"FALHA: {ALVO.relative_to(RAIZ)} ausente")
            return 1
        disco = json.loads(ALVO.read_text(encoding="utf-8"))
        if disco.get("itens") != dados["itens"]:
            print("FALHA: medicoes divergem do disco — alguma fonte mudou de estado")
            return 1
        print(f"OK: 28 fontes conferem · {resumo}")
        return 0

    ALVO.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"medicao escrita em {ALVO.relative_to(RAIZ)} · {dados['total']} fontes")
    print(resumo)
    nao_verificadas = [i["repositorio"] for i in dados["itens"] if i["status_manutencao"] in {"NAO_VERIFICADO", "REMOVIDO"}]
    if nao_verificadas:
        print("atencao: " + ", ".join(nao_verificadas))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
