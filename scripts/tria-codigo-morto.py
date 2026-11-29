#!/usr/bin/env python3
"""tria-codigo-morto.py -- triagem dos achados de código morto (T3.3).

O verificador responde "este export não é usado dentro do pacote". Isso NÃO significa "apague": um
export pode ser superfície pública consumida por teste, documentação ou por quem instala o pacote.
Apagar por reflexo quebra consumidor; ignorar por reflexo deixa lixo.

A triagem classifica cada achado com evidência de busca:
- `usado_em_teste`   -> o nome aparece em test/ (consumidor real, export legítimo);
- `usado_em_doc`     -> o nome aparece em docs/ ou README (contrato documentado);
- `sem_referencia`   -> nenhuma ocorrência fora da própria definição: candidato a remoção.

Nada é apagado aqui. O produto é a lista classificada, para decisão consciente.

Uso:
    python scripts/tria-codigo-morto.py [--json]
    python scripts/tria-codigo-morto.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CHECADOR = RAIZ / "scripts" / "checa-codigo-morto.py"
SAIDA = RAIZ / "docs" / "codigo-morto-triagem.json"
PACOTE = RAIZ / "mcp" / "dz23-subagents-universal-mcp"


def achados() -> list[dict]:
    p = subprocess.run([sys.executable, str(CHECADOR), "--json"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    texto = (p.stdout or "").strip()
    if not texto.startswith("["):
        raise SystemExit(f"FALHA: checador não devolveu JSON (exit {p.returncode})")
    return json.loads(texto)


def ocorrencias(nome: str) -> dict:
    """Conta ocorrências do nome fora da definição, separando teste de documento."""
    def conta(raiz: Path, sufixos: tuple[str, ...]) -> int:
        total = 0
        for caminho in raiz.rglob("*"):
            if not caminho.is_file() or caminho.suffix not in sufixos:
                continue
            if "node_modules" in caminho.parts or "__pycache__" in caminho.parts:
                continue
            try:
                texto = caminho.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            total += len(re.findall(rf"\b{re.escape(nome)}\b", texto))
        return total

    em_teste = conta(PACOTE / "test", (".js", ".mjs")) if (PACOTE / "test").is_dir() else 0
    em_doc = conta(RAIZ / "docs", (".md",))
    return {"em_teste": em_teste, "em_doc": em_doc}


def classifica(lista: list[dict]) -> dict:
    itens = []
    for a in lista:
        nome = a.get("simbolo") or a.get("nome") or ""
        if not nome:
            continue
        oc = ocorrencias(nome)
        if a.get("tipo") != "export_sem_uso":
            classe = "revisar_manual"
        elif oc["em_teste"] > 0:
            classe = "usado_em_teste"
        elif oc["em_doc"] > 0:
            classe = "usado_em_doc"
        else:
            classe = "sem_referencia"
        itens.append({**a, "classe": classe, **oc})
    resumo: dict[str, int] = {}
    for i in itens:
        resumo[i["classe"]] = resumo.get(i["classe"], 0) + 1
    return {"total": len(itens), "resumo": resumo, "itens": itens,
            "criterio": ("export só é código morto se não tem consumidor em teste nem em documentação; "
                         "sem_referencia é candidato, não ordem de remoção")}


def autoteste() -> int:
    # a classificação não pode chamar de morto o que o teste usa
    r = classifica([{"tipo": "export_sem_uso", "simbolo": "buildTools", "arquivo": "x.js"}])
    if r["itens"][0]["classe"] != "usado_em_teste":
        print(f"FALHA: buildTools (usado em teste) classificado como {r['itens'][0]['classe']}")
        return 1
    r2 = classifica([{"tipo": "export_sem_uso", "simbolo": "nomeQueNaoExisteEmLugarNenhum1234", "arquivo": "x.js"}])
    if r2["itens"][0]["classe"] != "sem_referencia":
        print(f"FALHA: símbolo inexistente classificado como {r2['itens'][0]['classe']}")
        return 1
    r3 = classifica([{"tipo": "dependencia_nao_usada", "simbolo": "undici", "arquivo": "package.json"}])
    if r3["itens"][0]["classe"] != "revisar_manual":
        print(f"FALHA: dependência deveria ir para revisão manual, foi {r3['itens'][0]['classe']}")
        return 1
    print("OK: autoteste — usados em teste e doc não são mortos; inexistente é sem_referencia; dependência vai para revisão")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="triagem de código morto")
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

    r = classifica(achados())
    SAIDA.write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        for classe, n in sorted(r["resumo"].items(), key=lambda kv: -kv[1]):
            print(f"  {classe}: {n}")
        print(f"{r['total']} achado(s) triado(s) · laudo: {SAIDA.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
