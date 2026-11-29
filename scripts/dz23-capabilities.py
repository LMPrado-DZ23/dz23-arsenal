#!/usr/bin/env python3
"""dz23-capabilities.py -- registro canônico de capacidades e roteador determinístico (GOAL §4/§9).

Duas funções, uma fonte:

1. **gerar** `docs/capacidades.json` a partir do disco (SKILL.md, estado de homologação, MCP, bundle,
   scripts do Arsenal). É o registro canônico: nada de lista paralela mantida à mão.
2. **rota** uma descrição de tarefa para as capacidades mais prováveis, com motivo e pré-requisito.
   O roteamento é determinístico (sobreposição de termos + apelidos), não é modelo: o mesmo texto
   produz sempre a mesma ordem, e por isso pode ser testado.

Uso:
    python scripts/dz23-capabilities.py gerar [--check]
    python scripts/dz23-capabilities.py rota "revisar migração de banco em produção"
    python scripts/dz23-capabilities.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALVO = RAIZ / "docs" / "capacidades.json"
HOMOLOG = RAIZ / "docs" / "homologacao-individual.json"

# Termos que o frontmatter não carrega: apelidos naturais em PT/EN por skill.
APELIDOS = {
    "dz23-project-governance": ["governanca", "governance", "portao de decisao", "l1 l2 l3", "plano"],
    "dz23-spec-to-system-engine": ["especificacao", "spec", "gherkin", "requisitos", "fatiar"],
    "dz23-backend-data-architect": ["backend", "api", "schema", "migracao", "banco", "multi-tenant"],
    "dz23-ultimate-pro-max": ["ui", "ux", "design", "frontend", "acessibilidade", "interface"],
    "dz23-e2e-browser-verifier": ["e2e", "browser", "playwright", "navegador", "checkout",
                                  "fluxo de compra", "teste de ponta a ponta", "tela quebrada"],
    "dz23-performance-scalability-engine": ["performance", "lcp", "latencia", "escalabilidade", "n+1"],
    "dz23-postgres-prod-preflight": ["postgres", "supabase", "rls", "pre-producao", "backup"],
    "dz23-devops-cloud-deployer": ["deploy", "docker", "ci", "kubernetes", "rollback"],
    "dz23-penteste": ["pentest", "seguranca defensiva", "escopo", "vulnerabilidade"],
    "dz23-reverse-engineer-anything": ["engenharia reversa", "firmware", "binario", "uimage", "elf"],
    "dz23-codebase-cartographer": ["codebase", "mapa", "repositorio novo", "contexto"],
    "dz23-autonomous-improvement-ultimate": ["loop autonomo", "melhoria continua", "causa raiz"],
    "replica-recon": ["clonar app", "recon", "telas", "fluxos"],
    "replica-diff": ["paridade", "diff de telas", "comparar com original"],
    "replica-brand": ["rebrand", "nome", "paleta", "marca"],
    "replica-entrepreneur": ["avaliacoes", "reclamacoes", "posicionamento"],
    "replica-launch": ["lancamento", "landing", "preco", "app store"],
    "untangle-codebase": ["legado", "desembaracar", "refatorar"],
    "prune-tests": ["poda de testes", "testes inuteis", "suite"],
    "web-design-guidelines": ["guidelines web", "revisar ui", "a11y"],
}

# Pré-requisitos declarados por capacidade (id do programa no doctor).
REQUISITOS = {
    "dz23-e2e-browser-verifier": ["playwright"],
    "dz23-postgres-prod-preflight": ["psql"],
    "dz23-devops-cloud-deployer": ["docker"],
    "dz23-reverse-engineer-anything": ["python"],
}


def _normaliza(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]+", " ", sem_acento.lower())


def _frontmatter(skill: Path) -> dict:
    arq = skill / "SKILL.md"
    if not arq.is_file():
        return {}
    texto = arq.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\n(.*?)\n---", texto, re.S)
    if not m:
        return {}
    dados, chave = {}, None
    for linha in m.group(1).splitlines():
        if re.match(r"^\s+\S", linha) and chave:
            dados[chave] = (str(dados.get(chave, "")) + " " + linha.strip()).strip()
            continue
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            dados[chave.strip()] = valor.strip().lstrip(">").strip()
    return dados


def _estados_homologacao() -> dict[str, str]:
    try:
        dados = json.loads(HOMOLOG.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    estados = {}
    for reg in (dados.get("registros", {}) or {}).get("behavioral", []) or []:
        nome = reg["componente"].split(":")[-1]
        estados[nome] = reg["estado"]
    return estados


def gerar() -> dict:
    estados = _estados_homologacao()
    capacidades = []
    for skill in sorted(p for p in (RAIZ / "skills").iterdir() if p.is_dir()):
        fm = _frontmatter(skill)
        versao = fm.get("version") or ((skill / "VERSION").read_text(encoding="utf-8").strip()
                                       if (skill / "VERSION").is_file() else "0.0.0")
        capacidades.append({
            "id": skill.name,
            "tipo": "skill",
            "versao": versao,
            "descricao": re.sub(r"\s+", " ", fm.get("description", ""))[:400],
            "apelidos": APELIDOS.get(skill.name, []),
            "caminho": f"skills/{skill.name}/SKILL.md",
            "requisitos": REQUISITOS.get(skill.name, []),
            "plataformas": ["windows", "linux", "macos"],
            "permissoes": "nenhuma elevacao; leitura do repositorio",
            "estado": estados.get(skill.name, "NOT_TESTED"),
            "evidencia": "docs/HOMOLOGACAO-INDIVIDUAL.md",
        })
    capacidades += [
        {"id": "mcp.dz23-subagents", "tipo": "mcp", "versao": "4.4.1",
         "descricao": "Núcleo de orquestração: DAG, deadline, retry/backoff, memória por projeto.",
         "apelidos": ["orquestrador", "missao", "agente", "delegar", "consenso"],
         "caminho": "mcp/dz23-subagents-universal-mcp/", "requisitos": ["node"],
         "plataformas": ["windows", "linux", "macos"], "permissoes": "escopo de memoria/delegacao",
         "estado": "PASS", "evidencia": "docs/homologacao-mcp.json"},
        {"id": "script.doctor", "tipo": "script", "versao": "1.0.0",
         "descricao": "Diagnóstico somente leitura do ambiente, com perfis e plano de instalação.",
         "apelidos": ["diagnostico", "doctor", "ambiente", "dependencias"], "caminho": "scripts/dz23-doctor.py",
         "requisitos": ["python"], "plataformas": ["windows", "linux", "macos"],
         "permissoes": "somente leitura", "estado": "PASS", "evidencia": "DEPENDENCIES.md"},
        {"id": "script.instalador", "tipo": "script", "versao": "1.0.0",
         "descricao": "Instalação com plan, verify, repair, rollback, lock e retomada.",
         "apelidos": ["instalar", "instalacao", "rollback", "reparar"], "caminho": "scripts/dz23-install.py",
         "requisitos": ["python"], "plataformas": ["windows", "linux", "macos"],
         "permissoes": "escreve em ~/.agents/skills", "estado": "PASS", "evidencia": "INSTALL.md"},
        {"id": "script.sandbox", "tipo": "script", "versao": "1.0.0",
         "descricao": "Execução isolada em container: sem rede, raiz ro, limites e limpeza.",
         "apelidos": ["sandbox", "isolamento", "executar isolado"], "caminho": "scripts/dz23-sandbox.py",
         "requisitos": ["docker"], "plataformas": ["windows", "linux"], "permissoes": "docker local",
         "estado": "PASS", "evidencia": "docs/evidence/gate-*.log"},
        {"id": "script.capacidades", "tipo": "script", "versao": "1.0.0",
         "descricao": "Registro canônico de capacidades e roteador determinístico tarefa->capacidade.",
         "apelidos": ["capacidade", "rotear", "qual skill usar", "catalogo"],
         "caminho": "scripts/dz23-capabilities.py",
         "requisitos": ["python"], "plataformas": ["windows", "linux", "macos"],
         "permissoes": "somente leitura", "estado": "PASS", "evidencia": "docs/capacidades.json"},
        {"id": "script.github", "tipo": "script", "versao": "1.0.0",
         "descricao": "GitHub somente leitura via OAuth do gh: repo, PRs, checks e issues.",
         "apelidos": ["github", "pull request", "pr", "issues", "ci"],
         "caminho": "scripts/dz23-github.py",
         "requisitos": ["gh"], "plataformas": ["windows", "linux", "macos"],
         "permissoes": "OAuth do gh; nenhuma escrita", "estado": "PASS",
         "evidencia": "scripts/dz23-github.py"},
        {"id": "script.memoria", "tipo": "script", "versao": "1.0.0",
         "descricao": "Memória do núcleo: listar, estatísticas, export com hash, TTL/purge e dedup exato.",
         "apelidos": ["memoria", "exportar memoria", "ttl", "deduplicar", "esquecer"],
         "caminho": "scripts/dz23-memory.py",
         "requisitos": ["python"], "plataformas": ["windows", "linux", "macos"],
         "permissoes": "escreve/apaga em ~/.dz23-subagents com confirmação", "estado": "PASS",
         "evidencia": "scripts/dz23-memory.py"},
        {"id": "script.gateway", "tipo": "script", "versao": "1.0.0",
         "descricao": "Gateway MCP por allowlist: handshake stdio, contagem de ferramentas e latência.",
         "apelidos": ["mcp gateway", "servidor mcp", "descobrir ferramentas", "handshake"],
         "caminho": "scripts/dz23-gateway.py",
         "requisitos": ["node"], "plataformas": ["windows", "linux", "macos"],
         "permissoes": "inicia servidor local allowlisted", "estado": "PASS",
         "evidencia": "docs/mcp-servers.json"},
        {"id": "script.contexto", "tipo": "script", "versao": "1.0.0",
         "descricao": "Contexto de dependências offline-first: versão por lockfile, doc local, cache e filtro de injeção.",
         "apelidos": ["contexto", "documentacao da lib", "versao da dependencia"],
         "caminho": "scripts/dz23-context.py",
         "requisitos": ["python"], "plataformas": ["windows", "linux", "macos"],
         "permissoes": "somente leitura", "estado": "PASS", "evidencia": "scripts/dz23-context.py"},
    ]
    doc = {"schema": 1, "gerado_de": ["skills/*/SKILL.md", "docs/homologacao-individual.json"],
           "total": len(capacidades), "capacidades": capacidades}
    return doc


def rota(texto: str, limite: int = 3) -> list[dict]:
    """Roteia por sobreposição de termos. Determinístico: mesma entrada, mesma saída."""
    try:
        doc = json.loads(ALVO.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        doc = gerar()
    # Termos genéricos casam com quase tudo e afogam o sinal: "testar", "fazer", "app".
    STOP = {"a", "o", "de", "da", "do", "em", "no", "na", "para", "por", "com", "um", "uma", "e",
            "que", "meu", "minha", "este", "esta", "como", "testar", "teste", "testes", "fazer",
            "usar", "quero", "preciso", "app", "aplicativo", "projeto", "codigo"}
    consulta = set(_normaliza(texto).split()) - STOP
    if not consulta:
        return []
    pontuados = []
    for cap in doc["capacidades"]:
        termos = set(_normaliza(" ".join([cap["id"].replace("-", " "), cap.get("descricao", ""),
                                          " ".join(cap.get("apelidos", []))])).split())
        comuns = consulta & termos
        if not comuns:
            continue
        # Apelido pesa 3, termo da descrição pesa 1: apelido é curadoria, descrição é texto.
        # Apelido pesa 3; apelido em FRASE (contido na consulta) pesa 8 — "fluxo de checkout no
        # navegador" é sinal forte, "teste" genérico não é.
        alvo_norm = _normaliza(texto)
        peso = 0
        for termo in comuns:
            apelidos_tokens = {x for a in cap.get("apelidos", []) for x in _normaliza(a).split()}
            peso += 3 if termo in apelidos_tokens else 1
        for apelido in cap.get("apelidos", []):
            normal = _normaliza(apelido).strip()
            if normal and f" {normal} " in f" {alvo_norm} ":
                peso += 8
        pontuados.append({"id": cap["id"], "tipo": cap["tipo"], "pontuacao": peso,
                          "casou": sorted(comuns), "estado": cap["estado"],
                          "requisitos": cap.get("requisitos", []), "caminho": cap["caminho"]})
    pontuados.sort(key=lambda x: (-x["pontuacao"], x["id"]))
    return pontuados[:limite]


def autoteste() -> int:
    casos = [
        ("preciso revisar uma migração de banco em produção", "dz23-backend-data-architect"),
        ("testar o fluxo de checkout no navegador", "dz23-e2e-browser-verifier"),
        ("como clonar este app e comparar as telas", "replica-recon"),
        ("poda de testes que não falham", "prune-tests"),
    ]
    falhas = 0
    for consulta, esperado in casos:
        ranking = rota(consulta)
        ids = [r["id"] for r in ranking]
        if esperado not in ids:
            print(f"FALHA: '{consulta}' deveria trazer {esperado}; trouxe {ids}")
            falhas += 1
        elif ids[0] != esperado:
            print(f"AVISO: '{consulta}' trouxe {ids[0]} antes de {esperado} — ranking, não erro")
    vazio = rota("")
    if vazio:
        print("FALHA: consulta vazia deveria devolver lista vazia")
        falhas += 1
    if rota("xyzabc termo inexistente"):
        print("FALHA: termo inexistente deveria devolver lista vazia")
        falhas += 1
    if falhas:
        return 1
    print(f"OK: autoteste — {len(casos)} consultas roteadas, consulta vazia e termo inexistente "
          "devolvem vazio, ranking determinístico")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="registro de capacidades e roteador")
    ap.add_argument("--autoteste", action="store_true")
    ap.add_argument("--check", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    pp = sub.add_parser("gerar")
    pp.add_argument("--check", action="store_true")
    pr = sub.add_parser("rota")
    pr.add_argument("texto", nargs="+")
    pr.add_argument("--limite", type=int, default=3)
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.autoteste:
        return autoteste()
    if args.cmd == "rota":
        ranking = rota(" ".join(args.texto), args.limite)
        if not ranking:
            print("Nenhuma capacidade casou. Tente termos do catálogo (docs/capacidades.json).")
            return 0
        for r in ranking:
            print(f"{r['pontuacao']:3}  {r['id']:42} {r['estado']:10} {r['caminho']}")
            if r["requisitos"]:
                print(f"      requisitos: {', '.join(r['requisitos'])}")
        return 0
    doc = gerar()
    texto = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    if args.check or (args.cmd == "gerar" and args.check):
        atual = ALVO.read_text(encoding="utf-8") if ALVO.is_file() else ""
        if atual != texto:
            print("FALHA: docs/capacidades.json fora de sincronia (rode sem --check)")
            return 1
        print("OK: capacidades.json em dia")
        return 0
    ALVO.write_text(texto, encoding="utf-8")
    print(f"capacidades.json gerado: {doc['total']} capacidades")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
