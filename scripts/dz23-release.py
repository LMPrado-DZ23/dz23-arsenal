#!/usr/bin/env python3
"""dz23-release.py — versiona e prepara o release **sem depender de action de terceiro**.

Por que existe: o `release-please-action` reprovava em main com erro de parser GraphQL
(`unexpected token ' '`), e um workflow vermelho em main é pendência visível. Este script faz o
trabalho que importa — manter UMA versão em quatro lugares e gerar a nota de release a partir do
histórico — de forma determinística, auditável e testável offline (`--autoteste`).

A versão vive em quatro arquivos e precisa ser idêntica nos quatro:
    1. pyproject.toml                          (project.version)
    2. .release-please-manifest.json           (".": "x.y.z")
    3. src/dz23arsenal/__init__.py             (__version__)
    4. CHANGELOG.md                            (entrada `## [x.y.z]` no topo)

Comandos:
    verificar [--permitir-pyip-existente]   confere as quatro fontes (e colisão no PyPI, se online)
    bump {patch|minor|major} [--dry-run]    calcula a próxima versão e reescreve as quatro fontes
    notas                                   imprime a nota de release (commits desde a última tag)
    --autoteste                             prova o ciclo num repositório temporário

Nenhum comando publica nada. Publicar é o workflow (`release-please.yml`), por OIDC.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PYPROJECT = RAIZ / "pyproject.toml"
MANIFEST = RAIZ / ".release-please-manifest.json"
INIT = RAIZ / "src" / "dz23arsenal" / "__init__.py"
CHANGELOG = RAIZ / "CHANGELOG.md"
PACOTE = "dz23arsenal"


def _ler_versao(arquivo: Path, padrao: str) -> str | None:
    if not arquivo.is_file():
        return None
    m = re.search(padrao, arquivo.read_text(encoding="utf-8"))
    return m.group(1) if m else None


def versoes(raiz: Path = RAIZ) -> dict[str, str | None]:
    pyproject = raiz / "pyproject.toml"
    manifest = raiz / ".release-please-manifest.json"
    init = raiz / "src" / "dz23arsenal" / "__init__.py"
    changelog = raiz / "CHANGELOG.md"
    return {
        "pyproject": _ler_versao(pyproject, r'(?m)^version\s*=\s*"([^"]+)"'),
        "manifest": _ler_versao(manifest, r'"\.\"\s*:\s*"([^"]+)"'),
        "init": _ler_versao(init, r'__version__\s*=\s*"([^"]+)"'),
        "changelog": _ler_versao(changelog, r"(?m)^##\s*\[(\d+\.\d+\.\d+)\]"),
    }


def verificar(raiz: Path = RAIZ, consultar_pypi: bool = True) -> list[str]:
    problemas: list[str] = []
    v = versoes(raiz)
    faltando = [k for k, valor in v.items() if not valor]
    if faltando:
        problemas.append(f"versão ausente em: {', '.join(sorted(faltando))}")
    distintas = {k: x for k, x in v.items() if x}
    if len(set(distintas.values())) > 1:
        detalhe = ", ".join(f"{k}={x}" for k, x in sorted(distintas.items()))
        problemas.append(f"versões divergentes entre fontes: {detalhe}")
    if problemas or not consultar_pypi:
        return problemas

    versao = next(iter(set(distintas.values())))
    try:
        import urllib.request

        url = f"https://pypi.org/pypi/{PACOTE}/{versao}/json"
        with urllib.request.urlopen(url, timeout=15) as resposta:  # noqa: S310 (URL fixa)
            if resposta.status == 200:
                problemas.append(
                    f"{PACOTE} {versao} já existe no PyPI; bump de versão é obrigatório antes de publicar"
                )
    except Exception:  # rede fora, 404, TLS: não é falha de consistência
        pass
    return problemas


def prox_versao(atual: str, parte: str) -> str:
    maior, menor, patch = (int(x) for x in atual.split("."))
    if parte == "major":
        return f"{maior + 1}.0.0"
    if parte == "minor":
        return f"{maior}.{menor + 1}.0"
    return f"{maior}.{menor}.{patch + 1}"


def _commits_desde_ultima_tag(raiz: Path) -> list[str]:
    try:
        tag = subprocess.run(["git", "describe", "--tags", "--abbrev=0"], cwd=raiz,
                             capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        tag = ""
    intervalo = f"{tag}..HEAD" if tag else "HEAD"
    try:
        saida = subprocess.run(["git", "log", "--no-merges", "--pretty=%s", intervalo], cwd=raiz,
                               capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [linha.strip() for linha in saida.splitlines() if linha.strip()]


GRUPOS = (
    ("feat", "Adicionado"),
    ("fix", "Corrigido"),
    ("docs", "Documentação"),
    ("ci", "CI e automação"),
    ("chore", "Manutenção"),
    ("test", "Testes"),
)


def notas(raiz: Path = RAIZ, versao: str | None = None) -> str:
    versao = versao or versoes(raiz)["pyproject"] or "0.0.0"
    commits = _commits_desde_ultima_tag(raiz)
    grupos: dict[str, list[str]] = {}
    for assunto in commits:
        m = re.match(r"(\w+)(?:\([^)]*\))?!?:\s*(.+)", assunto)
        tipo, texto = (m.group(1), m.group(2)) if m else ("outros", assunto)
        grupos.setdefault(tipo, []).append(texto)
    linhas = [f"## [{versao}] — {date.today().isoformat()}", ""]
    escreveu = False
    for tipo, titulo in GRUPOS + (("outros", "Outros"),):
        if grupos.get(tipo):
            linhas += [f"### {titulo}", ""]
            linhas += [f"- {texto}" for texto in grupos[tipo]]
            linhas.append("")
            escreveu = True
    if not escreveu:
        linhas += ["### Mudanças", "", "- (sem commits desde a última tag)", ""]
    return "\n".join(linhas).rstrip() + "\n"


def bump(raiz: Path, parte: str, dry_run: bool = False, escrever_notas: bool = True) -> str:
    v = versoes(raiz)
    atual = v["pyproject"] or v["manifest"] or v["init"]
    if not atual:
        raise SystemExit("não achei a versão atual em pyproject/manifest/__init__")
    nova = prox_versao(atual, parte)
    if dry_run:
        print(f"[dry-run] {atual} -> {nova}")
        return nova

    pyproject = (raiz / "pyproject.toml").read_text(encoding="utf-8")
    (raiz / "pyproject.toml").write_text(
        re.sub(r'(?m)^version\s*=\s*"[^"]+"', f'version = "{nova}"', pyproject, count=1), encoding="utf-8")

    manifest = json.loads((raiz / ".release-please-manifest.json").read_text(encoding="utf-8"))
    manifest["."] = nova
    (raiz / ".release-please-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    init = (raiz / "src" / "dz23arsenal" / "__init__.py").read_text(encoding="utf-8")
    (raiz / "src" / "dz23arsenal" / "__init__.py").write_text(
        re.sub(r'__version__\s*=\s*"[^"]+"', f'__version__ = "{nova}"', init, count=1), encoding="utf-8")

    if escrever_notas:
        changelog = (raiz / "CHANGELOG.md").read_text(encoding="utf-8")
        novo_bloco = notas(raiz, nova)
        # A entrada nova entra ANTES da primeira seção "## [", preservando qualquer preâmbulo
        # (título e notas de lacuna) que o changelog já tenha.
        m = re.search(r"(?m)^##\s*\[", changelog)
        if m:
            antes, depois = changelog[: m.start()], changelog[m.start():]
            (raiz / "CHANGELOG.md").write_text(f"{antes.rstrip()}\n\n{novo_bloco}\n{depois}", encoding="utf-8")
        else:
            (raiz / "CHANGELOG.md").write_text(novo_bloco + "\n" + changelog, encoding="utf-8")
    return nova


def _fixture(raiz: Path) -> None:
    (raiz / "src" / "dz23arsenal").mkdir(parents=True, exist_ok=True)
    (raiz / "pyproject.toml").write_text('[project]\nname = "dz23arsenal"\nversion = "1.2.3"\n', encoding="utf-8")
    (raiz / ".release-please-manifest.json").write_text('{\n  ".": "1.2.3"\n}\n', encoding="utf-8")
    (raiz / "src" / "dz23arsenal" / "__init__.py").write_text('__version__ = "1.2.3"\n', encoding="utf-8")
    (raiz / "CHANGELOG.md").write_text("# Changelog\n\n## [1.2.3] — 2026-01-01\n\n- inicial\n", encoding="utf-8")


def autoteste() -> int:
    falhas: list[str] = []
    with tempfile.TemporaryDirectory(prefix="dz23-release-") as tmp:
        raiz = Path(tmp)
        _fixture(raiz)
        if verificar(raiz, consultar_pypi=False):
            falhas.append(f"fixture consistente reprovada: {verificar(raiz, consultar_pypi=False)}")
        nova = bump(raiz, "patch", escrever_notas=True)
        if nova != "1.2.4":
            falhas.append(f"bump patch devia dar 1.2.4, deu {nova}")
        problemas = verificar(raiz, consultar_pypi=False)
        if problemas:
            falhas.append(f"após bump, consistência falhou: {problemas}")
        v = versoes(raiz)
        if set(v.values()) != {"1.2.4"}:
            falhas.append(f"fontes divergentes após bump: {v}")
        # mutação: quebrar uma fonte tem de reprovar
        (raiz / "src" / "dz23arsenal" / "__init__.py").write_text('__version__ = "9.9.9"\n', encoding="utf-8")
        if not verificar(raiz, consultar_pypi=False):
            falhas.append("divergência entre fontes NÃO foi detectada (verificador decorativo)")
    # aritmética
    casos = {("1.2.3", "patch"): "1.2.4", ("1.2.3", "minor"): "1.3.0", ("1.2.3", "major"): "2.0.0",
             ("0.9.9", "minor"): "0.10.0"}
    for (atual, parte), esperado in casos.items():
        if prox_versao(atual, parte) != esperado:
            falhas.append(f"prox_versao({atual}, {parte}) = {prox_versao(atual, parte)}, esperado {esperado}")
    if falhas:
        for f in falhas:
            print(f"FALHA: {f}")
        return 1
    print("OK: autoteste — fixture consistente, bump patch/minor/major corretos, mutação reprovada")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="versiona o dz23arsenal nas quatro fontes e gera a nota de release")
    p.add_argument("--autoteste", action="store_true", help="prova o ciclo num diretório temporário")
    sub = p.add_subparsers(dest="cmd")

    v = sub.add_parser("verificar", help="confere as quatro fontes (e colisão no PyPI)")
    v.add_argument("--offline", action="store_true", help="não consulta o PyPI")

    b = sub.add_parser("bump", help="calcula e aplica a próxima versão")
    b.add_argument("parte", choices=["patch", "minor", "major"])
    b.add_argument("--dry-run", action="store_true")
    b.add_argument("--sem-notas", action="store_true", help="não mexe no CHANGELOG")

    n = sub.add_parser("notas", help="imprime a nota de release")
    n.add_argument("--versao")

    args = p.parse_args(argv)
    if args.autoteste:
        return autoteste()
    if args.cmd == "verificar":
        problemas = verificar(consultar_pypi=not args.offline)
        if problemas:
            for x in problemas:
                print(f"FALHA: {x}")
            return 1
        print(f"PASS · versões coerentes: {versoes()}")
        return 0
    if args.cmd == "bump":
        nova = bump(RAIZ, args.parte, dry_run=args.dry_run, escrever_notas=not args.sem_notas)
        if not args.dry_run:
            problemas = verificar(consultar_pypi=False)
            if problemas:
                for x in problemas:
                    print(f"FALHA: {x}")
                return 1
            print("PASS · quatro fontes coerentes após o bump")
            # Última linha é a versão: o workflow extrai daqui sem parser de texto frágil.
            print(f"versão aplicada: {nova}")
        return 0
    if args.cmd == "notas":
        print(notas(RAIZ, args.versao), end="")
        return 0
    p.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
