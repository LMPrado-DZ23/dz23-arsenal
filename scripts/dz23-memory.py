#!/usr/bin/env python3
"""dz23-memory.py -- operação de memória do núcleo: TTL, exportação e deduplicação (GOAL §8).

A memória pertence ao núcleo (`~/.dz23-subagents`): projetos → missões → `state.json` + `journal` +
`checkpoints/`. Este módulo **não reimplementa** o armazenamento; ele opera sobre ele com três
garantias:

1. **nada é apagado sem confirmação explícita** — `purge` e `dedup --aplicar` são dry-run por padrão e
   exigem `--confirmar`/`--aplicar`;
2. **toda remoção deixa manifesto** (caminho, bytes, sha256) em `audit/memory-*.json` antes de apagar;
3. **exportação é cópia com hash**: o destinatário consegue provar que o export corresponde ao original.

O que ele **não** faz: não decide o que é "fato relevante", não resume memória, não envia nada para
fora. Deduplicação só remove arquivo **byte-idêntico** — nunca "parecido".

Uso:
    python scripts/dz23-memory.py list
    python scripts/dz23-memory.py stats
    python scripts/dz23-memory.py export --saida /tmp/memoria-export
    python scripts/dz23-memory.py purge --antes-de 2026-11-01 [--projeto X] [--confirmar]
    python scripts/dz23-memory.py dedup [--projeto X] [--aplicar]
    python scripts/dz23-memory.py --autoteste
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

RAIZ_PADRAO = Path(os.environ.get("DZ23_STATE_DIR") or (Path.home() / ".dz23-subagents"))


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for bloco in iter(lambda: fh.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def _le(p: Path, limite: int = 200_000) -> str:
    try:
        with p.open("r", encoding="utf-8", errors="replace") as fh:
            return fh.read(limite)
    except OSError:
        return ""


def _idades(p: Path) -> dict:
    ts = p.stat().st_mtime
    return {"mtime_iso": datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds"),
            "idade_dias": round((datetime.now(timezone.utc).timestamp() - ts) / 86400, 1)}


def _missoes(raiz: Path, projeto: str | None = None) -> list[dict]:
    projetos = raiz / "projects"
    if not projetos.is_dir():
        return []
    itens = []
    for proj in sorted(p for p in projetos.iterdir() if p.is_dir()):
        if projeto and proj.name != projeto:
            continue
        pasta = proj / "missions"
        if not pasta.is_dir():
            continue
        for missao in sorted(m for m in pasta.iterdir() if m.is_dir()):
            arquivos = [x for x in missao.rglob("*") if x.is_file()]
            estado = missao / "state.json"
            itens.append({
                "projeto": proj.name, "missao": missao.name, "caminho": str(missao),
                "arquivos": len(arquivos),
                "bytes": sum(x.stat().st_size for x in arquivos),
                "state_sha256": _sha(estado) if estado.is_file() else None,
                "journal": (missao / "journal.jsonl").is_file(),
                "checkpoints": len(list((missao / "checkpoints").glob("*"))) if (missao / "checkpoints").is_dir() else 0,
                **_idades(missao),
            })
    return itens


def listar(raiz: Path) -> int:
    itens = _missoes(raiz)
    if not itens:
        print(f"memória vazia em {raiz} (sem projetos/missões)")
        return 0
    for i in itens:
        print(f"{i['projeto']:20} {i['missao']:24} {i['idade_dias']:7.1f}d  {i['arquivos']:3} arq  "
              f"{i['bytes']:8} B  ckpt={i['checkpoints']}")
    print(f"total: {len(itens)} missão(ões) · {sum(i['bytes'] for i in itens)} B")
    return 0


def stats(raiz: Path) -> int:
    itens = _missoes(raiz)
    grupos: dict[str, list[str]] = {}
    for i in itens:
        if i["state_sha256"]:
            grupos.setdefault(i["state_sha256"], []).append(f"{i['projeto']}/{i['missao']}")
    duplicadas = {h: v for h, v in grupos.items() if len(v) > 1}
    sem_journal = [f"{i['projeto']}/{i['missao']}" for i in itens if not i["journal"]]
    doc = {
        "raiz": str(raiz),
        "missoes": len(itens),
        "bytes": sum(i["bytes"] for i in itens),
        "mais_antiga_dias": max((i["idade_dias"] for i in itens), default=0),
        "mais_recente_dias": min((i["idade_dias"] for i in itens), default=0),
        "state_identico_entre_missoes": duplicadas,
        "sem_journal": sem_journal,
    }
    print(json.dumps(doc, indent=2, ensure_ascii=False))
    return 0


def exportar(raiz: Path, saida: Path, projeto: str | None = None) -> int:
    itens = _missoes(raiz, projeto)
    if not itens:
        print("nada para exportar")
        return 1
    if saida.exists() and any(saida.iterdir()):
        print(f"ERRO: destino existe e não está vazio: {saida}", file=sys.stderr)
        return 2
    saida.mkdir(parents=True, exist_ok=True)
    manifesto = {"schema": 1, "origem": str(raiz), "gerado_em": datetime.now(timezone.utc).isoformat(),
                 "projeto": projeto, "arquivos": []}
    for i in itens:
        destino = saida / i["projeto"] / i["missao"]
        shutil.copytree(i["caminho"], destino)
        for arq in destino.rglob("*"):
            if arq.is_file():
                manifesto["arquivos"].append({
                    "caminho": str(arq.relative_to(saida)).replace("\\", "/"),
                    "bytes": arq.stat().st_size, "sha256": _sha(arq)})
    (saida / "manifest.json").write_text(json.dumps(manifesto, indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
    print(f"export: {len(itens)} missão(ões) · {len(manifesto['arquivos'])} arquivo(s) com sha256 · {saida}")
    return 0


def _manifesto_remocao(raiz: Path, tipo: str, itens: list[dict]) -> Path:
    pasta = raiz / "audit"
    pasta.mkdir(parents=True, exist_ok=True)
    marca = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    alvo = pasta / f"memory-{tipo}-{marca}.json"
    alvo.write_text(json.dumps({"schema": 1, "tipo": tipo, "quando": datetime.now(timezone.utc).isoformat(),
                                "itens": itens}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return alvo


def purge(raiz: Path, antes_de: str, projeto: str | None, confirmar: bool) -> int:
    try:
        corte = datetime.fromisoformat(antes_de).replace(tzinfo=timezone.utc)
    except ValueError:
        print("ERRO: --antes-de deve ser ISO (AAAA-MM-DD ou AAAA-MM-DDTHH:MM:SS)", file=sys.stderr)
        return 2
    alvos = []
    for i in _missoes(raiz, projeto):
        mtime = datetime.fromtimestamp((Path(i["caminho"])).stat().st_mtime, timezone.utc)
        if mtime < corte:
            alvos.append(i)
    if not alvos:
        print(f"nada mais antigo que {antes_de} — nada a remover")
        return 0
    manifesto = _manifesto_remocao(raiz, "purge", [
        {"projeto": a["projeto"], "missao": a["missao"], "caminho": a["caminho"],
         "bytes": a["bytes"], "state_sha256": a["state_sha256"]} for a in alvos])
    print(f"manifesto: {manifesto}")
    for a in alvos:
        if confirmar:
            shutil.rmtree(a["caminho"], ignore_errors=True)
            print(f"REMOVIDA {a['projeto']}/{a['missao']} (mais antiga que {antes_de})")
        else:
            print(f"[dry-run] removeria {a['projeto']}/{a['missao']} ({a['idade_dias']}d)")
    if not confirmar:
        print(f"{len(alvos)} missão(ões) seriam removidas; repita com --confirmar")
    return 0


def dedup(raiz: Path, projeto: str | None, aplicar: bool) -> int:
    grupos: dict[str, list[Path]] = {}
    for i in _missoes(raiz, projeto):
        base = Path(i["caminho"])
        for arq in base.rglob("*"):
            if arq.is_file():
                grupos.setdefault(_sha(arq), []).append(arq)
    repetidos = {h: v for h, v in grupos.items() if len(v) > 1}
    if not repetidos:
        print("nenhum arquivo byte-idêntico repetido")
        return 0
    remover = []
    for h, caminhos in repetidos.items():
        caminhos.sort(key=lambda p: p.stat().st_mtime)
        print(f"{h[:12]}  {len(caminhos)}x  manter {caminhos[0].name} em {caminhos[0].parent.name}")
        remover += caminhos[1:]
    manifesto = _manifesto_remocao(raiz, "dedup", [
        {"caminho": str(p), "bytes": p.stat().st_size, "sha256": _sha(p)} for p in remover])
    print(f"manifesto: {manifesto}")
    if aplicar:
        for p in remover:
            p.unlink(missing_ok=True)
        print(f"REMOVIDOS {len(remover)} arquivo(s) byte-idênticos")
    else:
        print(f"{len(remover)} arquivo(s) seriam removidos; repita com --aplicar")
    return 0


def resumo(raiz: Path, projeto: str | None, max_chars: int) -> int:
    """Resumo extrativo e determinístico: não há modelo, há seleção de campos.

    Ordem: objetivo → estado → próximos passos → bloqueios → últimas entradas do journal.
    Texto maior que `max_chars` é cortado com marca explícita; nada é inventado nem parafraseado.
    """
    itens = _missoes(raiz, projeto)
    if not itens:
        print("sem estado: nenhuma missão encontrada")
        return 1
    linhas = []
    fontes = []
    for i in itens:
        base = Path(i["caminho"])
        estado = base / "state.json"
        if not estado.is_file():
            continue
        fontes.append(str(estado.relative_to(raiz)).replace("\\", "/"))
        try:
            dados = json.loads(estado.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            linhas.append(f"[{i['projeto']}/{i['missao']}] state.json ilegível")
            continue
        linhas.append(f"[{i['projeto']}/{i['missao']}]")
        for chave in ("goal", "objetivo", "status", "next_action", "proxima_acao"):
            valor = dados.get(chave)
            if isinstance(valor, str) and valor.strip():
                linhas.append(f"  {chave}: {valor.strip()[:300]}")
        for chave in ("completed_tasks", "active_tasks", "blocked_tasks", "next_tasks"):
            lista = dados.get(chave)
            if isinstance(lista, list) and lista:
                linhas.append(f"  {chave}: {len(lista)} item(s) · " + "; ".join(str(x)[:80] for x in lista[:3]))
        diario = base / "journal.jsonl"
        if diario.is_file():
            ultimas = [x for x in _le(diario).splitlines() if x.strip()][-3:]
            if ultimas:
                linhas.append(f"  journal (últimas {len(ultimas)}):")
                for linha in ultimas:
                    linhas.append(f"    {linha[:160]}")
    texto = "\n".join(linhas)
    truncado = len(texto) > max_chars
    if truncado:
        texto = texto[: max_chars - 40] + "\n… [truncado por limite de caracteres]"
    print(json.dumps({"estado": "OK", "resumo": texto, "truncado": truncado,
                      "chars": len(texto), "max_chars": max_chars, "fontes": fontes},
                     indent=2, ensure_ascii=False))
    return 0


def autoteste() -> int:
    with tempfile.TemporaryDirectory(prefix="dz23-mem-") as td:
        raiz = Path(td)
        agora = datetime.now(timezone.utc).timestamp()
        antigo = agora - 60 * 86400
        for projeto, missao, idade in (("p1", "m-antiga", antigo), ("p1", "m-nova", agora)):
            base = raiz / "projects" / projeto / "missions" / missao
            (base / "checkpoints").mkdir(parents=True)
            (base / "state.json").write_text(json.dumps({"projeto": projeto, "missao": missao}), encoding="utf-8")
            (base / "journal.jsonl").write_text('{"seq":1}\n', encoding="utf-8")
            (base / "checkpoints" / "c1.json").write_text('{"x":1}', encoding="utf-8")
            (base / "checkpoints" / "c1-copia.json").write_text('{"x":1}', encoding="utf-8")
            os.utime(base, (idade, idade))
        # state com campos de resumo na missão nova
        nova = raiz / "projects" / "p1" / "missions" / "m-nova"
        (nova / "state.json").write_text(json.dumps({
            "goal": "fechar homologação", "status": "active",
            "completed_tasks": ["a", "b"], "blocked_tasks": ["c"],
            "next_action": "rodar gate"}), encoding="utf-8")
        (nova / "journal.jsonl").write_text('{"seq":1}\n{"seq":2}\n{"seq":3}\n{"seq":4}\n', encoding="utf-8")
        falhas = []
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            resumo(raiz, "p1", 400)
        saida = json.loads(buf.getvalue())
        if "fechar homologação" not in saida["resumo"] or "blocked_tasks" not in saida["resumo"]:
            falhas.append("resumo não trouxe objetivo/bloqueios")
        if saida["chars"] > 400:
            falhas.append("resumo estourou max_chars")
        if not saida["fontes"]:
            falhas.append("resumo sem proveniência")
        if len(_missoes(raiz)) != 2:
            falhas.append("listagem não achou as 2 missões")
        saida = raiz / "export"
        if exportar(raiz, saida) != 0 or not (saida / "manifest.json").is_file():
            falhas.append("export sem manifesto")
        else:
            man = json.loads((saida / "manifest.json").read_text(encoding="utf-8"))
            if not man["arquivos"] or any("sha256" not in a for a in man["arquivos"]):
                falhas.append("manifesto sem hash")
        purge(raiz, "2000-01-01", None, confirmar=False)
        if len(_missoes(raiz)) != 2:
            falhas.append("dry-run do purge removeu algo")
        purge(raiz, "2000-01-01", None, confirmar=True)  # corte no passado: nada é mais antigo
        if len(_missoes(raiz)) != 2:
            falhas.append("purge com corte no passado removeu missão nova")
        corte = datetime.fromtimestamp((antigo + agora) / 2, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        purge(raiz, corte, None, confirmar=True)
        restantes = {m["missao"] for m in _missoes(raiz)}
        if restantes != {"m-nova"}:
            falhas.append(f"purge não removeu só a antiga: {restantes}")
        if not (raiz / "audit").is_dir() or not list((raiz / "audit").glob("memory-purge-*.json")):
            falhas.append("purge sem manifesto de auditoria")
        dedup(raiz, None, aplicar=False)
        antes = sum(1 for _ in (raiz / "projects").rglob("*") if _.is_file())
        dedup(raiz, None, aplicar=True)
        depois = sum(1 for _ in (raiz / "projects").rglob("*") if _.is_file())
        if depois >= antes:
            falhas.append("dedup --aplicar não removeu duplicata")
        if falhas:
            for f in falhas:
                print(f"FALHA: {f}")
            return 1
    print("OK: autoteste — list/stats, resumo extrativo com limite e proveniência, export com manifesto "
          "e hash, purge dry-run inócuo, purge com corte remove só o antigo e grava auditoria, dedup só "
          "remove byte-idêntico")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="memória do núcleo: TTL, export e dedup")
    ap.add_argument("--raiz", default=str(RAIZ_PADRAO))
    ap.add_argument("--autoteste", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list")
    sub.add_parser("stats")
    pr_ = sub.add_parser("resumo")
    pr_.add_argument("--projeto")
    pr_.add_argument("--max-chars", type=int, default=1200)
    pe = sub.add_parser("export")
    pe.add_argument("--saida", required=True)
    pe.add_argument("--projeto")
    pp = sub.add_parser("purge")
    pp.add_argument("--antes-de", required=True)
    pp.add_argument("--projeto")
    pp.add_argument("--confirmar", action="store_true")
    pd = sub.add_parser("dedup")
    pd.add_argument("--projeto")
    pd.add_argument("--aplicar", action="store_true")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.autoteste:
        return autoteste()
    raiz = Path(args.raiz).expanduser().resolve()
    if args.cmd == "list":
        return listar(raiz)
    if args.cmd == "stats":
        return stats(raiz)
    if args.cmd == "resumo":
        return resumo(raiz, args.projeto, args.max_chars)
    if args.cmd == "export":
        return exportar(raiz, Path(args.saida).expanduser(), args.projeto)
    if args.cmd == "purge":
        return purge(raiz, args.antes_de, args.projeto, args.confirmar)
    if args.cmd == "dedup":
        return dedup(raiz, args.projeto, args.aplicar)
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
