#!/usr/bin/env python3
"""analisa-defensiva.py -- achado defensivo com causa, correção e reteste (D6 da MATRIX-v2.0).

O critério D6 não pede "um scanner": pede que o achado tenha **causa, correção e reteste** e que a
análise não invente problema onde não há. Um detector que só aponta linha é metade do ciclo — quem
recebe o achado precisa saber por que aquilo é problema e como verificar que deixou de ser.

Regras são heurísticas explícitas, curtidas para falso positivo baixo:

  SEG-01 segredo literal em código        SEG-04 hash fraco (md5/sha1)
  SEG-02 eval/exec de entrada             SEG-05 CORS curinga com credencial
  SEG-03 SQL por concatenação             SEG-06 caminho sem normalização

Cada achado sai com: id, regra, severidade, arquivo:linha, prova redigida, causa e correção. O
estado é CONFIRMED na detecção e FIXED quando a correção documentada é aplicada e o reteste não
encontra mais a regra.

Nada aqui executa o alvo: só lê texto. Fixtures são benignas e vivem em diretório temporário.

Uso:
    python scripts/analisa-defensiva.py <diretorio> [--json]
    python scripts/analisa-defensiva.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

REGRAS = [
    {
        "id": "SEG-01", "severidade": "alta",
        "padrao": re.compile(r"(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
        "causa": "credencial literal no código versionado: vaza por histórico, log e fork",
        "correcao": "ler de variável de ambiente e falhar fechado quando ausente",
    },
    {
        "id": "SEG-02", "severidade": "alta",
        "padrao": re.compile(r"(?<![.\w])(eval|exec)\s*\("),  # .exec() de child_process e regex.exec nao sao eval
        "causa": "execução de string avaliada: qualquer entrada vira código",
        "correcao": "trocar por interpretador restrito (ast.literal_eval / parser explícito)",
    },
    {
        "id": "SEG-03", "severidade": "media",
        "padrao": re.compile(r"(?i)(select|insert|update|delete)\b[^;]{0,80}(\+\s*\w+|\bformat\s*\(|%\s*\w+)"),
        "causa": "consulta montada por concatenação: injeção de SQL",
        "correcao": "usar parâmetro vinculado (placeholder) em vez de interpolar valor",
    },
    {
        "id": "SEG-04", "severidade": "media",
        "padrao": re.compile(r"\b(hashlib\.(md5|sha1)|md5\(|sha1\()"),
        "causa": "hash criptograficamente quebrado para senha ou integridade",
        "correcao": "usar sha256+ com sal (ou argon2/bcrypt para senha)",
    },
    {
        "id": "SEG-05", "severidade": "alta",
        "padrao": re.compile(r"(?i)allow_origins\s*=\s*\[?\s*['\"]\*['\"]"),
        "causa": "CORS curinga: qualquer origem lê resposta autenticada",
        "correcao": "listar origens explícitas e nunca combinar curinga com credencial",
    },
    {
        "id": "SEG-06", "severidade": "media",
        "padrao": re.compile(r"(?i)(open|read_text|read_bytes)\s*\(\s*[^)\s]*request\.(args|form|json)"),
        "causa": "caminho vindo da requisição sem normalização: path traversal",
        "correcao": "resolver com Path(...).resolve() e exigir que continue dentro da raiz",
    },
]

EXTENSOES = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".go", ".rb", ".php"}


def redige(linha: str) -> str:
    """A prova não pode ser o segredo: mostra o formato, não o valor."""
    return re.sub(r"(['\"])[^'\"]{8,}\1", r"\1***\1", linha.strip())[:120]


def analisa(raiz: Path) -> list[dict]:
    achados = []
    for arq in sorted(raiz.rglob("*")):
        if not arq.is_file() or arq.suffix.lower() not in EXTENSOES:
            continue
        try:
            linhas = arq.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for n, linha in enumerate(linhas, 1):
            if linha.lstrip().startswith(("#", "//", "*")):
                continue
            for regra in REGRAS:
                if regra["padrao"].search(linha):
                    achados.append({
                        "regra": regra["id"], "severidade": regra["severidade"],
                        "arquivo": str(arq.relative_to(raiz)).replace("\\", "/"), "linha": n,
                        "prova": redige(linha), "causa": regra["causa"],
                        "correcao": regra["correcao"], "estado": "CONFIRMED",
                    })
    return achados


def autoteste() -> int:
    """Fixture vulnerável -> achados; correção aplicada -> FIXED; fixture limpa -> zero achados."""
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / "vulneravel.py").write_text(
            "API_KEY = '" + ("sk-" + "live-" + "abc123456789") + "'\n"
            "def roda(entrada):\n"
            "    return eval(entrada)\n"
            "def hash_senha(s):\n"
            "    import hashlib\n"
            "    return hashlib.md5(s.encode()).hexdigest()\n",
            encoding="utf-8")
        achados = analisa(base)
        ids = {a["regra"] for a in achados}
        if not {"SEG-01", "SEG-02", "SEG-04"} <= ids:
            print(f"FALHA: fixture vulnerável não acusou o esperado: {sorted(ids)}")
            return 1
        if any("sk-live" in a["prova"] for a in achados):
            print("FALHA: prova vazou o segredo em vez de redigir")
            return 1
        if not all(a["causa"] and a["correcao"] for a in achados):
            print("FALHA: achado sem causa ou correção")
            return 1

        # aplica a correção documentada e retesta
        (base / "vulneravel.py").write_text(
            "import os\n"
            "API_KEY = os.environ['API_KEY']\n"
            "import ast\n"
            "def roda(entrada):\n"
            "    return ast.literal_eval(entrada)\n"
            "def hash_senha(s):\n"
            "    import hashlib\n"
            "    return hashlib.sha256(s.encode()).hexdigest()\n",
            encoding="utf-8")
        depois = analisa(base)
        if depois:
            print(f"FALHA: reteste ainda acusa {[a['regra'] for a in depois]}")
            return 1

        # controle negativo: arquivo limpo não gera achado
        (base / "limpo.py").write_text("def soma(a, b):\n    return a + b\n", encoding="utf-8")
        (base / "vulneravel.py").unlink()
        if analisa(base):
            print("FALHA: fixture limpa gerou falso positivo")
            return 1

        print(f"OK: autoteste — {len(achados)} achado(s) com causa/correção, reteste FIXED e controle negativo limpo")
        return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="análise defensiva com causa, correção e reteste")
    ap.add_argument("diretorio", nargs="?", help="diretório a analisar")
    ap.add_argument("--json", action="store_true", help="saída JSON")
    ap.add_argument("--autoteste", action="store_true", help="exercita detecção, reteste e controle negativo")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    if not args.diretorio:
        print("FALHA: informe o diretório (ou use --autoteste)")
        return 2

    raiz = Path(args.diretorio).resolve()
    if not raiz.is_dir():
        print(f"FALHA: diretório inexistente: {raiz}")
        return 2
    if raiz == Path.home().anchor or str(raiz) in {"C:\\", "/"}:
        print("FALHA: recusado analisar a raiz do sistema")
        return 2

    achados = analisa(raiz)
    if args.json:
        print(json.dumps(achados, indent=2, ensure_ascii=False))
    else:
        for a in achados:
            print(f"{a['regra']} {a['severidade']:6} {a['arquivo']}:{a['linha']} — {a['causa']}")
            print(f"   correção: {a['correcao']}")
        print(f"{len(achados)} achado(s) · estado CONFIRMED · reteste exige reexecutar após a correção")
    return 0 if not achados else 1


if __name__ == "__main__":
    raise SystemExit(main())
