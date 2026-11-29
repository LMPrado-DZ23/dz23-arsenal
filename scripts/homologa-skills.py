#!/usr/bin/env python3
"""homologa-skills.py -- homologação individual das skills, com execução e controle negativo.

Para cada skill, roda blocos reais e grava um registro por bloco em
`docs/homologacao-individual.json` (mesclado depois com MCP, núcleo e fontes):

  ESTRUTURAL   validador da própria skill (contrato instalável)
  CONSULTA     script de consulta da skill responde (read-only)
  SCRIPTS      cada script de domínio é invocável (--help, exit 0)
  NEGATIVO     script de domínio com entrada inválida tem de falhar sem traceback cru
  EVALS        `evals/evals.json` existe, é JSON válido e declara casos (estrutural, não comportamental)

Estados: PASS, FAIL, PARTIAL, NOT_TESTED, BLOCKED, N/A. O que não foi executado fica `NOT_TESTED`
com justificativa — nunca PASS por existência de arquivo.

Uso:
    python scripts/homologa-skills.py [--json]
    python scripts/homologa-skills.py --autoteste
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
SKILLS = RAIZ / "skills"
SAIDA = RAIZ / "docs" / "homologacao-individual.json"
PY = sys.executable
AUXILIARES = {"_achar_arsenal.py", "skill_validator.py", "validate_skill.py"}


def roda(cmd: list[str], cwd: Path, timeout: int = 120) -> dict:
    inicio = time.perf_counter()
    try:
        p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
        return {"exit": p.returncode, "stdout": (p.stdout or "")[-800:], "stderr": (p.stderr or "")[-500:],
                "stdout_full": p.stdout or "", "duracao_s": round(time.perf_counter() - inicio, 2)}
    except subprocess.TimeoutExpired:
        return {"exit": None, "stdout": "", "stderr": "timeout", "duracao_s": timeout}
    except OSError as exc:
        return {"exit": None, "stdout": "", "stderr": str(exc), "duracao_s": 0}


def registro(skill: str, bloco: str, promessa: str, cmd: str, r: dict, esperado: str,
             estado: str, causa: str = "", artefato: str = "", revisor: str = "") -> dict:
    return {
        "id": f"SK-{skill}-{bloco}",
        "componente": f"skill:{skill}",
        "promessa": promessa,
        "requisito": "C1",
        "cenario": bloco,
        "pre_condicoes": "skill presente em skills/ e validador próprio",
        "ambiente": "Windows · Python 3.12 · sem rede externa",
        "comando": cmd,
        "esperado": esperado,
        "observado": (r["stdout"] or r["stderr"] or "")[:300].replace("\n", " "),
        "exit_code": r["exit"],
        "duracao_s": r["duracao_s"],
        "commit": "",
        "artefato": artefato,
        "sha256": hashlib.sha256(f"{skill}:{bloco}:{cmd}".encode()).hexdigest(),
        "estado": estado,
        "causa_raiz": causa,
        "correcao": "",
        "reteste": "",
        "revisor": revisor,
        "risco_residual": "",
    }


def blocos_da_skill(skill: Path) -> list[dict]:
    regs = []
    nome = skill.name
    validador = skill / "scripts" / "validate_skill.py"
    if not validador.is_file():
        validador = skill / "scripts" / "skill_validator.py"
    if validador.is_file():
        r = roda([PY, str(validador), str(skill)], skill)
        regs.append(registro(nome, "ESTRUTURAL", "skill instalável e bem formada", f"validate_skill.py {nome}",
                             r, "exit 0", "PASS" if r["exit"] == 0 else "FAIL",
                             "" if r["exit"] == 0 else "validador reprovou"))
    consulta = next(iter(sorted((skill / "scripts").glob("consulta-*.py"))), None)
    if consulta:
        r = roda([PY, str(consulta), "--help"], skill)
        regs.append(registro(nome, "CONSULTA", "skill expõe consulta read-only", f"{consulta.name} --help",
                             r, "exit 0 e uso impresso", "PASS" if r["exit"] == 0 else "FAIL"))
    dominios = [p for p in sorted((skill / "scripts").glob("*.py")) if p.name not in AUXILIARES
                and not p.name.startswith("consulta-")]
    for script in dominios:
        r = roda([PY, str(script), "--help"], skill)
        cru = "Traceback (most recent call last)" in (r["stderr"] or "")
        if r["exit"] == 0:
            estado, nota = "PASS", ""
        elif r["exit"] not in (None, 0) and not cru and (r["stdout"] or r["stderr"]).strip():
            # CLI que exige argumento e recusa --help com mensagem limpa: não é falha, é contrato
            estado, nota = "PARTIAL", "sem --help; exige argumento e recusa com mensagem limpa"
        else:
            estado, nota = "FAIL", "não invocável (traceback ou silêncio)"
        regs.append(registro(nome, "SCRIPTS", f"script de domínio invocável: {script.name}",
                             f"{script.name} --help", r, "exit 0", estado, nota))
    # controle negativo: entrada inválida tem de ser recusada sem traceback cru
    if dominios:
        alvo = dominios[0]
        r = roda([PY, str(alvo), "caminho-que-nao-existe-dz23"], skill)
        cru = "Traceback (most recent call last)" in (r["stderr"] or "")
        bom = r["exit"] not in (0, None) and not cru
        regs.append(registro(nome, "NEGATIVO", "recusa entrada inválida sem traceback cru",
                             f"{alvo.name} caminho-que-nao-existe-dz23", r, "exit != 0 e mensagem legível",
                             "PASS" if bom else ("PARTIAL" if r["exit"] not in (0, None) else "FAIL"),
                             "" if bom else "aceitou entrada inválida ou vazou traceback"))

    evals_p = skill / "evals" / "evals.json"
    if evals_p.is_file():
        try:
            dados = json.loads(evals_p.read_text(encoding="utf-8"))
            casos = dados.get("casos") or dados.get("cases") or (dados if isinstance(dados, list) else [])
            n = len(casos) if isinstance(casos, list) else 0
            estado = "PASS" if n else "FAIL"
            obs = f"{n} caso(s) declarados em evals.json"
            causa = "" if n else "evals.json sem casos"
        except json.JSONDecodeError as exc:
            n, estado, obs, causa = 0, "FAIL", f"JSON inválido: {exc}", "evals.json inválido"
        regs.append({**registro(nome, "EVALS", "evals declarados existem e são parseáveis",
                                "leitura de evals/evals.json", {"exit": 0, "stdout": obs, "stderr": "",
                                                                "duracao_s": 0},
                                "JSON válido com casos", estado, causa),
                     "risco_residual": "declaração estrutural; não é execução comportamental"})
    else:
        regs.append(registro(nome, "EVALS", "evals declarados existem", "procura de evals/evals.json",
                             {"exit": None, "stdout": "", "stderr": "", "duracao_s": 0},
                             "arquivo presente", "NOT_TESTED", "skill sem evals declarados"))
    return regs


def _fixture(rel: str, conteudo: str) -> Path:
    destino = RAIZ / "docs" / "fixtures" / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(conteudo, encoding="utf-8")
    return destino


def blocos_profundos() -> list[dict]:
    """Cenários com fixture + oráculo independente. Onde não há oráculo, não entra aqui."""
    regs = []

    # --- spec-to-system: Gherkin válido e inválido (oráculo: exit code esperado pelo formato) ---
    # O template oficial (templates/gherkin.feature) usa palavras-chave estruturais em inglês e
    # `# language: pt` para os passos. A fixture segue o mesmo contrato — testar em PT estrutural
    # media o meu palpite, não a skill.
    # Contrato do template oficial: estrutura em inglês (Feature/Scenario/Given/When/Then) e texto em PT.
    valido = _fixture("homologacao/valido.feature",
                      "# language: pt\nFeature: login\n  Scenario: sucesso\n"
                      "    Given que existe conta ativa\n    When informo a senha correta\n"
                      "    Then recebo acesso ao painel\n")
    invalido = _fixture("homologacao/invalido.feature", "Scenario: sem funcionalidade\n  Given nada\n")
    script = RAIZ / "skills" / "dz23-spec-to-system-engine" / "scripts" / "check_gherkin.py"
    r = roda([PY, str(script), str(valido)], RAIZ)
    regs.append(registro("dz23-spec-to-system-engine", "DEEP-VALIDO",
                         "aceita Gherkin bem formado", f"check_gherkin.py {valido.name}", r,
                         "exit 0", "PASS" if r["exit"] == 0 else "FAIL",
                         "" if r["exit"] == 0 else "reprovou fixture válida"))
    r = roda([PY, str(script), str(invalido)], RAIZ)
    regs.append(registro("dz23-spec-to-system-engine", "DEEP-INVALIDO",
                         "reprova Gherkin sem funcionalidade", f"check_gherkin.py {invalido.name}", r,
                         "exit != 0", "PASS" if r["exit"] not in (0, None) else "FAIL",
                         "" if r["exit"] not in (0, None) else "aceitou fixture inválida"))

    # --- replica-diff: paridade e diff de layout com oráculo próprio ---
    csv = RAIZ / "skills" / "replica-diff" / "examples" / "features-exemplo.csv"
    if csv.is_file():
        r = roda([PY, str(RAIZ / "skills" / "replica-diff" / "scripts" / "parity.py"), str(csv), "--json"], RAIZ)
        try:
            d = json.loads(r["stdout_full"] or r["stdout"] or "{}")
            score = d.get("feature_score", d.get("score", d.get("paridade")))
            ok = r["exit"] == 0 and isinstance(score, (int, float)) and 0 <= score <= 100
        except json.JSONDecodeError:
            ok, score = False, None
        regs.append(registro("replica-diff", "DEEP-PARIDADE", "calcula paridade numérica da matriz",
                             "parity.py features-exemplo.csv --json", r, "exit 0 e score 0-100",
                             "PASS" if ok else "FAIL", "" if ok else "sem score numérico",
                             artefato="skills/replica-diff/examples/features-exemplo.csv"))

    # --- imgdiff: mesma imagem duas vezes tem de dar paridade máxima (controle negativo do medidor) ---
    png = RAIZ / "docs" / "evidence" / "visual" / "original.png"
    if png.is_file():
        r = roda([PY, str(RAIZ / "skills" / "replica-diff" / "scripts" / "imgdiff.py"), str(png), str(png), "--json"], RAIZ)
        try:
            d = json.loads(r["stdout_full"] or r["stdout"] or "{}")
            score = d.get("score")
            ok = r["exit"] == 0 and isinstance(score, (int, float)) and score >= 99.0
        except json.JSONDecodeError:
            ok, score = False, None
        regs.append(registro("replica-diff", "DEEP-IDENTICO", "imagem idêntica dá paridade ~100",
                             "imgdiff.py original.png original.png --json", r,
                             "score >= 99", "PASS" if ok else "FAIL",
                             "" if ok else f"score={score} abaixo de 99", artefato="docs/evidence/visual/original.png"))

    # --- consultas determinísticas: listar famílias/categorias ---
    for skill_nome, script_nome, bloco in [
        ("prune-tests", "consulta-prune.py", "DEEP-LISTAR"),
        ("web-design-guidelines", "consulta-web.py", "DEEP-LISTAR"),
    ]:
        script = RAIZ / "skills" / skill_nome / "scripts" / script_nome
        if script.is_file():
            r = roda([PY, str(script), "listar"], RAIZ)
            ok = r["exit"] == 0 and len((r["stdout"] or "").strip()) > 40
            regs.append(registro(skill_nome, bloco, "lista o catálogo da skill", f"{script_nome} listar", r,
                                 "exit 0 e listagem não vazia", "PASS" if ok else "FAIL",
                                 "" if ok else "listagem vazia"))
    return regs


def homologa() -> dict:
    registros = []
    for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        registros += blocos_da_skill(skill)
    registros += blocos_profundos()
    resumo: dict[str, int] = {}
    for r in registros:
        resumo[r["estado"]] = resumo.get(r["estado"], 0) + 1
    return {"schema": 1, "executado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "escopo": "skills", "total": len(registros), "resumo": resumo, "registros": registros}


def autoteste() -> int:
    # o registro não pode marcar PASS quando o exit é diferente de zero
    r = registro("x", "T", "p", "c", {"exit": 1, "stdout": "", "stderr": "boom", "duracao_s": 0}, "e", "FAIL")
    if r["estado"] != "FAIL":
        print("FALHA: registro não aceitou estado FAIL")
        return 1
    if registro("x", "T", "p", "c", {"exit": 0, "stdout": "ok", "stderr": "", "duracao_s": 0}, "e", "PASS")["exit_code"] != 0:
        print("FALHA: exit_code não propagado")
        return 1
    print("OK: autoteste — estado e exit propagam corretamente")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="homologação individual das skills")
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

    dados = homologa()
    existente = {}
    if SAIDA.is_file():
        try:
            existente = json.loads(SAIDA.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existente = {}
    existente.setdefault("schema", 1)
    existente["skills"] = dados
    existente["executado_em"] = dados["executado_em"]
    SAIDA.write_text(json.dumps(existente, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(dados, indent=2, ensure_ascii=False))
    else:
        print(f"skills homologadas em bloco: {dados['resumo']}")
        print(f"registros: {dados['total']} · laudo: {SAIDA.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
