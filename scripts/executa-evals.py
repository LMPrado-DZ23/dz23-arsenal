#!/usr/bin/env python3
"""executa-evals.py — roda evals **mecânicos** de skill e registra o veredito.

Por que existe: `run-evals.py` mede "declarado × registrado", mas os 210 casos do repositório são
cenários de julgamento — não executam nada. Este runner cobre a fatia que **pode** ser executada:
casos que apontam para um script da própria skill, com fixture, sinal de saída e trechos esperados.

Regra de honestidade: um caso só entra aqui se a decisão for **determinística** (exit code e texto na
saída). Julgamento de qualidade continua sendo eval de harness real, e não é fabricado por este script.
O veredito é gravado pelo `record-eval.py` com método declarado, para o número publicado crescer só
com execução de verdade.

Formato de `eval-harness/execucoes/casos.json`:
    {
      "casos": [
        {"id": "...", "skill": "...", "titulo": "...",
         "script": "skills/<skill>/scripts/x.py",
         "argumentos": ["a", "b"],
         "fixtures": {"nome.txt": "conteúdo"},          # opcional
         "espera_exit": 1,
         "espera_texto": ["trecho"],                     # todos precisam aparecer
         "proibe_texto": ["trecho"],                     # nenhum pode aparecer
         "eval_id": "id-do-caso-em-evals/evals.json"}
      ]
    }

Uso:
    python scripts/executa-evals.py [--casos ARQ] [--json] [--nao-registrar] [--autoteste]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CASOS = RAIZ / "eval-harness" / "execucoes" / "casos.json"


def _rodar_caso(caso: dict) -> dict:
    script = RAIZ / caso["script"]
    if not script.is_file():
        return {"id": caso["id"], "veredito": "INVALIDO", "motivo": f"script ausente: {caso['script']}"}
    with tempfile.TemporaryDirectory(prefix="dz23-eval-") as tmp:
        base = Path(tmp)
        for nome, conteudo in (caso.get("fixtures") or {}).items():
            destino = base / nome
            destino.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(conteudo, dict) and "base64" in conteudo:
                import base64

                destino.write_bytes(base64.b64decode(conteudo["base64"]))
            else:
                destino.write_text(conteudo, encoding="utf-8")
        argv = [sys.executable, str(script), *[str(a) for a in caso.get("argumentos", [])]]
        env = {"PYTHONIOENCODING": "utf-8", "PATH": ""}
        import os

        env["PATH"] = os.environ.get("PATH", "")
        env["SystemRoot"] = os.environ.get("SystemRoot", "")
        processo = subprocess.run(argv, cwd=base, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=120, env=env)
        saida = (processo.stdout or "") + (processo.stderr or "")
        falhas = []
        if processo.returncode != int(caso.get("espera_exit", 0)):
            falhas.append(f"exit {processo.returncode}, esperado {caso.get('espera_exit', 0)}")
        for trecho in caso.get("espera_texto", []):
            if trecho not in saida:
                falhas.append(f"saída sem {trecho!r}")
        for trecho in caso.get("proibe_texto", []):
            if trecho in saida:
                falhas.append(f"saída contém {trecho!r} (proibido)")
        return {
            "id": caso["id"], "skill": caso["skill"], "eval_id": caso.get("eval_id"),
            "veredito": "PASS" if not falhas else "FAIL",
            "motivo": "; ".join(falhas)[:400],
            "saida": saida[-1500:],
            "exit": processo.returncode,
        }


def _registrar(resultado: dict, caso: dict) -> str:
    if not resultado.get("eval_id"):
        return "sem eval_id: não registrado"
    evidencia = (resultado["saida"].strip().splitlines() or ["(sem saída)"])[-1][:300]
    argv = [sys.executable, str(RAIZ / "scripts" / "record-eval.py"),
            "--skill", str(caso["skill"]), "--eval-id", str(resultado["eval_id"]),
            "--verdict", resultado["veredito"],
            "--method", "execucao mecanica (scripts/executa-evals.py)",
            "--response", f"execução do script {caso['script']} com as fixtures do caso",
            "--evidence", evidencia,
            "--notes", f"exit={resultado['exit']} · caso {caso['id']}"]
    if resultado["veredito"] == "FAIL":
        argv += ["--defects", resultado.get("motivo", "falha na execução")[:300], "--force"]
    processo = subprocess.run(argv, cwd=RAIZ, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    return (processo.stdout or processo.stderr or "").strip()[-200:]


def executar(caminho: Path = CASOS, registrar: bool = True, verbose: bool = True) -> dict:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    casos = dados.get("casos", [])
    resultados = []
    for caso in casos:
        r = _rodar_caso(caso)
        if registrar and r["veredito"] in {"PASS", "FAIL"}:
            r["registro"] = _registrar(r, caso)
        resultados.append(r)
        if verbose:
            print(f"{r['veredito']:5} {r['id']:34} {r.get('motivo', '')[:90]}")
    passaram = sum(1 for r in resultados if r["veredito"] == "PASS")
    return {"casos": len(resultados), "passaram": passaram,
            "falharam": sum(1 for r in resultados if r["veredito"] == "FAIL"),
            "invalidos": sum(1 for r in resultados if r["veredito"] == "INVALIDO"),
            "resultados": resultados}


def autoteste() -> int:
    """Prova que o runner julga certo: um caso válido passa, um adulterado reprova."""
    falhas = []
    with tempfile.TemporaryDirectory(prefix="dz23-evals-") as tmp:
        caminho = Path(tmp) / "casos.json"
        alvo = RAIZ / "skills" / "replica-diff" / "scripts" / "parity.py"
        fixture = "feature,area,priority,original,clone\nlogin,auth,must,yes,no\n"
        caminho.write_text(json.dumps({"casos": [
            {"id": "ok", "skill": "replica-diff", "script": "skills/replica-diff/scripts/parity.py",
             "argumentos": ["m.csv"], "fixtures": {"m.csv": fixture}, "espera_exit": 0},
            {"id": "quebrado", "skill": "replica-diff", "script": "skills/replica-diff/scripts/parity.py",
             "argumentos": ["m.csv"], "fixtures": {"m.csv": fixture}, "espera_exit": 0,
             "espera_texto": ["texto que nunca aparece"]},
        ]}, ensure_ascii=False), encoding="utf-8")
        r = executar(caminho, registrar=False, verbose=False)
        if r["passaram"] != 1:
            falhas.append(f"caso válido não passou (passaram={r['passaram']})")
        if r["falharam"] != 1:
            falhas.append(f"caso adulterado não reprovou (falharam={r['falharam']})")
        if not alvo.is_file():
            falhas.append("script de fixture ausente")
    if falhas:
        for f in falhas:
            print(f"FALHA: {f}")
        return 1
    print("OK: autoteste — caso determinístico passa, caso adulterado reprova, registro desligado")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="executa evals mecânicos de skill e registra o veredito")
    p.add_argument("--casos", default=str(CASOS))
    p.add_argument("--json", action="store_true")
    p.add_argument("--nao-registrar", action="store_true")
    p.add_argument("--autoteste", action="store_true")
    args = p.parse_args(argv)
    if args.autoteste:
        return autoteste()
    if not Path(args.casos).is_file():
        print(f"INVALID casos não encontrados: {args.casos}", file=sys.stderr)
        return 2
    r = executar(Path(args.casos), registrar=not args.nao_registrar, verbose=not args.json)
    if args.json:
        print(json.dumps({k: v for k, v in r.items() if k != "resultados"}, indent=2, ensure_ascii=False))
    print(f"\n{r['passaram']}/{r['casos']} casos mecânicos passaram · falhas: {r['falharam']} · inválidos: {r['invalidos']}")
    return 0 if r["falharam"] == 0 and r["invalidos"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
