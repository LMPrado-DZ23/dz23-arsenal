#!/usr/bin/env python3
"""checa-publicacao.py -- o que vai para o repositório público está publicável? (GOAL §13).

Varre **arquivos rastreados** pelo Git e classifica o achado:

  BLOQUEADOR  segredo, chave privada, token, credencial em claro — não publica de jeito nenhum
  ALTO        caminho absoluto da máquina do proprietário fora de `docs/evidence/`
  AVISO       caminho absoluto dentro de `docs/evidence/` (artefato operacional, sem segredo)
  AVISO       arquivo binário grande ou log bruto acima do limite

Não procura "coisa suspeita" genérica: cada padrão é específico e cada achado traz arquivo:linha.
Nada é corrigido automaticamente — decisão de publicar é humana.

Uso:
    python scripts/checa-publicacao.py [--json]
    python scripts/checa-publicacao.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

PADROES_BLOQUEADORES = [
    ("chave privada", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("slack token", re.compile(r"xox[baprs]-[0-9A-Za-z-]{10,}")),
    ("openai key", re.compile(r"sk-[A-Za-z0-9]{32,}")),
    ("anthropic key", re.compile(r"sk-ant-[A-Za-z0-9\-_]{20,}")),
    ("google api key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("senha em url", re.compile(r"[a-z]{3,10}://[^\s:/@]+:[^\s@]+@[^\s]+")),
    ("atribuicao de segredo", re.compile(r"(?i)\b(api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"][^'\"]{12,}['\"]")),
]
# Caminho DO PROPRIETÁRIO (usuário real) é o que não se publica. Caminho genérico de exemplo
# (C:\Users\<usuário>, /home/ubuntu) é documentação portátil e vira INFO, não bloqueio.
PADRAO_CAMINHO = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+lmpra[^\s\"']*")
PADRAO_WORKSPACE = re.compile(r"[A-Za-z]:[\\/]+IA-Workspace[^\s\"']*")
PADRAO_PROJETO = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[A-Za-z0-9._-]+[\\/]+Downloads")
PADRAO_HOME = re.compile(r"/home/lmpra/")
PADRAO_GENERICO = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\s\"']+|/home/[a-z0-9_-]+/")

LIMITE_BYTES = 1_500_000
EXT_BINARIAS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".zip", ".exe", ".dll", ".glb", ".wasm", ".pdf"}


def rastreados() -> list[str]:
    try:
        p = subprocess.run(["git", "ls-files"], cwd=str(RAIZ), capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return [l for l in (p.stdout or "").splitlines() if l.strip()]
    except OSError:
        return []


def varre(arquivos: list[str]) -> dict:
    achados = []
    for rel in arquivos:
        caminho = RAIZ / rel
        if not caminho.is_file():
            continue
        if caminho.suffix.lower() in EXT_BINARIAS:
            tamanho = caminho.stat().st_size
            if tamanho > LIMITE_BYTES:
                achados.append({"tipo": "binario_grande", "nivel": "AVISO", "arquivo": rel,
                                "linha": 0, "detalhe": f"{tamanho} bytes"})
            continue
        try:
            texto = caminho.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        evidencia = rel.startswith("docs/evidence/")
        # Mandato/anexo preservado byte a byte: o caminho da máquina está NO TEXTO DO DOCUMENTO
        # original, não é vazamento nosso. Alterar violaria a exigência de cópia idêntica.
        origem_preservada = rel.startswith("docs/mandato/originais/")
        # Teste que exercita detecção de segredo precisa conter padrão de segredo falso. Tratar como
        # segredo real seria punir o teste por testar; tratar como seguro sem dizer seria esconder.
        fixture = ("/test/" in rel or "/evals/" in rel or "/examples/" in rel
                   or "analisa-defensiva" in rel or "revisa-diff" in rel or "checa-publicacao" in rel)
        for n, linha in enumerate(texto.splitlines(), 1):
            for nome, padrao in PADROES_BLOQUEADORES:
                if padrao.search(linha):
                    achados.append({"tipo": nome, "nivel": "INFO" if fixture else "BLOQUEADOR",
                                    "arquivo": rel, "linha": n,
                                    "detalhe": "padrão de segredo em fixture de teste" if fixture else "padrão de segredo"})
            auto_referencia = rel.endswith("checa-publicacao.py")
            if (PADRAO_CAMINHO.search(linha) or PADRAO_HOME.search(linha)
            or PADRAO_WORKSPACE.search(linha) or PADRAO_PROJETO.search(linha)) and not auto_referencia:
                achados.append({"tipo": "caminho_do_proprietario",
                                "nivel": "AVISO" if (evidencia or origem_preservada) else "ALTO",
                                "arquivo": rel, "linha": n,
                                "detalhe": "caminho absoluto da máquina do proprietário"})
            elif PADRAO_GENERICO.search(linha):
                achados.append({"tipo": "caminho_generico", "nivel": "INFO", "arquivo": rel, "linha": n,
                                "detalhe": "caminho de exemplo/placeholder, não identifica a máquina"})
        if len(texto) > LIMITE_BYTES:
            achados.append({"tipo": "arquivo_grande", "nivel": "AVISO", "arquivo": rel, "linha": 0,
                            "detalhe": f"{len(texto)} caracteres"})
    resumo: dict[str, int] = {}
    for a in achados:
        resumo[a["nivel"]] = resumo.get(a["nivel"], 0) + 1
    bloqueadores = [a for a in achados if a["nivel"] == "BLOQUEADOR"]
    altos = [a for a in achados if a["nivel"] == "ALTO"]
    return {"arquivos_varridos": len(arquivos), "resumo": resumo, "achados": achados,
            "veredito": "FAIL" if bloqueadores or altos else "PASS",
            "criterio": "BLOQUEADOR e ALTO impedem publicação; AVISO é artefato operacional declarado"}


def autoteste() -> int:
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="dz23-pub-"))
    casos = [
        ("segredo.txt", "token = 'ghp_" + "a" * 36 + "'", "BLOQUEADOR"),
        ("caminho.md", r"C:\Users\lmpra\projeto\arquivo.txt", "ALTO"),
        ("limpo.md", "documento sem segredo e sem caminho absoluto", None),
        ("generico.md", r"C:\Users\<usuario>\.agents\skills", "INFO"),
    ]
    ok = True
    for nome, conteudo, esperado in casos:
        (tmp / nome).write_text(conteudo, encoding="utf-8")
        global RAIZ
        original = RAIZ
        RAIZ = tmp
        r = varre([nome])
        RAIZ = original
        niveis = {a["nivel"] for a in r["achados"]}
        if esperado is None and niveis:
            print(f"FALHA: arquivo limpo gerou achado {niveis}")
            ok = False
        if esperado and esperado not in niveis:
            print(f"FALHA: {nome} deveria gerar {esperado}, gerou {niveis}")
            ok = False
    if ok:
        print("OK: autoteste — segredo bloqueia, caminho absoluto é ALTO fora de evidence, arquivo limpo passa")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="checagem de publicação")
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

    r = varre(rastreados())
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        for a in r["achados"][:40]:
            print(f"  {a['nivel']:10} {a['arquivo']}:{a['linha']} [{a['tipo']}] {a['detalhe']}")
        print(f"{r['veredito']} · {r['arquivos_varridos']} arquivo(s) · {r['resumo']}")
    return 0 if r["veredito"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
