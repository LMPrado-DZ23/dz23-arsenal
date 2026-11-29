"""CLI do dz23arsenal — casca fina sobre os verificadores empacotados.

Regra de desenho: nenhuma lógica nova aqui. O CLI resolve o caminho do script empacotado, executa com
o mesmo interpretador e repassa o código de saída **sem alterar**. Se um verificador falhar, o `dz23`
falha com o mesmo exit code — o pacote não "conserta" resultado.

Uso:
    dz23 version
    dz23 doctor [--json] [--plan --perfil developer]
    dz23 install [--dry-run] [--only a,b] [--dest DIR]
    dz23 verify [--strict]
    dz23 rollback
    dz23 capabilities rota "revisar migracao de banco"
    dz23 sandbox --autoteste
    dz23 gateway probe --servidor dz23-subagents
    dz23 memory resumo
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

SCRIPTS = {
    "doctor": "dz23-doctor.py",
    "install": "dz23-install.py",
    "plan": "dz23-install.py",
    "verify": "dz23-install.py",
    "rollback": "dz23-install.py",
    "capabilities": "dz23-capabilities.py",
    "sandbox": "dz23-sandbox.py",
    "gateway": "dz23-gateway.py",
    "memory": "dz23-memory.py",
}
ALIASES = {"cap": "capabilities", "sandbox": "sandbox"}


def _raiz() -> Path:
    from . import raiz_dados

    return raiz_dados()


def _ajuda() -> str:
    linhas = [
        "dz23 — DZ23 Arsenal (dados empacotados)",
        "",
        "Uso: dz23 <comando> [argumentos...]",
        "",
        "Comandos:",
        "  version                        versão do pacote e da raiz de dados",
        "  doctor [--json] [--plan --perfil X]   diagnóstico somente leitura",
        "  install|plan|verify|rollback   ciclo de instalação das skills",
        "  capabilities [gerar|rota ...]  registro e roteador de capacidades",
        "  sandbox [--autoteste|--contrato]       execução isolada em container",
        "  gateway [probe|chamar|listar]  gateway MCP por allowlist",
        "  memory [list|stats|resumo|export|purge|dedup]",
        "",
        "Os argumentos vão para o verificador original, sem tradução. Exit code é preservado.",
    ]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in {"-h", "--help", "help"}:
        print(_ajuda())
        return 0 if argv else 2

    comando = ALIASES.get(argv[0], argv[0])
    if comando in {"version", "--version", "-V"}:
        from . import __version__

        raiz = _raiz()
        skills = len([p for p in (raiz / "skills").glob("*") if p.is_dir()]) if (raiz / "skills").is_dir() else 0
        print(f"dz23arsenal {__version__} · dados: {raiz} · skills: {skills}")
        if not raiz.is_dir():
            print("AVISO: raiz de dados ausente — instalação incompleta", file=sys.stderr)
            return 1
        return 0

    script = SCRIPTS.get(comando)
    if not script:
        print(f"ERRO: comando desconhecido: {argv[0]}", file=sys.stderr)
        print(_ajuda(), file=sys.stderr)
        return 2
    caminho = _raiz() / "scripts" / script
    if not caminho.is_file():
        print(f"ERRO: script empacotado ausente: {caminho}", file=sys.stderr)
        return 1

    # `plan/verify/rollback` são subcomandos do instalador: reconstruir o argv original.
    resto = argv[1:]
    # `plan/verify/rollback` são subcomandos do instalador e precisam viajar como argv[1].
    # `doctor` NÃO: o dz23-doctor.py é um script próprio e não aceita a palavra "doctor".
    if comando in {"plan", "verify", "rollback"} and (not resto or resto[0] != comando):
        resto = [comando, *resto]

    env = dict(os.environ)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    processo = subprocess.run([sys.executable, str(caminho), *resto], cwd=str(_raiz()), env=env)
    return processo.returncode


if __name__ == "__main__":
    raise SystemExit(main())
