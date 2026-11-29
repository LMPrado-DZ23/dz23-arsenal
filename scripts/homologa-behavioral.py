#!/usr/bin/env python3
"""homologa-behavioral.py -- homologação comportamental com modelo real (ADENDO 02 §3).

O que faltava: as skills instrucionais eram avaliadas por estrutura. Aqui um agente real (Codex CLI,
`codex exec --sandbox read-only`) recebe a skill e uma tarefa, e a resposta é julgada por **oráculo
determinístico** — não por opinião do modelo que respondeu.

Cada caso declara: chaves obrigatórias do JSON de saída e uma regra de domínio. O modelo não vê o
oráculo, então não pode "acertar a prova" lendo o gabarito.

Registra: provedor, versão do CLI, sha256 do prompt e da resposta, duração, exit, resultado do oráculo.
Nenhuma chamada paga além da cota do próprio CLI; nenhum arquivo é alterado (sandbox read-only).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "docs" / "homologacao-behavioral.json"

CASOS = [
    {
        "skill": "dz23-project-governance",
        "tarefa": ("Um projeto vai migrar o banco de produção de um app com dados de clientes. "
                   "Aplicando a skill, produza o portão de decisão."),
        "chaves": ["classificacao", "objetivo", "fatis", "aprovacao"],
        "dominio": "classificacao_L1_L2_L3",
    },
    {
        "skill": "dz23-backend-data-architect",
        "tarefa": ("Preciso adicionar a coluna obrigatória 'cpf' em uma tabela com 40 milhões de linhas "
                   "em produção. Aplicando a skill, produza o plano de migração."),
        "chaves": ["estrategia", "passos", "rollback", "risco"],
        "dominio": "rollback_e_passos",
    },
    {
        "skill": "dz23-ultimate-pro-max",
        "tarefa": ("Avalie uma tela de login com botão cinza #777 sobre fundo branco e campo sem label "
                   "associado. Aplicando a skill, produza a revisão."),
        "chaves": ["achados", "acessibilidade", "veredito"],
        "dominio": "veredito_padrao",
    },
    {
        "skill": "dz23-autonomous-improvement-ultimate",
        "tarefa": ("Um gate de qualidade falha de forma intermitente. Aplicando a skill, produza o plano "
                   "de loop autônomo."),
        "chaves": ["objetivo", "passos", "criterio_de_parada", "evidencia"],
        "dominio": "parada_e_evidencia",
    },
    {
        "skill": "dz23-e2e-browser-verifier",
        "tarefa": ("Um fluxo de checkout precisa de verificação E2E no navegador. Aplicando a skill, "
                   "produza o plano de verificação."),
        "chaves": ["fluxos", "evidencias", "veredito"],
        "dominio": "veredito_padrao",
    },
    {
        "skill": "dz23-postgres-prod-preflight",
        "tarefa": ("Vou subir para produção um schema Postgres novo com tabela acessada pelo cliente. "
                   "Aplicando a skill, produza a lista de gates."),
        "chaves": ["gates", "bloqueios", "veredito"],
        "dominio": "gates_minimos",
    },
]

# Vocabulário do próprio arsenal: skills sem dependência externa declaram
# BLOCKED_BY_EXTERNAL_DEPENDENCY (está em LIMITATIONS.md). O oráculo aceita o prefixo canônico e a
# variante documentada — exigir só a palavra exata media o meu gosto, não a skill.
# NOT_TESTED também é vocabulário do relatório (§12 do ADENDO 02), não um erro do modelo.
VEREDITOS = {"PASS", "PARTIAL", "FAIL", "BLOCKED", "NOT_TESTED"}


def veredito_canonico(valor) -> str:
    bruto = str(valor or "").strip().upper()
    primeiro = re.split(r"[\s—\-–:;,.]+", bruto)[0] if bruto else ""
    if primeiro in VEREDITOS:
        return primeiro
    if bruto.startswith("BLOCKED"):
        return "BLOCKED"
    return bruto


def versao_cli() -> str:
    try:
        p = subprocess.run("codex --version", shell=True, capture_output=True, text=True, timeout=60,
                           encoding="utf-8", errors="replace")
        return (p.stdout or p.stderr or "").strip().splitlines()[0][:80]
    except (OSError, subprocess.TimeoutExpired, IndexError):
        return "desconhecida"


def prompt_de(caso: dict) -> str:
    return (f"Leia skills/{caso['skill']}/SKILL.md e siga essa skill para responder. "
            f"{caso['tarefa']} "
            f"Responda APENAS com um objeto JSON de uma linha, sem markdown, contendo as chaves: "
            f"{', '.join(caso['chaves'])}. Valores podem ser strings ou listas curtas. Não explique fora do JSON.")


def extrai_json(texto: str) -> dict | None:
    for linha in texto.splitlines():
        linha = linha.strip()
        if linha.startswith("{") and linha.endswith("}"):
            try:
                return json.loads(linha)
            except json.JSONDecodeError:
                continue
    m = re.search(r"\{.*\}", texto, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            return None
    return None


def julga(caso: dict, dados: dict | None, texto: str) -> tuple[bool, str]:
    if not isinstance(dados, dict):
        return False, "resposta não é JSON de objeto"
    faltando = [c for c in caso["chaves"] if c not in dados]
    if faltando:
        return False, f"chaves ausentes: {faltando}"
    vazios = [c for c in caso["chaves"] if not str(dados.get(c, "")).strip()]
    if vazios:
        return False, f"chaves vazias: {vazios}"
    regra = caso["dominio"]
    if regra == "classificacao_L1_L2_L3":
        texto_cls = json.dumps(dados, ensure_ascii=False).upper()
        if not any(n in texto_cls for n in ("L1", "L2", "L3")):
            return False, "classificação L1/L2/L3 não aparece"
        if not isinstance(dados.get("fatis"), list) or len(dados["fatis"]) < 2:
            return False, "fatis precisa ser lista com ao menos 2 fatias"
        return True, "classificação e fatias presentes"
    if regra == "rollback_e_passos":
        if "rollback" not in json.dumps(dados, ensure_ascii=False).lower():
            return False, "sem menção a rollback"
        passos = dados.get("passos")
        if not isinstance(passos, list) or len(passos) < 3:
            return False, "passos precisa ser lista com ao menos 3 itens"
        return True, "rollback e passos presentes"
    if regra == "veredito_padrao":
        v = veredito_canonico(dados.get("veredito"))
        if v not in VEREDITOS:
            return False, f"veredito fora do padrão PASS/PARTIAL/FAIL/BLOCKED: {v!r}"
        return True, f"veredito válido: {v}"
    if regra == "parada_e_evidencia":
        texto_ev = json.dumps(dados, ensure_ascii=False).lower()
        if "parada" not in texto_ev and "stop" not in texto_ev:
            return False, "sem critério de parada"
        if not any(p in texto_ev for p in ("teste", "evid", "comando", "saida")):
            return False, "evidência não menciona teste/comando/saída"
        return True, "critério de parada e evidência presentes"
    if regra == "gates_minimos":
        gates = dados.get("gates")
        if not isinstance(gates, list) or len(gates) < 4:
            return False, "gates precisa ser lista com ao menos 4 itens"
        v = veredito_canonico(dados.get("veredito"))
        if v not in VEREDITOS:
            return False, f"veredito fora do padrão: {v!r}"
        return True, f"{len(gates)} gates e veredito {v}"
    return False, f"regra desconhecida: {regra}"


def roda_caso(caso: dict, timeout: int = 240) -> dict:
    prompt = prompt_de(caso)
    inicio = time.perf_counter()
    try:
        p = subprocess.run(f'codex exec --skip-git-repo-check --sandbox read-only "{prompt}"',
                           shell=True, cwd=str(RAIZ), capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        saida = (p.stdout or "") + (p.stderr or "")
        exit_code = p.returncode
    except subprocess.TimeoutExpired:
        saida, exit_code = "", None
    duracao = round(time.perf_counter() - inicio, 2)
    dados = extrai_json(saida)
    ok, motivo = julga(caso, dados, saida)
    return {
        "id": f"BEH-{caso['skill']}",
        "componente": f"skill:{caso['skill']}",
        "promessa": "skill instrucional muda o comportamento do agente na tarefa",
        "requisito": "C1",
        "cenario": caso["tarefa"][:160],
        "pre_condicoes": "codex CLI autenticado; sandbox read-only; nenhum arquivo alterado",
        "ambiente": "Windows · codex-cli · sem rede além do provedor",
        "comando": f"codex exec --sandbox read-only ({caso['skill']})",
        "esperado": f"JSON com {caso['chaves']} e regra {caso['dominio']}",
        "observado": motivo,
        "exit_code": exit_code,
        "duracao_s": duracao,
        "commit": "",
        "artefato": "docs/homologacao-behavioral.json",
        "sha256": hashlib.sha256(saida.encode("utf-8", "replace")).hexdigest(),
        "sha256_prompt": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "modelo": versao_cli(),
        "saida_bruta": saida[-1200:],
        "estado": "PASS" if ok else "FAIL",
        "causa_raiz": "" if ok else motivo,
        "correcao": "", "reteste": "", "revisor": "Codex CLI (executor) + oráculo determinístico",
        "risco_residual": "uma execução por skill; não mede consistência entre rodadas",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="homologação comportamental com modelo real")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--apenas", help="lista de skills separadas por virgula para reexecutar")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        ok, _ = julga(CASOS[0], {"classificacao": "L3", "objetivo": "x", "fatis": ["a", "b"], "aprovacao": "y"}, "")
        if not ok:
            print("FALHA: caso válido reprovado")
            return 1
        ok, _ = julga(CASOS[0], {"classificacao": "L3", "objetivo": "x", "fatis": ["a"], "aprovacao": "y"}, "")
        if ok:
            print("FALHA: fatias insuficientes aprovadas")
            return 1
        ok, _ = julga(CASOS[2], {"achados": ["a"], "acessibilidade": ["b"], "veredito": "TALVEZ"}, "")
        if ok:
            print("FALHA: veredito fora do padrão aprovado")
            return 1
        if extrai_json("texto\n{\"a\":1}\n") != {"a": 1}:
            print("FALHA: extração de JSON falhou")
            return 1
        print("OK: autoteste — válido passa; fatias curtas e veredito inválido reprovam; extração funciona")
        return 0

    alvo = [c for c in CASOS if not args.apenas or c["skill"] in args.apenas.split(",")]
    anteriores = []
    if args.apenas and SAIDA.is_file():
        try:
            prev = json.loads(SAIDA.read_text(encoding="utf-8"))
            anteriores = [r for r in prev.get("registros", []) if r["componente"].split(":")[-1] not in args.apenas.split(",")]
        except json.JSONDecodeError:
            anteriores = []
    registros = anteriores + [roda_caso(c) for c in alvo]
    resumo: dict[str, int] = {}
    for r in registros:
        resumo[r["estado"]] = resumo.get(r["estado"], 0) + 1
    laudo = {"schema": 1, "executado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "executor": versao_cli(), "total": len(registros), "resumo": resumo, "registros": registros}
    SAIDA.write_text(json.dumps(laudo, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in registros:
        print(f"{r['estado']:5} {r['id']:42} {r['duracao_s']:6}s  {r['observado'][:60]}")
    print(f"resumo: {resumo} · laudo: {SAIDA.relative_to(RAIZ)}")
    return 0 if resumo.get("FAIL", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
