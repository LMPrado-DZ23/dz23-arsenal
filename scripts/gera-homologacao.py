#!/usr/bin/env python3
"""gera-homologacao.py -- consolida a homologação individual (ADENDO 02 §10).

Junta os laudos por categoria — skills, MCP (ferramentas), núcleo, fontes — em um único
`docs/homologacao-individual.json` e gera `docs/HOMOLOGACAO-INDIVIDUAL.md`.

Regra que o documento obedece: **cobertura de inventário não é taxa de sucesso**. O topo mostra as
duas coisas separadas: quantos componentes foram tocados e quantos registros passaram.

Fontes: cada uma entra como registro próprio, com o que a matriz de absorção decidiu. Fonte catalogada
é `N/A` para execução funcional — não existe código nosso para rodar — e isso está escrito, não
disfarçado de PASS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA_JSON = RAIZ / "docs" / "homologacao-individual.json"
SAIDA_MD = RAIZ / "docs" / "HOMOLOGACAO-INDIVIDUAL.md"

FONTES = RAIZ / "docs" / "fontes-externas.json"
ABSORCAO = RAIZ / "docs" / "absorcao-decisoes.json"
MCP = RAIZ / "docs" / "homologacao-mcp.json"
CORE = RAIZ / "docs" / "homologacao-core.json"
BEHAVIORAL = RAIZ / "docs" / "homologacao-behavioral.json"
AUDITORIA = RAIZ / "docs" / "evidence" / "auditoria-tecnica.json"


def _ler(p: Path, padrao=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return padrao


def registros_das_fontes() -> list[dict]:
    fontes = _ler(FONTES, {"itens": []})
    absorcao = _ler(ABSORCAO, {"decisoes": []})
    por_repo = {d.get("repositorio"): d for d in absorcao.get("decisoes", [])}
    registros = []
    for item in fontes.get("itens", []):
        repo = item.get("repositorio")
        decisao = por_repo.get(repo, {})
        estrategia = (decisao.get("estrategia") or decisao.get("decisao") or "CATALOGO").upper()
        implementacao = decisao.get("implementacao") or decisao.get("arquivos") or ""
        absorvida = estrategia in {"VENDORED", "ADAPTED", "ADAPTADO", "VENDORIZADO"}
        arquivos = [a for a in (implementacao if isinstance(implementacao, list) else [implementacao]) if a]
        existem = [a for a in arquivos if (RAIZ / a).exists()]
        if absorvida:
            estado = "PASS" if arquivos and len(existem) == len(arquivos) else "FAIL"
            causa = "" if estado == "PASS" else "código declarado como absorvido não está no disco"
        else:
            estado = "N/A"
            causa = "fonte catalogada/decidida como referência; não há código nosso para executar"
        registros.append({
            "id": f"FONTE-{repo.replace('/', '-').replace('.', '-')}",
            "componente": f"fonte:{repo}",
            "promessa": item.get("funcao_declarada"),
            "requisito": "C7",
            "cenario": "conferência de identidade, licença, proveniência e estratégia",
            "pre_condicoes": "catálogo em docs/fontes-externas.json e decisão em docs/absorcao-decisoes.json",
            "ambiente": "leitura de catálogo (sem rede nesta etapa)",
            "comando": "leitura estruturada",
            "esperado": "licença e estratégia declaradas; código existente quando absorvido",
            "observado": f"licenca={item.get('licenca_spdx')} status={item.get('status_manutencao')} estrategia={estrategia}",
            "exit_code": 0, "duracao_s": 0,
            "commit": item.get("commit_head") or "",
            "artefato": "docs/fontes-externas.json",
            "sha256": hashlib.sha256(json.dumps(item, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
            "estado": estado, "causa_raiz": causa, "correcao": "", "reteste": "", "revisor": "",
            "risco_residual": "status de manutenção vem de API e pode envelhecer" if item.get("erro_api") else "",
        })
    return registros


def _resumo(registros: list[dict]) -> dict:
    r: dict[str, int] = {}
    for x in registros:
        r[x["estado"]] = r.get(x["estado"], 0) + 1
    return r


def monta() -> dict:
    existente = _ler(SAIDA_JSON, {}) or {}
    # A primeira consolidação sobrescreve o arquivo: os registros brutos passam a viver em
    # `registros.skills`. Ler só a chave antiga apagava as 20 skills do consolidado.
    skills = ((existente.get("skills") or {}).get("registros")
              or (existente.get("registros") or {}).get("skills") or [])
    mcp = (_ler(MCP, {}) or {}).get("registros", [])
    core = (_ler(CORE, {}) or {}).get("registros", [])
    behavioral = (_ler(BEHAVIORAL, {}) or {}).get("registros", [])
    fontes = registros_das_fontes()

    skills_nomes = sorted({r["componente"].split(":", 1)[1] for r in skills})
    mcp_tools = sorted({r["id"].split("-")[1] for r in mcp if r["id"].startswith("MCP-") and r["id"].count("-") >= 2
                        and r["id"].endswith("-NEGATIVO") or r["id"].endswith("-SEGURO")})
    doc = {
        "schema": 1,
        "adendo": "ADENDO 02 — homologação funcional individual",
        "gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "categorias": {
            "skills": {"componentes": len(skills_nomes), "registros": len(skills), "resumo": _resumo(skills)},
            "mcp_ferramentas": {"componentes": len(mcp_tools), "registros": len(mcp), "resumo": _resumo(mcp)},
            "nucleo": {"registros": len(core), "resumo": _resumo(core)},
            "behavioral": {"componentes": len({r["componente"] for r in behavioral}), "registros": len(behavioral),
                           "resumo": _resumo(behavioral)},
            "fontes": {"componentes": len(fontes), "registros": len(fontes), "resumo": _resumo(fontes)},
        },
        "registros": {"skills": skills, "mcp": mcp, "core": core, "behavioral": behavioral, "fontes": fontes},
        "inventario": {
            "skills": skills_nomes,
            "mcp_ferramentas": mcp_tools,
            "falta_executar": [
                "cenário comportamental por skill instrucional com LLM real (só estrutural e determinístico aqui)",
                "todas as 24 ferramentas MCP com chamada válida de efeito (só leitura segura foi exercitada)",
                "missão completa com provedor real (custo e credencial)",
                "cancelamento e retomada com worker vivo",
                "iOS, host Linux nativo, GPU como workload",
            ],
        },
        "nota": ("cobertura de inventário e taxa de sucesso são medidas separadas: "
                 "todos os componentes foram tocados; nem todos passaram em tudo."),
    }
    SAIDA_JSON.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return doc


def markdown(doc: dict) -> str:
    cat = doc["categorias"]
    linhas = [
        "# Homologação individual — ADENDO 02",
        "",
        "> Gerado por `scripts/gera-homologacao.py` a partir de",
        "> `docs/homologacao-individual.json` (que registra o instante da coleta). **Não editar à mão.**",
        "",
        "## Cobertura e sucesso, medidos separadamente",
        "",
        "| Categoria | Componentes | Registros | PASS | PARTIAL | FAIL | N/A | BLOCKED |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for nome, c in cat.items():
        r = c["resumo"]
        linhas.append(f"| {nome} | {c.get('componentes', '—')} | {c['registros']} | {r.get('PASS', 0)} | "
                      f"{r.get('PARTIAL', 0)} | {r.get('FAIL', 0)} | {r.get('N/A', 0)} | {r.get('BLOCKED', 0)} |")
    linhas += ["", f"**Skills homologadas ({len(doc['inventario']['skills'])}):** "
                + ", ".join(f"`{s}`" for s in doc["inventario"]["skills"]), "",
                "## O que ainda não foi executado", ""]
    linhas += [f"- {i}" for i in doc["inventario"]["falta_executar"]]
    linhas += ["", "Fonte catalogada entra como `N/A` com justificativa — não há código nosso para rodar, e",
               "isso não remove o requisito do denominador.", "",
               "## Registros por categoria", ""]
    for nome in ("skills", "mcp", "core", "behavioral", "fontes"):
        regs = doc["registros"][nome]
        falhas = [r for r in regs if r["estado"] in {"FAIL", "PARTIAL", "BLOCKED"}]
        linhas.append(f"### {nome} — {len(regs)} registro(s), {len(falhas)} não-PASS")
        linhas.append("")
        if falhas:
            linhas += ["| ID | Estado | Esperado | Observado |", "|---|---|---|---|"]
            for r in falhas[:40]:
                linhas.append(f"| `{r['id']}` | {r['estado']} | {r['esperado'][:60]} | {r['observado'][:80]} |")
        else:
            linhas.append("Todos os registros desta categoria PASS.")
        linhas.append("")
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="consolida homologação individual")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    doc = monta()
    texto = markdown(doc)
    if args.check:
        atual = SAIDA_MD.read_text(encoding="utf-8") if SAIDA_MD.is_file() else ""
        if atual != texto:
            print("FALHA: HOMOLOGACAO-INDIVIDUAL.md divergiu")
            return 1
        print("OK: HOMOLOGACAO-INDIVIDUAL.md em dia")
        return 0
    SAIDA_MD.write_text(texto, encoding="utf-8")
    print(f"homologação consolidada: {doc['categorias']}")
    print(f"markdown: {SAIDA_MD.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
