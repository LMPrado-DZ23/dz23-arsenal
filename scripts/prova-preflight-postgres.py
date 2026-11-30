#!/usr/bin/env python3
"""prova-preflight-postgres.py — prova o `pg_preflight` contra um Postgres real e descartável.

Por que existe: o gate é offline e não pode subir container. Isso deixava a skill de preflight provada
só por julgamento de eval. Este script fecha a lacuna com **execução real**: sobe um Postgres isolado
(porta própria, nome próprio, sem tocar em container alheio), cria um schema com os defeitos que a skill
promete detectar, roda o preflight, corrige e roda de novo. O resultado é um JSON com antes/depois.

O que ele prova: o verificador **detecta** os defeitos (FAIL) e **volta a verde** depois da correção
(9 PASS + 1 MANUAL). O MANUAL é o backup/restore, que catálogo nenhum responde — e a skill declara isso
em vez de fingir PASS.

Uso:
    python scripts/prova-preflight-postgres.py [--json] [--manter]

Sem --manter, o container é removido no fim (inclusive em falha).
Requer Docker. Não publica porta fora de 127.0.0.1 e usa porta livre escolhida em runtime.
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PREFLIGHT = RAIZ / "skills" / "dz23-postgres-prod-preflight" / "scripts" / "pg_preflight.py"
NOME = "dz23-prova-preflight-pg"
DB = "dz23"
SENHA = "dz23test"

SCHEMA_RUIM = """
CREATE TABLE titular (id serial primary key, cpf text, email text, tenant_id text not null,
                      internal_notes text, senha_hash text);
CREATE TABLE pedido (id serial primary key, tenant_id text not null, total_cents bigint,
                     balance_cents bigint, legacy_notes text);
CREATE TABLE bonus (id serial primary key, tenant_id text not null, valor float);
ALTER TABLE titular ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_titular ON titular
  USING (tenant_id = current_setting('app.tenant', true));
"""

SCHEMA_BOM = """
ALTER TABLE titular FORCE ROW LEVEL SECURITY;
ALTER TABLE pedido ENABLE ROW LEVEL SECURITY;
ALTER TABLE pedido FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_pedido ON pedido
  USING (tenant_id = current_setting('app.tenant', true));
ALTER TABLE bonus ENABLE ROW LEVEL SECURITY;
ALTER TABLE bonus FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_bonus ON bonus
  USING (tenant_id = current_setting('app.tenant', true));
CREATE TABLE audit_log (id bigserial primary key, actor text, tenant_id text, action text,
                        resource text, ts timestamptz default now(), request_id text);
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log FORCE ROW LEVEL SECURITY;
REVOKE ALL ON audit_log FROM PUBLIC;
"""


def _docker(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=300, check=check)


def _porta_livre() -> int:
    import socket

    for _ in range(40):
        porta = random.randint(55500, 55900)
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", porta)) != 0:
                return porta
    raise SystemExit("não achei porta livre")


def _espera_pronto(limite_s: int = 60) -> bool:
    fim = time.time() + limite_s
    while time.time() < fim:
        r = _docker("exec", NOME, "pg_isready", "-U", "postgres", "-d", DB, check=False)
        if r.returncode == 0:
            return True
        time.sleep(2)
    return False


def _psql(sql: str) -> subprocess.CompletedProcess:
    arquivo = RAIZ / ".prova-preflight.sql"
    arquivo.write_text(sql, encoding="utf-8")
    try:
        _docker("cp", str(arquivo), f"{NOME}:/tmp/prova.sql")
        return _docker("exec", NOME, "psql", "-U", "postgres", "-d", DB, "-v", "ON_ERROR_STOP=1",
                       "-f", "/tmp/prova.sql", check=False)
    finally:
        arquivo.unlink(missing_ok=True)


def _roda_preflight() -> tuple[int, list[dict]]:
    r = subprocess.run([sys.executable, str(PREFLIGHT), "--docker", NOME, "--dbname", DB,
                        "--user", "postgres", "--json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    try:
        gates = json.loads(r.stdout)
    except json.JSONDecodeError:
        gates = []
    return r.returncode, gates


def _resumo(gates: list[dict]) -> dict:
    from collections import Counter

    contagem = Counter(g["estado"] for g in gates)
    return {
        "gates": len(gates),
        "pass": contagem.get("PASS", 0),
        "fail": contagem.get("FAIL", 0),
        "manual": contagem.get("MANUAL", 0),
        "falhas": [{"gate": g["gate"], "titulo": g["titulo"], "infratores": g["infratores"]}
                    for g in gates if g["estado"] == "FAIL"],
        "manuais": [{"gate": g["gate"], "titulo": g["titulo"]}
                     for g in gates if g["estado"] == "MANUAL"],
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="prova o preflight contra Postgres real e descartável")
    p.add_argument("--json", action="store_true")
    p.add_argument("--manter", action="store_true", help="não remove o container no fim")
    args = p.parse_args(argv)

    if not shutil.which("docker"):
        print("INVALID docker não está no PATH; esta prova exige Docker", file=sys.stderr)
        return 2
    if _docker("ps", "-a", "--filter", f"name=^{NOME}$", "--format", "{{.Names}}",
               check=False).stdout.strip():
        _docker("rm", "-f", NOME, check=False)

    porta = _porta_livre()
    saida: dict = {"container": NOME, "porta_local": porta, "imagem": "postgres:16-alpine"}
    try:
        _docker("run", "-d", "--name", NOME, "-e", f"POSTGRES_PASSWORD={SENHA}",
                "-e", f"POSTGRES_DB={DB}", "-p", f"127.0.0.1:{porta}:5432", "postgres:16-alpine")
        if not _espera_pronto():
            saida["erro"] = "container não ficou pronto"
            print(json.dumps(saida, indent=2, ensure_ascii=False) if args.json else saida["erro"])
            return 1

        if _psql(SCHEMA_RUIM).returncode != 0:
            saida["erro"] = "falha ao criar o schema com defeitos"
            print(json.dumps(saida, indent=2, ensure_ascii=False) if args.json else saida["erro"])
            return 1
        codigo_antes, gates_antes = _roda_preflight()
        saida["antes"] = {"exit": codigo_antes, **_resumo(gates_antes)}

        if _psql(SCHEMA_BOM).returncode != 0:
            saida["erro"] = "falha ao aplicar a correção"
            print(json.dumps(saida, indent=2, ensure_ascii=False) if args.json else saida["erro"])
            return 1
        codigo_depois, gates_depois = _roda_preflight()
        saida["depois"] = {"exit": codigo_depois, **_resumo(gates_depois)}

        ok = (saida["antes"]["fail"] >= 1 and saida["depois"]["fail"] == 0
              and saida["depois"]["manual"] >= 1)
        saida["veredito"] = "PASS" if ok else "FALHOU"
        if args.json:
            print(json.dumps(saida, indent=2, ensure_ascii=False))
        else:
            print(f"antes : exit={codigo_antes} PASS={saida['antes']['pass']} "
                  f"FAIL={saida['antes']['fail']} MANUAL={saida['antes']['manual']}")
            for f in saida["antes"]["falhas"]:
                print(f"  FAIL {f['gate']} {f['titulo']} (infratores={f['infratores']})")
            print(f"depois: exit={codigo_depois} PASS={saida['depois']['pass']} "
                  f"FAIL={saida['depois']['fail']} MANUAL={saida['depois']['manual']}")
            print(f"veredito: {saida['veredito']}")
        return 0 if ok else 1
    finally:
        if not args.manter:
            _docker("rm", "-f", NOME, check=False)


if __name__ == "__main__":
    sys.exit(main())
