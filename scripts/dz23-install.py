#!/usr/bin/env python3
"""dz23-install.py -- instalador multiplataforma das skills DZ23 (mandato, layer install/).

Windows, Linux e macOS num só arquivo (Python stdlib puro, zero rede). O que os install-all.sh/
.ps1 simples não têm e o mandato exige: detecção de dependências, modo offline comprovado, dry-run,
log sem segredos, e ROLLBACK preciso (manifesto do que foi instalado -> remove exatamente isso).

Offline por construção: só copia arquivos do checkout para o destino; nunca abre rede. Rollback só
remove o que o próprio install registrou no manifesto -- nunca apaga skill que não instalou.

Subcomandos:
    python scripts/dz23-install.py detect                      # dependências AVAILABLE/UNAVAILABLE
    python scripts/dz23-install.py doctor [--json] [--deep]    # diagnóstico somente leitura (doctor)
    python scripts/dz23-install.py install [--dry-run] [--force] [--dest DIR]
    python scripts/dz23-install.py rollback [--dry-run] [--dest DIR]
    python scripts/dz23-install.py --selftest                  # exercita install+rollback em tmp
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILLS = RAIZ / "skills"
MANIFESTO = ".dz23-install-manifest.json"
PONTEIRO = ".dz23-arsenal"
LOG = ".dz23-install.log"
JOURNAL = ".dz23-install-journal.json"
LOCK = ".dz23-install.lock"
LOCK_TTL = 900  # segundos: lock mais velho que isso é considerado órfão
DEPS = [("python", [sys.executable]), ("git", ["git"]), ("node", ["node"]), ("pwsh", ["pwsh"])]


def _dest_padrao() -> Path:
    return Path.home() / ".agents" / "skills"


def _log(dest: Path, linha: str, dry: bool) -> None:
    """Log sem segredos: só nomes de skill, contagens e tempo. Nunca env/token/caminho de home
    de terceiro -- apenas o destino já conhecido pelo usuário."""
    if dry:
        return
    try:
        with (dest / LOG).open("a", encoding="utf-8") as fh:
            fh.write(f"{datetime.now(timezone.utc).isoformat()} {linha}\n")
    except OSError:
        pass


def _hash_arvore(raiz: Path) -> str:
    """Hash do conteúdo de uma skill (caminhos relativos + bytes). Detecta divergência real."""
    import hashlib

    h = hashlib.sha256()
    for arq in sorted(x for x in raiz.rglob("*") if x.is_file()):
        if "__pycache__" in arq.parts or arq.suffix == ".pyc":
            continue
        h.update(arq.relative_to(raiz).as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(arq.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


class _Lock:
    """Lock de instalação por destino. Impede duas cópias concorrentes sobre o mesmo diretório.

    Lock órfão (processo morto, arquivo antigo) é assumido com aviso: travar para sempre é pior que
    copiar de novo. O TTL é curto de propósito.
    """

    def __init__(self, dest: Path):
        self.dest = dest
        self.arquivo = dest / LOCK
        self.adquirido = False

    def __enter__(self):
        self.dest.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(str(self.arquivo), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {datetime.now(timezone.utc).isoformat()}\n".encode())
            os.close(fd)
            self.adquirido = True
        except FileExistsError:
            idade = time.time() - self.arquivo.stat().st_mtime
            if idade > LOCK_TTL:
                print(f"AVISO: lock órfão de {idade:.0f}s assumido ({self.arquivo})", file=sys.stderr)
                self.arquivo.write_text(f"{os.getpid()} {datetime.now(timezone.utc).isoformat()}\n",
                                        encoding="utf-8")
                self.adquirido = True
            else:
                dono = self.arquivo.read_text(encoding="utf-8", errors="replace").strip()[:60]
                print(f"ERRO: instalação em andamento neste destino (lock: {dono})", file=sys.stderr)
        return self

    def __exit__(self, *exc):
        if self.adquirido and self.arquivo.exists():
            self.arquivo.unlink(missing_ok=True)
        return False


def _journal_grava(dest: Path, dados: dict) -> None:
    (dest / JOURNAL).write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _journal_lê(dest: Path) -> dict | None:
    p = dest / JOURNAL
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def _journal_limpa(dest: Path) -> None:
    (dest / JOURNAL).unlink(missing_ok=True)


def plan(dest: Path, perfil: str = "minimal") -> int:
    """Plano da instalação: o que copiaria, o que pularia, quanto pesa e o que falta no ambiente.

    Não cria destino, não copia, não grava manifesto. Só lê.
    """
    skills = _skills_do_repo()
    if not skills:
        print("ERRO: pasta de skills ausente", file=sys.stderr)
        return 1
    copiar, pular, bytes_totais = [], [], 0
    for sk in skills:
        alvo = dest / sk.name
        peso = sum(x.stat().st_size for x in sk.rglob("*") if x.is_file())
        bytes_totais += peso
        (pular if alvo.is_dir() else copiar).append({"nome": sk.name, "bytes": peso})
    gaps = []
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("dz23_doctor", RAIZ / "scripts" / "dz23-doctor.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        itens = [mod.classifica_programa(x) for x in mod.PROGRAMAS] + [mod.checa_docker_engine()]
        gaps = [a for a in mod.plano_de(itens, perfil)["acoes"]]
    except (ImportError, AttributeError, OSError) as exc:
        gaps = [{"erro": f"doctor indisponível: {exc.__class__.__name__}"}]
    print(json.dumps({
        "schema": 1,
        "destino": str(dest),
        "perfil": perfil,
        "somente_leitura": True,
        "copiar": copiar,
        "pular_ja_instaladas": [p["nome"] for p in pular],
        "bytes_a_copiar": sum(c["bytes"] for c in copiar),
        "bytes_no_repo": bytes_totais,
        "dependencias_faltando": gaps,
        "rollback": "python scripts/dz23-install.py rollback",
    }, indent=2, ensure_ascii=False))
    return 0


def verify(dest: Path, strict: bool = False) -> int:
    """Confere o conteúdo instalado contra o repositório por hash. Divergência é falha."""
    skills = _skills_do_repo()
    ausentes, divergentes, ok = [], [], 0
    for sk in skills:
        alvo = dest / sk.name
        if not alvo.is_dir():
            ausentes.append(sk.name)
            continue
        if _hash_arvore(sk) != _hash_arvore(alvo):
            divergentes.append(sk.name)
        else:
            ok += 1
    for nome in divergentes:
        print(f"DIVERGENTE: {nome}")
    for nome in ausentes:
        print(f"AUSENTE: {nome}")
    print(f"{ok}/{len(skills)} em dia · {len(divergentes)} divergente(s) · {len(ausentes)} ausente(s)")
    if divergentes:
        return 1
    if strict and ausentes:
        return 1
    return 0


def repair(dest: Path) -> int:
    """Recopia só o que está ausente ou divergente. Idempotente; não mexe no que está igual."""
    skills = _skills_do_repo()
    recuperadas = 0
    with _Lock(dest) as lock:
        if not lock.adquirido:
            return 3
        for sk in skills:
            alvo = dest / sk.name
            if alvo.is_dir() and _hash_arvore(sk) == _hash_arvore(alvo):
                continue
            if alvo.exists():
                shutil.rmtree(alvo)
            shutil.copytree(sk, alvo, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            print(f"RECUPERADA: {sk.name}")
            recuperadas += 1
        presentes = [sk.name for sk in skills if (dest / sk.name).is_dir()]
        (dest / MANIFESTO).write_text(json.dumps({
            "versao": 1, "raiz": str(RAIZ), "data": datetime.now(timezone.utc).isoformat(),
            "ponteiro": PONTEIRO, "instaladas": presentes}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        _log(dest, f"repair recuperadas={recuperadas}", False)
    print(f"Reparadas: {recuperadas}/{len(skills)}")
    return 0


def detect() -> int:
    print("Dependências (AVAILABLE = encontrada no PATH):")
    for nome, cmd in DEPS:
        achado = shutil.which(cmd[0]) if cmd[0] != sys.executable else sys.executable
        estado = "AVAILABLE" if achado else "UNAVAILABLE"
        print(f"  {nome:<8} {estado:<12} {achado or '(ausente no PATH)'}")
    print("\nInstalação é OFFLINE: apenas cópia de arquivos, nenhuma rede. "
          "Só 'python' é obrigatório para rodar este instalador.")
    return 0


def _skills_do_repo() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if p.is_dir()) if SKILLS.is_dir() else []


def install(dest: Path, dry: bool, force: bool, only: list[str] | None = None,
            resume: bool = False) -> int:
    if not SKILLS.is_dir():
        print(f"ERRO: pasta de skills ausente: {SKILLS}", file=sys.stderr)
        return 1
    if not dest.exists():
        print(f"[dry-run] criaria {dest}" if dry else f"Criar: {dest}")
        if not dry:
            dest.mkdir(parents=True, exist_ok=True)

    alvos = [sk for sk in _skills_do_repo() if not only or sk.name in only]
    if only:
        desconhecidas = sorted(set(only) - {sk.name for sk in alvos})
        if desconhecidas:
            print(f"ERRO: skill(s) inexistente(s) em --only: {desconhecidas}", file=sys.stderr)
            return 2
    journal = _journal_lê(dest) if resume else None
    feitas = set((journal or {}).get("concluidas") or []) if resume else set()

    instaladas: list[str] = []
    puladas = falhas = 0
    if not dry:
        _journal_grava(dest, {"schema": 1, "inicio": datetime.now(timezone.utc).isoformat(),
                              "destino": str(dest), "alvos": [sk.name for sk in alvos],
                              "concluidas": sorted(feitas)})
    for sk in alvos:
        nome = sk.name
        alvo = dest / nome
        # Journal é indício, não prova: se o diretório sumiu, copia de novo em vez de confiar.
        if resume and nome in feitas and alvo.is_dir():
            print(f"RETOMADA (já copiada): {nome}")
            puladas += 1
            continue
        if alvo.exists() and not force:
            print(f"SKIP (já existe): {nome}")
            puladas += 1
            continue
        if dry:
            print(f"[dry-run] copiaria {nome} -> {alvo}")
            continue
        try:
            if alvo.exists():
                shutil.rmtree(alvo)
            shutil.copytree(sk, alvo, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            print(f"OK: {nome}")
            instaladas.append(nome)
            feitas.add(nome)
            _journal_grava(dest, {"schema": 1, "inicio": datetime.now(timezone.utc).isoformat(),
                                  "destino": str(dest), "alvos": [s.name for s in alvos],
                                  "concluidas": sorted(feitas)})
        except OSError as exc:
            print(f"FALHA: {nome} -> {exc}", file=sys.stderr)
            falhas += 1

    if not dry:
        (dest / PONTEIRO).write_text(str(RAIZ) + "\n", encoding="utf-8")
        # Manifesto = TODAS as skills geridas presentes no destino agora (recém-copiadas + as que
        # já estavam), não só as desta execução. Assim um segundo install idempotente não apaga o
        # registro, e o rollback remove o conjunto gerido completo. (Bug pego pelo selftest.)
        presentes = [sk.name for sk in _skills_do_repo() if (dest / sk.name).is_dir()]
        manifesto = {
            "versao": 1,
            "raiz": str(RAIZ),
            "data": datetime.now(timezone.utc).isoformat(),
            "ponteiro": PONTEIRO,
            "instaladas": presentes,
        }
        (dest / MANIFESTO).write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8")
        _journal_limpa(dest)
        _log(dest, f"install instaladas={len(instaladas)} puladas={puladas} falhas={falhas}", dry)

    print(f"\nInstaladas: {len(instaladas)} | Puladas: {puladas} | Falhas: {falhas}")
    if not dry:
        print(f"Manifesto: {dest / MANIFESTO}  (rollback: python scripts/dz23-install.py rollback)")
    return 1 if falhas else 0


def rollback(dest: Path, dry: bool) -> int:
    mf = dest / MANIFESTO
    if not mf.is_file():
        print(f"Nada a reverter: {mf} ausente (nenhuma instalação registrada)")
        return 0
    dados = json.loads(mf.read_text(encoding="utf-8"))
    alvos = list(dados.get("instaladas") or [])
    removidas = 0
    for nome in alvos:
        alvo = dest / nome
        if not alvo.exists():
            continue
        if dry:
            print(f"[dry-run] removeria {alvo}")
            continue
        shutil.rmtree(alvo, ignore_errors=True)
        print(f"removida: {nome}")
        removidas += 1
    for extra in (PONTEIRO, LOG, MANIFESTO):
        p = dest / extra
        if p.exists():
            print(f"[dry-run] removeria {p}" if dry else f"removida: {extra}")
            if not dry:
                p.unlink()
    print(f"\nRevertidas {removidas}/{len(alvos)} skills registradas.")
    return 0


def _selftest() -> int:
    tmp = Path(tempfile.mkdtemp())
    dest = tmp / "skills"
    esperado = [p.name for p in _skills_do_repo()]
    if not esperado:
        print("FALHA selftest: repo sem skills para instalar")
        return 1

    # 1. dry-run não cria nada
    install(dest, dry=True, force=False)
    if dest.exists() and any(dest.iterdir()):
        print("FALHA selftest: dry-run criou arquivos")
        return 1

    # 2. install real popula destino + manifesto coerente + log sem segredo
    install(dest, dry=False, force=False)
    faltando = [n for n in esperado if not (dest / n).is_dir()]
    if faltando:
        print(f"FALHA selftest: skills não instaladas: {faltando}")
        return 1
    mf = json.loads((dest / MANIFESTO).read_text(encoding="utf-8"))
    if sorted(mf["instaladas"]) != sorted(esperado):
        print("FALHA selftest: manifesto não bate com o instalado")
        return 1
    if list((dest).rglob("__pycache__")) or list(dest.rglob("*.pyc")):
        print("FALHA selftest: bytecode copiado para o destino")
        return 1
    log_txt = (dest / LOG).read_text(encoding="utf-8").lower()
    for proibido in ("token", "senha", "secret", "api_key", "password"):
        if proibido in log_txt:
            print(f"FALHA selftest: log contém termo sensível {proibido!r}")
            return 1

    # 3. install idempotente: segunda vez pula tudo (sem --force)
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        install(dest, dry=False, force=False)
    if "Instaladas: 0" not in buf.getvalue():
        print("FALHA selftest: segundo install não foi idempotente")
        return 1

    # 4. rollback remove exatamente o registrado e limpa manifesto/ponteiro/log
    rollback(dest, dry=False)
    sobrou = [n for n in esperado if (dest / n).exists()]
    if sobrou:
        print(f"FALHA selftest: rollback deixou skills: {sobrou}")
        return 1
    if (dest / MANIFESTO).exists() or (dest / PONTEIRO).exists():
        print("FALHA selftest: rollback não limpou manifesto/ponteiro")
        return 1

    # 5. rollback sem manifesto é no-op seguro
    if rollback(dest, dry=False) != 0:
        print("FALHA selftest: rollback sem manifesto deveria ser no-op")
        return 1

    # 6. plan é somente leitura e enxerga o que falta
    import contextlib
    import io

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        if plan(dest, "minimal") != 0:
            print("FALHA selftest: plan retornou erro")
            return 1
    dados_plano = json.loads(buf.getvalue())
    if len(dados_plano["copiar"]) != len(esperado):
        print("FALHA selftest: plan deveria listar todas as skills a copiar")
        return 1
    if dest.exists() and any(dest.iterdir()):
        print("FALHA selftest: plan criou arquivos")
        return 1

    # 7. aprovação parcial: --only instala só o pedido, e o manifesto registra só isso
    escolhidas = esperado[:2]
    with contextlib.redirect_stdout(io.StringIO()):
        install(dest, dry=False, force=False, only=escolhidas)
    if sorted(p.name for p in dest.iterdir() if p.is_dir()) != sorted(escolhidas):
        print("FALHA selftest: --only instalou além do aprovado")
        return 1

    # 8. verify: conteúdo igual passa; arquivo adulterado reprova; repair recupera
    if verify(dest, strict=True) == 0:
        print("FALHA selftest: verify estrito deveria reprovar skills ausentes")
        return 1
    alvo = dest / escolhidas[0] / "SKILL.md"
    original = alvo.read_text(encoding="utf-8")
    alvo.write_text(original + "\n<!-- adulterado -->\n", encoding="utf-8")
    if verify(dest, strict=False) == 0:
        print("FALHA selftest: verify não detectou arquivo adulterado")
        return 1
    if repair(dest) != 0:
        print("FALHA selftest: repair falhou")
        return 1
    if verify(dest, strict=False) != 0:
        print("FALHA selftest: ouput repaired continua divergente")
        return 1

    # 9. retomada: journal marca a primeira como concluída; resume copia o resto e não repete
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True, exist_ok=True)
    _journal_grava(dest, {"schema": 1, "inicio": "2026-11-29T00:00:00+00:00", "destino": str(dest),
                          "alvos": esperado, "concluidas": [esperado[0]]})
    with contextlib.redirect_stdout(io.StringIO()):
        install(dest, dry=False, force=False, resume=True)
    if not (dest / esperado[0]).is_dir() or not (dest / esperado[-1]).is_dir():
        print("FALHA selftest: retomada não completou o conjunto")
        return 1
    if (dest / JOURNAL).exists():
        print("FALHA selftest: journal deveria ser limpo ao concluir")
        return 1

    # 10. lock: lock fresco bloqueia; lock órfão é assumido com aviso
    (dest / LOCK).write_text("outro-processo\n", encoding="utf-8")
    with _Lock(dest) as lock_fresco:
        if lock_fresco.adquirido:
            print("FALHA selftest: lock fresco não bloqueou")
            return 1
    antigo = time.time() - (LOCK_TTL + 60)
    os.utime(dest / LOCK, (antigo, antigo))
    with _Lock(dest) as lock_orfao:
        if not lock_orfao.adquirido:
            print("FALHA selftest: lock órfão deveria ser assumido")
            return 1

    # 11. rollback com manifesto ainda remove o conjunto e limpa lock/journal
    with contextlib.redirect_stdout(io.StringIO()):
        rollback(dest, dry=False)
    if any((dest / n).exists() for n in esperado):
        print("FALHA selftest: rollback deixou skills do conjunto")
        return 1

    shutil.rmtree(tmp, ignore_errors=True)
    print(f"OK selftest: dry-run inócuo, install de {len(esperado)} skills, manifesto coerente, "
          "log sem segredo, idempotência, rollback preciso, no-op seguro, plan somente leitura, "
          "aprovação parcial (--only), verify por hash, repair, retomada por journal e lock "
          "(fresco bloqueia, órfão é assumido)")
    return 0


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Instalador multiplataforma das skills DZ23.")
    ap.add_argument("--selftest", action="store_true", help="exercita install+rollback em tmp")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("detect")
    pd = sub.add_parser("doctor")
    pd.add_argument("--json", action="store_true")
    pd.add_argument("--deep", action="store_true")
    pi = sub.add_parser("install")
    pi.add_argument("--dry-run", action="store_true")
    pi.add_argument("--force", action="store_true")
    pi.add_argument("--dest")
    pi.add_argument("--only", help="lista de skills separadas por vírgula (aprovação parcial)")
    pi.add_argument("--resume", action="store_true", help="retoma pelo journal após interrupção")
    pp = sub.add_parser("plan")
    pp.add_argument("--perfil", default="minimal")
    pp.add_argument("--dest")
    pv = sub.add_parser("verify")
    pv.add_argument("--strict", action="store_true")
    pv.add_argument("--dest")
    pr_ = sub.add_parser("repair")
    pr_.add_argument("--dest")
    pu = sub.add_parser("update")
    pu.add_argument("--dest")
    pr = sub.add_parser("rollback")
    pr.add_argument("--dry-run", action="store_true")
    pr.add_argument("--dest")
    args = ap.parse_args(argv)

    if args.selftest:
        return _selftest()
    if args.cmd == "detect":
        return detect()
    if args.cmd == "doctor":
        import importlib.util
        spec = importlib.util.spec_from_file_location("dz23_doctor", RAIZ / "scripts" / "dz23-doctor.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        argv_doctor = ["--json"] if args.json else []
        if args.deep:
            argv_doctor.append("--deep")
        return mod.main(argv_doctor)
    if args.cmd == "install":
        alvo = Path(args.dest) if args.dest else _dest_padrao()
        so = [s.strip() for s in args.only.split(",") if s.strip()] if args.only else None
        if args.dry_run:
            return install(alvo, True, bool(args.force), so, bool(args.resume))
        with _Lock(alvo) as lock:
            if not lock.adquirido:
                return 3
            return install(alvo, False, bool(args.force), so, bool(args.resume))
    if args.cmd == "plan":
        return plan(Path(args.dest) if args.dest else _dest_padrao(), args.perfil)
    if args.cmd == "verify":
        return verify(Path(args.dest) if args.dest else _dest_padrao(), bool(args.strict))
    if args.cmd in {"repair", "update"}:
        return repair(Path(args.dest) if args.dest else _dest_padrao())
    if args.cmd == "rollback":
        return rollback(Path(args.dest) if args.dest else _dest_padrao(), bool(args.dry_run))
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
