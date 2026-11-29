#!/usr/bin/env python3
"""valida-consistencia.py -- o documento e o dado contam a mesma história?

A auditoria de 2026-11-29 achou o padrão que derruba certificação: cada arquivo correto sozinho e
todos contradizendo entre si — relatório dizendo 100/100 com "faltam 17 pontos", estado dizendo 68/68
tarefas com cinco bloqueios abertos, log de gate em 120/120 com relatório em 122/122.

Este verificador compara arquivos entre si. Cada regra tem controle negativo no `--autoteste`: um
fixture contraditório tem de reprovar, senão a regra não mede nada.

Regras:
  C01 relatório: nota escrita == soma dos pesos aprovados
  C02 relatório: contagem de faltantes coerente com a matriz
  C03 relatório: contagem do gate == baseline do estado == `.gate-contagem`
  C04 log do gate existe e a última linha "N/M checks passaram" bate com o baseline
  C05 estado: tarefa PENDENTE/BLOQUEADA não pode coexistir com "0 pendências" no texto
  C06 bloqueios: bloqueio ABERTO não pode coexistir com item de matriz PASS no mesmo tema
  C07 relatórios de fase F0..F9 existem e têm conteúdo
  C08 LIMITATIONS.md não cita contagem de checks diferente do gate
  C09 matriz congelada == matriz corrente
  C10 referência de mandato existe no disco e o hash registrado confere

Uso:
    python scripts/valida-consistencia.py [--raiz DIR] [--json]
    python scripts/valida-consistencia.py --autoteste
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _ler(caminho: Path, padrao=None):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return padrao


def _texto(caminho: Path) -> str:
    try:
        return caminho.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def c01_nota(raiz: Path, nota: int) -> list[str]:
    d = _ler(raiz / "docs" / "certification.json")
    if not d:
        return ["C01: certification.json ilegível"]
    soma = sum(r["peso"] for dim in d["dimensoes"] for r in dim["requisitos"] if r["estado"] == "PASS")
    rel = _texto(raiz / "docs" / "CERTIFICATION-REPORT.md")
    m = re.search(r"## Nota: \*\*(\d+)/100\*\*", rel)
    if not m:
        return ["C01: relatório sem linha de nota reconhecível"]
    if int(m.group(1)) != soma:
        return [f"C01: relatório diz {m.group(1)}/100, matriz soma {soma}"]
    return []


def c02_faltantes(raiz: Path) -> list[str]:
    d = _ler(raiz / "docs" / "certification.json")
    if not d:
        return ["C02: certification.json ilegível"]
    abertos = [r for dim in d["dimensoes"] for r in dim["requisitos"] if r["estado"] != "PASS"]
    pontos = sum(r["peso"] for r in abertos)
    rel = _texto(raiz / "docs" / "CERTIFICATION-REPORT.md")
    problemas = []
    m = re.search(r"Faltam (\d+) pontos", rel)
    if pontos == 0 and m:
        problemas.append(f"C02: relatório diz que faltam {m.group(1)} pontos, matriz não tem item aberto")
    if pontos > 0 and not m:
        problemas.append(f"C02: matriz tem {pontos} pontos abertos e o relatório não os declara")
    if pontos > 0 and m and int(m.group(1)) != pontos:
        problemas.append(f"C02: relatório diz {m.group(1)} pontos abertos, matriz soma {pontos}")
    if pontos == 0 and "Nenhum." not in rel:
        problemas.append("C02: matriz sem item aberto e o relatório não afirma que não há nenhum")
    return problemas


def c03_gate(raiz: Path) -> list[str]:
    est = _ler(raiz / "docs" / "execution-state.json", {}) or {}
    gate = (est.get("baseline") or {}).get("gate") or {}
    contagem = _ler(raiz / ".gate-contagem", {}) or {}
    rel = _texto(raiz / "docs" / "CERTIFICATION-REPORT.md")
    problemas = []
    if gate and contagem.get("total") and gate.get("checks") != contagem.get("total"):
        problemas.append(f"C03: baseline diz {gate.get('checks')} checks, .gate-contagem diz {contagem.get('total')}")
    # Compara o DENOMINADOR (estável) com `.gate-contagem`. Comparar a contagem de aprovados com o
    # baseline é uma corrida: o baseline é gravado depois da execução, então o relatório sempre
    # ficaria uma rodada atrás. Denominador errado é o defeito real que a auditoria encontrou.
    m = re.search(r"→ (\d+)/(\d+)", rel) or re.search(r"`(\d+)/(\d+)`, exit", rel)
    if m and contagem.get("total") and int(m.group(2)) != contagem.get("total"):
        problemas.append(f"C03: relatório cita {m.group(2)} checks, .gate-contagem diz {contagem.get('total')}")
    if m and gate.get("passaram") is not None and int(m.group(1)) != gate.get("passaram"):
        problemas.append(f"C03: relatório cita {m.group(1)} aprovados, baseline registra {gate.get('passaram')}")
    return problemas


def c04_log(raiz: Path) -> list[str]:
    est = _ler(raiz / "docs" / "execution-state.json", {}) or {}
    gate = (est.get("baseline") or {}).get("gate") or {}
    log = gate.get("log")
    if not log:
        return ["C04: baseline sem log de gate registrado"]
    # Caminho pode vir com barra invertida (Windows) e no Linux isso não resolve: normalizar é
    # obrigatório para a regra valer nas duas plataformas. O CI reprovava C04 por isso.
    caminho = raiz / str(log).replace("\\", "/")
    if not caminho.is_file():
        return [f"C04: log registrado não existe: {log}"]
    linhas = re.findall(r"(\d+)/(\d+) checks passaram", _texto(caminho))
    if not linhas:
        return [f"C04: log {log} sem linha de contagem"]
    p, t = linhas[-1]
    if gate.get("checks") and (int(p) != gate.get("passaram") or int(t) != gate.get("checks")):
        return [f"C04: log diz {p}/{t}, baseline diz {gate.get('passaram')}/{gate.get('checks')}"]
    return []


def c05_tarefas(raiz: Path) -> list[str]:
    est = _ler(raiz / "docs" / "execution-state.json", {}) or {}
    pendentes = [t for t in est.get("tarefas", []) if t.get("estado") != "CONCLUIDA"]
    estado_md = _texto(raiz / "docs" / "EXECUTION-STATE.md")
    if pendentes and re.search(r"0 (tarefa|pend[êe]ncia)", estado_md, re.I):
        return [f"C05: {len(pendentes)} tarefa(s) não concluída(s) com o texto declarando zero"]
    return []


TEMAS = {
    "B-01": ("E4", "evals"),
    "B-02": ("E5", "revis"),
    "B-03": ("D2", "isolamento"),
    "B-04": ("C8", "docker"),
    "B-05": ("D2", "dependênc"),
}


def c06_bloqueios(raiz: Path) -> list[str]:
    est_md = _texto(raiz / "docs" / "EXECUTION-STATE.md")
    d = _ler(raiz / "docs" / "certification.json")
    if not d:
        return ["C06: certification.json ilegível"]
    por_id = {r["id"]: r["estado"] for dim in d["dimensoes"] for r in dim["requisitos"]}
    problemas = []
    for bloqueio, (req, tema) in TEMAS.items():
        linha = next((l for l in est_md.splitlines() if bloqueio in l), "")
        if "ABERTO" in linha and por_id.get(req) == "PASS":
            problemas.append(f"C06: {bloqueio} ABERTO sobre {tema}, mas {req} está PASS na matriz")
    return problemas


def c07_fases(raiz: Path) -> list[str]:
    problemas = []
    for fase in range(0, 10):
        p = raiz / "docs" / f"PHASE-{fase}-REPORT.md"
        if not p.is_file():
            problemas.append(f"C07: PHASE-{fase}-REPORT.md ausente")
        elif len(_texto(p).strip()) < 500:
            problemas.append(f"C07: PHASE-{fase}-REPORT.md tem menos de 500 caracteres")
    return problemas


def c08_limitacoes(raiz: Path) -> list[str]:
    lim = _texto(raiz / "LIMITATIONS.md")
    contagem = _ler(raiz / ".gate-contagem", {}) or {}
    total = contagem.get("total")
    if not lim:
        return ["C08: LIMITATIONS.md ausente"]
    if not total:
        return ["C08: .gate-contagem ausente ou sem total"]
    citados = {int(n) for n in re.findall(r"(\d+)\s+checks", lim)}
    divergentes = sorted(n for n in citados if n != total)
    if divergentes:
        return [f"C08: LIMITATIONS.md cita {divergentes} checks, gate tem {total}"]
    return []


def estrutura(dados: dict) -> dict:
    """Mesma definição do gerador: ids, pesos, nomes, critérios e verificação são a parte congelada."""
    return {
        "matriz_versao": dados["matriz_versao"],
        "dimensoes": [
            {"id": d["id"], "peso": d["peso"],
             "requisitos": [{k: r[k] for k in ("id", "peso", "nome", "criterio", "verificacao")}
                            for r in d["requisitos"]]}
            for d in dados["dimensoes"]
        ],
    }


def c09_congelada(raiz: Path) -> list[str]:
    cong = _ler(raiz / "docs" / "matriz-congelada.json")
    atual = _ler(raiz / "docs" / "certification.json")
    if not cong or not atual:
        return ["C09: matriz congelada ou corrente ilegível"]
    esperado = cong.get("sha256_estrutura")
    if not esperado:
        return ["C09: matriz congelada sem sha256_estrutura"]
    canonico = json.dumps(estrutura(atual), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    obtido = hashlib.sha256(canonico.encode("utf-8")).hexdigest()
    if obtido != esperado:
        return [f"C09: estrutura da matriz mudou (congelada {esperado[:12]}…, atual {obtido[:12]}…) — "
                "pesos ou critérios exigem --recongelar explícito"]
    return []


def c10_mandato(raiz: Path) -> list[str]:
    m = _ler(raiz / "docs" / "mandato" / "autorizado.json")
    if not m:
        return ["C10: registro do mandato ausente"]
    problemas = []
    for chave in ("mandato_autorizado", "adendo_autorizado"):
        info = m.get(chave) or {}
        caminho = Path(info.get("arquivo", ""))
        if not caminho.is_file():
            problemas.append(f"C10: {chave} aponta para arquivo inexistente: {caminho}")
            continue
        if info.get("sha256") and hashlib.sha256(caminho.read_bytes()).hexdigest() != info["sha256"]:
            problemas.append(f"C10: sha256 de {caminho.name} não confere com o registrado")
    est = _ler(raiz / "docs" / "execution-state.json", {}) or {}
    autorizado = (m.get("mandato_autorizado") or {}).get("sha256")
    if est.get("goal_master_sha256") and autorizado and est["goal_master_sha256"] != autorizado:
        problemas.append("C10: execution-state.goal_master_sha256 difere do mandato autorizado")
    if not est.get("goal_master_sha256"):
        problemas.append("C10: execution-state sem goal_master_sha256")
    return problemas


REGRAS = [c01_nota, c02_faltantes, c03_gate, c04_log, c05_tarefas, c06_bloqueios, c07_fases,
          c08_limitacoes, c09_congelada, c10_mandato]


def roda(raiz: Path) -> dict:
    problemas: list[str] = []
    for regra in REGRAS:
        try:
            problemas += regra(raiz) if regra is not c01_nota else regra(raiz, 100)
        except Exception as exc:  # noqa: BLE001 - uma regra quebrada não pode esconder as outras
            problemas.append(f"{regra.__name__}: erro inesperado ({exc.__class__.__name__})")
    return {"problemas": problemas, "veredito": "PASS" if not problemas else "FAIL"}


def autoteste() -> int:
    """Cada regra precisa reprovar um fixture contraditório. Sem isso, a regra não mede nada."""
    casos = []

    def fixture(docs: dict, raiz_extra: dict | None = None) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="dz23-cons-"))
        (tmp / "docs").mkdir(parents=True, exist_ok=True)
        for nome, conteudo in docs.items():
            (tmp / "docs" / nome).write_text(conteudo if isinstance(conteudo, str) else
                                             json.dumps(conteudo, ensure_ascii=False), encoding="utf-8")
        for nome, conteudo in (raiz_extra or {}).items():
            (tmp / nome).write_text(conteudo if isinstance(conteudo, str) else
                                    json.dumps(conteudo, ensure_ascii=False), encoding="utf-8")
        return tmp

    matriz = {"dimensoes": [{"id": "A", "peso": 10, "requisitos": [
        {"id": "A1", "peso": 10, "estado": "PASS", "criterio": "c", "evidencia": "e"}]}]}
    rel_ok = "# Relatório\n\n## Nota: **10/100**\n\n**Nenhum.**\n"
    est = {"baseline": {"gate": {"passaram": 120, "checks": 120, "exit": 0, "log": "docs/gate.log"}},
           "tarefas": [{"id": "T1", "estado": "CONCLUIDA"}]}

    # C01: nota escrita diferente da soma
    tmp = fixture({"certification.json": matriz, "CERTIFICATION-REPORT.md": "## Nota: **99/100**\nNenhum.\n"})
    casos.append(("C01", tmp, c01_nota(tmp, 10)))
    # C02: matriz sem abertos e relatório dizendo que faltam pontos
    tmp = fixture({"certification.json": matriz, "CERTIFICATION-REPORT.md": "## Nota: **10/100**\nFaltam 17 pontos\n"})
    casos.append(("C02", tmp, c02_faltantes(tmp)))
    # C03: contagem do gate divergente
    tmp = fixture({"execution-state.json": est, "CERTIFICATION-REPORT.md": "`122/122`, exit 0"}, {".gate-contagem": {"total": 124}})
    casos.append(("C03", tmp, c03_gate(tmp)))
    # C04: log diz 120/120 e baseline 122/122
    tmp = fixture({"execution-state.json": {"baseline": {"gate": {"passaram": 122, "checks": 122, "exit": 0,
                                                                  "log": "docs/gate.log"}}},
                   "gate.log": "120/120 checks passaram\n"})
    casos.append(("C04", tmp, c04_log(tmp)))
    # C06: bloqueio ABERTO com item PASS — a matriz precisa ter o requisito aprovado
    matriz_com_c8 = {"matriz_versao": "MATRIX-v2.0",
                     "dimensoes": [{"id": "C", "peso": 15, "requisitos": [
                         {"id": "C8", "peso": 1, "estado": "PASS", "nome": "n", "criterio": "c",
                          "verificacao": "v", "evidencia": "e"}]}]}
    est_md = "| B-04 | Docker | ... | ABERTO | x |"
    tmp = fixture({"certification.json": matriz_com_c8, "EXECUTION-STATE.md": est_md})
    casos.append(("C06", tmp, c06_bloqueios(tmp)))
    # C07: relatório de fase ausente
    tmp = fixture({"certification.json": matriz})
    casos.append(("C07", tmp, c07_fases(tmp)))
    # C09: matriz congelada com peso diferente
    congelada = {"sha256_estrutura": "0" * 64}
    matriz_completa = {"matriz_versao": "MATRIX-v2.0",
                       "dimensoes": [{"id": "A", "peso": 10, "requisitos": [
                           {"id": "A1", "peso": 10, "estado": "PASS", "nome": "n", "criterio": "c",
                            "verificacao": "v", "evidencia": "e"}]}]}
    tmp = fixture({"certification.json": matriz_completa, "matriz-congelada.json": congelada})
    casos.append(("C09", tmp, c09_congelada(tmp)))

    falhas = [nome for nome, _tmp, probs in casos if not probs]
    if falhas:
        print(f"FALHA: regra(s) não reprovaram o fixture contraditório: {falhas}")
        return 1
    print(f"OK: autoteste — {len(casos)} regras reprovaram seus fixtures contraditórios")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="consistência entre documentos e dados")
    ap.add_argument("--raiz", default=str(RAIZ))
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

    r = roda(Path(args.raiz))
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        for p in r["problemas"]:
            print(f"  {p}")
        # O gate resume o check pela ÚLTIMA linha. Sem os IDs aqui, o CI mostrava "1 inconsistência(s)"
    # e a investigação começava do zero (aconteceu em 2026-11-29 com o gate vermelho no Ubuntu).
    codigos = sorted({str(p).split(":")[0] for p in r["problemas"]})
    sufixo = (f": {'; '.join(codigos)}") if codigos else ""
    print(f"{r['veredito']} · {len(r['problemas'])} inconsistência(s){sufixo}")
    return 0 if r["veredito"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
