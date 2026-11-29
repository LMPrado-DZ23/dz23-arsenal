#!/usr/bin/env python3
"""dz23-doctor.py -- diagnóstico somente leitura do ambiente (GOAL Publicação §8).

Regra que este arquivo segue: **presença não é funcionamento**. `docker` no PATH com engine morta é
`NEEDS_RESTART`, não `PRESENT_OK`; `blender` instalado sem render é `PRESENT_OK` com capacidade
`NOT_TESTED`; harness sem autenticação é `NEEDS_AUTH`, não `MISSING`.

Nada aqui instala, eleva, abre rede por conta própria, lê token ou grava em lugar nenhum por padrão.
Cada linha carrega comando, saída sanitizada e classificação.

Uso:
    python scripts/dz23-doctor.py [--json] [--deep] [--autoteste]

Classificações: PRESENT_OK, MISSING, INCOMPATIBLE, NEEDS_AUTH, NEEDS_RESTART, UNSUPPORTED,
NOT_TESTED, BLOCKED.
Exit: 0 = nenhum MISSING/INCOMPATIBLE obrigatório · 1 = há pendência · 2 = erro de execução.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CASA = Path.home()
SCHEMA = 1

# (id, rótulo, comando de versão, versão mínima esperada como tupla, obrigatório por perfil)
PROGRAMAS = [
    ("python", "Python", [sys.executable, "--version"], (3, 10), True),
    ("git", "Git", ["git", "--version"], (2, 30), True),
    ("node", "Node.js", ["node", "--version"], (18, 0), False),
    ("npm", "npm", ["npm", "--version"], (9, 0), False),
    ("pnpm", "pnpm", ["pnpm", "--version"], (8, 0), False),
    ("go", "Go", ["go", "version"], (1, 20), False),
    ("pwsh", "PowerShell", ["pwsh", "-NoProfile", "-Command", "$PSVersionTable.PSVersion.ToString()"], (7, 0), False),
    ("rg", "ripgrep", ["rg", "--version"], (13, 0), False),
    ("jq", "jq", ["jq", "--version"], (1, 6), False),
    ("curl", "curl", ["curl", "--version"], (7, 0), False),
    ("docker", "Docker CLI", ["docker", "--version"], (20, 0), False),
    ("psql", "PostgreSQL client", ["psql", "--version"], (13, 0), False),
    ("blender", "Blender", ["blender", "--version"], (3, 0), False),
    ("ffmpeg", "FFmpeg", ["ffmpeg", "-version"], (5, 0), False),
    ("adb", "Android platform-tools", ["adb", "--version"], (30, 0), False),
    ("uv", "uv", ["uv", "--version"], (0, 4), False),
    ("yarn", "Yarn", ["yarn", "--version"], (1, 22), False),
    ("gh", "GitHub CLI", ["gh", "--version"], (2, 40), False),
    ("playwright", "Playwright CLI", ["npx", "playwright", "--version"], (1, 40), False),
    ("ollama", "Ollama", ["ollama", "--version"], (0, 1), False),
    ("qemu", "QEMU", ["qemu-system-x86_64", "--version"], (6, 0), False),
]

# Perfis do GOAL V3.1 §16. Cada perfil resolve dependencias; nao instala nada.
PERFIS = {
    "minimal": ["python", "git"],
    "developer": ["python", "git", "node", "npm", "rg", "jq", "curl"],
    "enterprise": ["python", "git", "node", "npm", "pnpm", "docker", "docker_engine", "gh", "rg"],
    "multiagent": ["python", "git", "node", "docker", "docker_engine", "gh"],
    "design": ["python", "git", "node", "playwright", "blender"],
    "mobile": ["python", "git", "node", "adb"],
    "security-defensive": ["python", "git", "gh", "docker", "docker_engine", "rg", "jq"],
    "research": ["python", "git", "curl", "gh"],
    "local-ai": ["python", "git", "ollama"],
    "full": [],  # resolvido como "todos os detectados", ver avalia_perfis
}

# Comando de instalacao por gerenciador NATIVO. Sao sugestoes para o plano; o doctor nunca executa.
COMANDOS = {
    "python": {"winget": "winget install Python.Python.3.12", "apt": "sudo apt install python3 python3-venv",
               "brew": "brew install python"},
    "git": {"winget": "winget install Git.Git", "apt": "sudo apt install git", "brew": "brew install git"},
    "node": {"winget": "winget install OpenJS.NodeJS.LTS", "apt": "sudo apt install nodejs npm",
             "brew": "brew install node"},
    "npm": {"winget": "winget install OpenJS.NodeJS.LTS", "apt": "sudo apt install npm", "brew": "brew install node"},
    "pnpm": {"winget": "corepack enable; corepack prepare pnpm@latest --activate",
             "apt": "corepack enable; corepack prepare pnpm@latest --activate",
             "brew": "brew install pnpm"},
    "yarn": {"winget": "corepack enable; corepack prepare yarn@stable --activate",
             "apt": "corepack enable; corepack prepare yarn@stable --activate", "brew": "brew install yarn"},
    "uv": {"winget": "winget install astral-sh.uv", "apt": "pipx install uv", "brew": "brew install uv"},
    "gh": {"winget": "winget install GitHub.cli", "apt": "sudo apt install gh", "brew": "brew install gh"},
    "rg": {"winget": "winget install BurntSushi.ripgrep.MSVC", "apt": "sudo apt install ripgrep",
           "brew": "brew install ripgrep"},
    "jq": {"winget": "winget install jqlang.jq", "apt": "sudo apt install jq", "brew": "brew install jq"},
    "curl": {"winget": "winget install cURL.cURL", "apt": "sudo apt install curl", "brew": "brew install curl"},
    "docker": {"winget": "winget install Docker.DockerDesktop", "apt": "documentacao oficial do Docker Engine",
               "brew": "brew install --cask docker"},
    "docker_engine": {"winget": "iniciar Docker Desktop", "apt": "sudo systemctl start docker",
                      "brew": "abrir Docker Desktop"},
    "psql": {"winget": "winget install PostgreSQL.PostgreSQL.17", "apt": "sudo apt install postgresql-client",
             "brew": "brew install postgresql@17"},
    "blender": {"winget": "winget install BlenderFoundation.Blender", "apt": "sudo snap install blender --classic",
                "brew": "brew install --cask blender"},
    "ffmpeg": {"winget": "winget install Gyan.FFmpeg", "apt": "sudo apt install ffmpeg", "brew": "brew install ffmpeg"},
    "adb": {"winget": "winget install Google.PlatformTools", "apt": "sudo apt install android-tools-adb",
            "brew": "brew install --cask android-platform-tools"},
    "playwright": {"winget": "npm i -g playwright; npx playwright install chromium",
                   "apt": "npm i -g playwright; npx playwright install --with-deps chromium",
                   "brew": "npm i -g playwright; npx playwright install chromium"},
    "ollama": {"winget": "winget install Ollama.Ollama", "apt": "instalador oficial em ollama.com/install.sh",
               "brew": "brew install --cask ollama"},
    "qemu": {"winget": "winget install SoftwareFreedomConservancy.QEMU", "apt": "sudo apt install qemu-system-x86",
             "brew": "brew install qemu"},
    "cursor": {"winget": "winget install Anysphere.Cursor", "apt": "pacote oficial do fabricante",
               "brew": "brew install --cask cursor"},
}

HARNESSES = [
    ("claude", "Claude Code", CASA / ".claude"),
    ("codex", "Codex", CASA / ".codex"),
    ("qwen", "Qwen Code", CASA / ".qwen"),
    ("cursor", "Cursor", CASA / ".cursor"),
]


def _roda(cmd: list[str], timeout: int = 20) -> dict:
    exe = cmd[0]
    if not (Path(exe).is_file() or shutil.which(exe)):
        return {"exit": None, "saida": "", "erro": "não encontrado"}
    try:
        if os.name == "nt" and not Path(exe).suffix.lower() in {".exe", ".bat", ".cmd"}:
            # CLIs instaladas por npm são shims .cmd/.ps1: subprocess direto falha, shell resolve
            p = subprocess.run(" ".join(cmd), shell=True, capture_output=True, text=True, timeout=timeout,
                               encoding="utf-8", errors="replace")
        else:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                               encoding="utf-8", errors="replace")
        saida = ((p.stdout or "") + (p.stderr or "")).strip()
        return {"exit": p.returncode, "saida": saida[:300], "erro": ""}
    except subprocess.TimeoutExpired:
        return {"exit": None, "saida": "", "erro": "timeout"}
    except OSError as exc:
        return {"exit": None, "saida": "", "erro": str(exc)[:120]}


def _versao_numerica(texto: str) -> tuple[int, ...] | None:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", texto or "")
    if not m:
        return None
    return tuple(int(g) for g in m.groups() if g is not None)


CAMINHOS_CONHECIDOS = {
    "cursor": [
        Path.home() / "AppData" / "Local" / "Programs" / "cursor" / "resources" / "app" / "bin" / "cursor.cmd",
        Path("/Applications/Cursor.app/Contents/MacOS/Cursor"),
    ],
    "blender": [
        Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"),
        Path("/Applications/Blender.app/Contents/MacOS/Blender"),
        Path("/usr/bin/blender"),
    ],
}


def _com_path_conhecido(ident: str, cmd: list[str]) -> list[str]:
    if shutil.which(cmd[0]) or Path(cmd[0]).is_file():
        return cmd
    for candidato in CAMINHOS_CONHECIDOS.get(ident, []):
        if candidato.is_file():
            return [str(candidato)] + cmd[1:]
    return cmd


def classifica_programa(item: tuple) -> dict:
    ident, rotulo, cmd, minimo, obrigatorio = item
    cmd = _com_path_conhecido(ident, cmd)
    r = _roda(cmd)
    if r["erro"] == "timeout":
        return {"id": ident, "rotulo": rotulo, "comando": " ".join(cmd), "versao": None,
                "classificacao": "BLOCKED", "obrigatorio": obrigatorio,
                "detalhe": "comando não respondeu dentro do tempo"}
    if r["erro"] == "não encontrado":
        return {"id": ident, "rotulo": rotulo, "comando": " ".join(cmd), "versao": None,
                "classificacao": "MISSING", "obrigatorio": obrigatorio, "detalhe": "não está no PATH"}
    versao = _versao_numerica(r["saida"])
    if r["exit"] not in (0, None) and not versao:
        return {"id": ident, "rotulo": rotulo, "comando": " ".join(cmd), "versao": None,
                "classificacao": "INCOMPATIBLE", "obrigatorio": obrigatorio,
                "detalhe": f"exit {r['exit']}: {r['erro'] or r['saida'][:80]}"}
    if ident == "adb":
        # a versão do adb é a do bridge (1.0.41), não a do SDK: comparação semântica não se aplica
        return {"id": ident, "rotulo": rotulo, "comando": " ".join(cmd),
                "versao": (r["saida"].splitlines()[0][:40] if r["saida"] else None),
                "classificacao": "PRESENT_OK", "obrigatorio": obrigatorio,
                "detalhe": "versão do bridge; SDK verificado à parte"}
    if versao and versao < minimo:
        return {"id": ident, "rotulo": rotulo, "comando": " ".join(cmd),
                "versao": ".".join(map(str, versao)), "classificacao": "INCOMPATIBLE",
                "obrigatorio": obrigatorio, "detalhe": f"mínimo {'.'.join(map(str, minimo))}"}
    return {"id": ident, "rotulo": rotulo, "comando": " ".join(cmd),
            "versao": ".".join(map(str, versao)) if versao else r["saida"][:20],
            "classificacao": "PRESENT_OK", "obrigatorio": obrigatorio, "detalhe": ""}


def checa_docker_engine() -> dict:
    if not shutil.which("docker"):
        return {"id": "docker_engine", "rotulo": "Docker engine", "comando": "docker info",
                "classificacao": "MISSING", "detalhe": "CLI ausente"}
    r = _roda(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=25)
    if r["erro"] == "timeout":
        return {"id": "docker_engine", "rotulo": "Docker engine", "comando": "docker info",
                "classificacao": "BLOCKED", "detalhe": "engine não respondeu no tempo"}
    if r["exit"] == 0 and r["saida"].strip():
        return {"id": "docker_engine", "rotulo": "Docker engine", "comando": "docker info",
                "versao": r["saida"].strip().splitlines()[0][:40], "classificacao": "PRESENT_OK",
                "detalhe": "engine responde"}
    return {"id": "docker_engine", "rotulo": "Docker engine", "comando": "docker info",
            "classificacao": "NEEDS_RESTART", "detalhe": "CLI existe, engine não responde (iniciar Docker Desktop/serviço)"}


def classifica_harness(item: tuple) -> dict:
    ident, rotulo, dir_conf = item
    cli = _roda(_com_path_conhecido(ident, [ident, "--version"]))
    tem_cli = cli["erro"] != "não encontrado" and bool(cli["saida"])
    if not tem_cli and not dir_conf.is_dir():
        return {"id": ident, "rotulo": rotulo, "classificacao": "MISSING",
                "detalhe": "sem CLI e sem diretório de configuração"}
    if not tem_cli:
        return {"id": ident, "rotulo": rotulo, "classificacao": "NOT_TESTED",
                "detalhe": "configuração presente, sem CLI para prova funcional"}
    # autenticação sem expor credencial: só presença de arquivo de credencial conhecido
    pistas = [dir_conf / ".credentials.json", dir_conf / "auth.json", dir_conf / "oauth.json"]
    autenticado = any(p.is_file() for p in pistas)
    return {"id": ident, "rotulo": rotulo, "versao": cli["saida"][:60],
            "classificacao": "PRESENT_OK" if autenticado else "NEEDS_AUTH",
            "detalhe": "credencial presente" if autenticado else "CLI responde; login não detectado"}


def skills_instaladas() -> dict:
    raiz_skills = CASA / ".agents" / "skills"
    if not raiz_skills.is_dir():
        return {"id": "skills", "rotulo": "Skills instaladas", "classificacao": "MISSING",
                "detalhe": f"{raiz_skills} não existe"}
    instaladas = sorted(p.name for p in raiz_skills.iterdir() if p.is_dir() and p.name.startswith(("dz23", "replica", "prune", "untangle", "web-design")))
    repo = sorted(p.name for p in (RAIZ / "skills").iterdir() if p.is_dir()) if (RAIZ / "skills").is_dir() else []
    faltando = [s for s in repo if s not in instaladas]
    return {"id": "skills", "rotulo": "Skills instaladas", "instaladas": len(instaladas),
            "no_repo": len(repo), "faltando": faltando,
            "classificacao": "PRESENT_OK" if not faltando else "MISSING",
            "detalhe": "" if not faltando else f"{len(faltando)} skill(s) do repo não instalada(s)"}


def recursos() -> dict:
    dados = {"os": f"{platform.system()} {platform.release()}", "arch": platform.machine(),
             "python": platform.python_version()}
    try:
        dados["cpu_logicos"] = os.cpu_count()
    except Exception:  # noqa: BLE001
        dados["cpu_logicos"] = None
    dados["ram_gib"] = _ram_gib()
    dados["vram_gib"] = _vram_gib()
    try:
        uso = shutil.disk_usage(str(RAIZ))
        dados["disco_livre_gib"] = round(uso.free / 1024 ** 3, 1)
    except OSError:
        dados["disco_livre_gib"] = None
    return dados


def _ram_gib() -> float | None:
    """RAM total. `os.sysconf` não existe no Windows; lá usamos GlobalMemoryStatusEx via ctypes."""
    try:
        if hasattr(os, "sysconf"):
            return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
    except (ValueError, OSError, AttributeError):
        pass
    if os.name == "nt":
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

            estado = MEMORYSTATUSEX()
            estado.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(estado)):
                return round(estado.ullTotalPhys / 1024 ** 3, 1)
        except (OSError, AttributeError, ValueError):
            return None
    return None


def _vram_gib() -> float | None:
    """VRAM da primeira GPU NVIDIA, quando nvidia-smi existe. Ausência é None, não zero."""
    if not shutil.which("nvidia-smi"):
        return None
    r = _roda(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"], timeout=15)
    if r["exit"] != 0 or not r["saida"]:
        return None
    try:
        primeira = r["saida"].splitlines()[0].strip().split()[0]
        return round(int(primeira) / 1024, 1)
    except (ValueError, IndexError):
        return None


def avalia_perfis(itens: list[dict]) -> dict:
    """Diz, por perfil, o que falta. Não instala, não altera: só mede a distância."""
    estado = {i["id"]: i["classificacao"] for i in itens}
    saida = {}
    for nome, exige in PERFIS.items():
        alvo = exige or [i for i in estado if estado[i] != "MISSING"]
        faltando = [d for d in alvo if estado.get(d) not in {"PRESENT_OK", "NOT_TESTED"}]
        saida[nome] = {"exige": len(alvo), "faltando": faltando,
                       "satisfeito": not faltando,
                       "pode_rodar": [d for d in alvo if estado.get(d) == "PRESENT_OK"]}
    return saida


def plano_de(itens: list[dict], perfil: str = "minimal") -> dict:
    """Plano de instalação do perfil: o que falta, comando nativo sugerido e privilégio. Nunca executa."""
    gerenciador = {"Windows": "winget", "Darwin": "brew"}.get(platform.system(), "apt")
    estado = {i["id"]: i for i in itens}
    alvo = PERFIS.get(perfil) or list(estado)
    acoes = []
    for ident in alvo:
        item = estado.get(ident)
        if not item or item["classificacao"] == "PRESENT_OK":
            continue
        comando = COMANDOS.get(ident, {}).get(gerenciador)
        acoes.append({
            "id": ident,
            "rotulo": item.get("rotulo", ident),
            "classificacao": item["classificacao"],
            "motivo": item.get("detalhe", ""),
            "comando_sugerido": comando,
            "privilegio": "elevado" if comando and ("sudo" in comando or "winget" in comando) else "usuario",
            "rollback": "desinstalar pelo mesmo gerenciador; nenhum estado do Arsenal muda",
            "requer_autorizacao": True,
        })
    return {
        "schema": 1,
        "perfil": perfil,
        "gerenciador": gerenciador,
        "somente_leitura": True,
        "executa_nada": True,
        "acoes": acoes,
        "resumo": {"total": len(acoes),
                   "elevadas": sum(1 for a in acoes if a["privilegio"] == "elevado"),
                   "sem_comando_conhecido": sum(1 for a in acoes if not a["comando_sugerido"])},
        "nota": "comandos são sugestão do gerenciador nativo; nada é executado sem aprovação explícita",
    }


def diagnostico(deep: bool = False) -> dict:
    programas = [classifica_programa(p) for p in PROGRAMAS]
    extras = [checa_docker_engine(), skills_instaladas()]
    harnesses = [classifica_harness(h) for h in HARNESSES]
    itens = programas + extras
    pendencias = [i for i in itens if i["classificacao"] in {"MISSING", "INCOMPATIBLE"} and i.get("obrigatorio")]
    doc = {
        "schema": SCHEMA,
        "executado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "somente_leitura": True,
        "recursos": recursos(),
        "programas": programas,
        "extras": extras,
        "harnesses": harnesses,
        "resumo": {
            "PRESENT_OK": sum(1 for i in itens + harnesses if i["classificacao"] == "PRESENT_OK"),
            "MISSING": sum(1 for i in itens + harnesses if i["classificacao"] == "MISSING"),
            "INCOMPATIBLE": sum(1 for i in itens + harnesses if i["classificacao"] == "INCOMPATIBLE"),
            "NEEDS_AUTH": sum(1 for i in itens + harnesses if i["classificacao"] == "NEEDS_AUTH"),
            "NEEDS_RESTART": sum(1 for i in itens + harnesses if i["classificacao"] == "NEEDS_RESTART"),
            "NOT_TESTED": sum(1 for i in itens + harnesses if i["classificacao"] == "NOT_TESTED"),
            "BLOCKED": sum(1 for i in itens + harnesses if i["classificacao"] == "BLOCKED"),
        },
        "pendencias_obrigatorias": [p["id"] for p in pendencias],
        "perfis": avalia_perfis(itens),
        "nota": "presença não é funcionamento: Docker com CLI e engine morta sai como NEEDS_RESTART",
    }
    if deep:
        doc["mcp_handshake"] = _handshake()
    return doc


def _handshake() -> dict:
    pacote = RAIZ / "mcp" / "dz23-subagents-universal-mcp"
    if not (pacote / "src" / "index.js").is_file():
        return {"classificacao": "MISSING", "detalhe": "pacote do núcleo ausente"}
    env = {k: v for k, v in os.environ.items() if not k.startswith("DZ23_")}
    script = (
        "import{spawn}from'node:child_process';"
        "const p=spawn(process.execPath,['src/index.js','--stdio'],{stdio:['pipe','pipe','ignore'],env:process.env});"
        "let b='';const s=m=>p.stdin.write(JSON.stringify(m)+'\\n');"
        "s({jsonrpc:'2.0',id:1,method:'initialize',params:{protocolVersion:'2024-11-05',capabilities:{},clientInfo:{name:'doctor',version:'1'}}});"
        "p.stdout.on('data',d=>{b+=d;let i;while((i=b.indexOf('\\n'))>=0){const l=b.slice(0,i).trim();b=b.slice(i+1);if(!l)continue;"
        "try{const m=JSON.parse(l);if(m.id===1){s({jsonrpc:'2.0',method:'notifications/initialized'});s({jsonrpc:'2.0',id:2,method:'tools/list'});}"
        "if(m.id===2){console.log(JSON.stringify({ok:true,ferramentas:(m.result.tools||[]).length,servidor:m.result.serverInfo||null}));process.exit(0);}}catch{}}});"
        "setTimeout(()=>{console.log(JSON.stringify({ok:false,motivo:'timeout'}));process.exit(1);},15000);"
    )
    try:
        p = subprocess.run(["node", "--input-type=module", "-e", script], cwd=str(pacote),
                           capture_output=True, text=True, timeout=40, encoding="utf-8", errors="replace", env=env)
        linha = (p.stdout or "").strip().splitlines()[-1] if (p.stdout or "").strip() else ""
        dados = json.loads(linha) if linha else {"ok": False, "motivo": "sem saída"}
    except (subprocess.TimeoutExpired, json.JSONDecodeError, IndexError) as exc:
        dados = {"ok": False, "motivo": exc.__class__.__name__}
    return {"classificacao": "PRESENT_OK" if dados.get("ok") else "BLOCKED", **dados}


def autoteste() -> int:
    """Classificações testadas com detectores falsos — não depende do ambiente da máquina."""
    casos = []
    fake_missing = lambda cmd, t=20: {"exit": None, "saida": "", "erro": "não encontrado"}
    fake_velho = lambda cmd, t=20: {"exit": 0, "saida": "python 3.8.1", "erro": ""}
    fake_ok = lambda cmd, t=20: {"exit": 0, "saida": "python 3.12.10", "erro": ""}
    global _roda
    original = _roda
    for nome, fake, esperado in [("ausente", fake_missing, "MISSING"),
                                 ("versao antiga", fake_velho, "INCOMPATIBLE"),
                                 ("ok", fake_ok, "PRESENT_OK")]:
        _roda = fake
        r = classifica_programa(("python", "Python", ["python", "--version"], (3, 10), True))
        casos.append((nome, r["classificacao"], esperado))
    _roda = original
    falhas = [c for c in casos if c[1] != c[2]]
    if falhas:
        print(f"FALHA: classificações erradas: {falhas}")
        return 1
    _roda = lambda cmd, t=20: {"exit": None, "saida": "", "erro": "timeout"}
    r = classifica_programa(("python", "Python", ["python", "--version"], (3, 10), True))
    if r["classificacao"] != "BLOCKED":
        print(f"FALHA: timeout deveria virar BLOCKED (não PRESENT_OK), veio {r['classificacao']}")
        return 1
    _roda = original
    if _versao_numerica("node v26.13.1") != (26, 13, 1):
        print("FALHA: extração de versão falhou")
        return 1
    # plano: item MISSING vira ação com comando e exigência de autorização; PRESENT_OK não vira ação
    falsos = [{"id": "pnpm", "rotulo": "pnpm", "classificacao": "MISSING", "detalhe": "não está no PATH"},
              {"id": "python", "rotulo": "Python", "classificacao": "PRESENT_OK", "detalhe": ""}]
    plano = plano_de(falsos, "enterprise")
    ids = [a["id"] for a in plano["acoes"]]
    if ids != ["pnpm"] or not plano["acoes"][0]["requer_autorizacao"]:
        print(f"FALHA: plano deveria listar só pnpm e exigir autorização, veio {ids}")
        return 1
    if not plano["executa_nada"]:
        print("FALHA: plano precisa declarar que não executa")
        return 1
    print("OK: autoteste — ausente sem PATH, versão antiga incompatível, versão ok presente; "
          "parsing de versão e plano de perfil conferem")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="diagnóstico somente leitura do ambiente")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--deep", action="store_true", help="inclui handshake do MCP (mais lento)")
    ap.add_argument("--plan", action="store_true", help="plano de instalacao do perfil (nao executa)")
    ap.add_argument("--perfil", default="minimal", choices=sorted(PERFIS))
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.autoteste:
        return autoteste()

    doc = diagnostico(args.deep)
    if args.plan:
        itens = doc["programas"] + doc["extras"]
        print(json.dumps(plano_de(itens, args.perfil), indent=2, ensure_ascii=False))
        return 0
    if args.json:
        print(json.dumps(doc, indent=2, ensure_ascii=False))
    else:
        r = doc["recursos"]
        print(f"ambiente: {r['os']} · {r['arch']} · python {r['python']} · {r['cpu_logicos']} CPU · "
              f"{r['ram_gib']} GiB RAM · {r['disco_livre_gib']} GiB livres")
        for i in doc["programas"] + doc["extras"] + doc["harnesses"]:
            versa = f" {i.get('versao')}" if i.get("versao") else ""
            print(f"  {i['classificacao']:14} {i['rotulo']:24}{versa}")
            if i.get("detalhe"):
                print(f"  {'':14} ↳ {i['detalhe']}")
        print(f"resumo: {doc['resumo']}")
        if doc["pendencias_obrigatorias"]:
            print(f"pendências obrigatórias: {doc['pendencias_obrigatorias']}")
    return 0 if not doc["pendencias_obrigatorias"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
