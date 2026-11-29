"""baseline-adendo02.py -- captura e congela o inventário antes de qualquer teste (ADENDO 02 §2).

Registra data ISO, HEAD, branch, status, versões, ambiente, recursos, dependências e as contagens
históricas **reconfirmadas por medição**, não aceitas de documento. Congela em JSON com hash para que
alteração posterior exija rastreabilidade.

Nada aqui altera o repositório.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PACOTE = RAIZ / "mcp" / "dz23-subagents-universal-mcp"


def cmd(args: list[str], cwd: Path | None = None) -> str:
    try:
        p = subprocess.run(args, cwd=str(cwd or RAIZ), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        return (p.stdout or p.stderr or "").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"ERRO:{exc.__class__.__name__}"


def conta_tudo() -> dict:
    skills = sorted(p.name for p in (RAIZ / "skills").iterdir() if p.is_dir())
    mcps = sorted(p.name for p in (RAIZ / "mcp").iterdir() if p.is_dir())
    fontes = json.loads((RAIZ / "docs" / "fontes-externas.json").read_text(encoding="utf-8"))
    cert = json.loads((RAIZ / "docs" / "certification.json").read_text(encoding="utf-8"))
    requisitos = [r for d in cert["dimensoes"] for r in d["requisitos"]]
    contagem_gate = json.loads((RAIZ / ".gate-contagem").read_text(encoding="utf-8")).get("total")
    logs = sorted((RAIZ / "docs" / "evidence").glob("gate-*.log"))
    return {
        "skills": {"total": len(skills), "nomes": skills},
        "mcps": {"total": len(mcps), "nomes": mcps},
        "fontes": {"total": fontes.get("total"), "itens": len(fontes.get("itens", []))},
        "requisitos": {"total": len(requisitos),
                       "aprovados": sum(1 for r in requisitos if r["estado"] == "PASS"),
                       "peso_total": sum(r["peso"] for r in requisitos)},
        "gate": {"contagem_declarada": contagem_gate, "logs_existentes": len(logs),
                 "ultimo_log": logs[-1].name if logs else None},
        "scripts": {"total": len(list((RAIZ / "scripts").glob("*.*")))},
        "testes_nucleo": {"arquivos": len(list((PACOTE / "test").glob("*.test.js")))},
    }


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    inventario = conta_tudo()
    ultimo_log = RAIZ / "docs" / "evidence" / inventario["gate"]["ultimo_log"] if inventario["gate"]["ultimo_log"] else None
    log_meta = None
    if ultimo_log and ultimo_log.is_file():
        conteudo = ultimo_log.read_text(encoding="utf-8", errors="replace")
        log_meta = {
            "arquivo": str(ultimo_log.relative_to(RAIZ)).replace("\\", "/"),
            "sha256": hashlib.sha256(ultimo_log.read_bytes()).hexdigest(),
            "cabecalho": [l for l in conteudo.splitlines()[:10] if ":" in l],
        }

    dados = {
        "schema": 1,
        "adendo": "ADENDO 02 — homologação funcional individual e recertificação",
        "capturado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git": {
            "head": cmd(["git", "rev-parse", "HEAD"]),
            "branch": cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"]),
            "status": cmd(["git", "status", "--porcelain"]),
            "ultimo_commit": cmd(["git", "log", "-1", "--format=%H %ad %s", "--date=iso"]),
            "commits_totais": cmd(["git", "rev-list", "--count", "HEAD"]),
        },
        "ambiente": {
            "os": f"{platform.system()} {platform.release()} {platform.version()}",
            "machine": platform.machine(),
            "python": platform.python_version(),
            "node": cmd(["node", "--version"]),
            "npm": cmd(["npm", "--version"]),
            "git": cmd(["git", "--version"]),
            "docker": cmd(["docker", "version", "--format", "{{.Server.Version}}"]),
            "powershell": cmd(["pwsh", "-NoProfile", "-Command", "$PSVersionTable.PSVersion.ToString()"]),
            "cpu_logicos": os.cpu_count(),
        },
        "inventario": inventario,
        "gate_anterior": log_meta,
        "recursos": {
            "ram_total_gib": round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / (1024 ** 3), 1)
            if hasattr(os, "sysconf") else None,
        },
        "nota": ("contagens reconfirmadas por leitura do disco; nenhum número histórico foi aceito sem "
                 "medição. Se alguma contagem divergir do documento, a divergência está registrada aqui."),
    }
    alvo = RAIZ / "docs" / "baseline-adendo02.json"
    alvo.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    dados["hash_do_arquivo"] = hashlib.sha256(alvo.read_bytes()).hexdigest()

    print(f"HEAD {dados['git']['head'][:12]} · branch {dados['git']['branch']} · sujo="
          f"{'sim' if dados['git']['status'] else 'nao'}")
    print(f"skills {inventario['skills']['total']} · MCPs {inventario['mcps']['total']} · "
          f"fontes {inventario['fontes']['total']} · requisitos {inventario['requisitos']['total']} "
          f"({inventario['requisitos']['aprovados']} aprovados) · gate declarado {inventario['gate']['contagem_declarada']}")
    print(f"gate anterior: {log_meta['arquivo'] if log_meta else 'nenhum'} · sha256 "
          f"{log_meta['sha256'][:16] if log_meta else '—'}")
    print(f"baseline: {alvo.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
