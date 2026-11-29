#!/usr/bin/env python3
"""proposta-aprendizado.py -- melhoria versionada com eval antes/depois e rollback (C7).

O §17 pede: feedback registrado, padrões aprovados, propostas **versionadas**, evals antes/depois,
rollback e revisão humana para mudança de política. E proíbe autoalteração irrestrita.

Aqui a proposta é um documento com número, e o validador recusa o que não pode ser auditado:
sem `antes` e `depois` medidos não há prova de ganho; sem `rollback` não há como desfazer; sem
`aprovado_por` não houve revisão humana.

`--aplicar` só troca o conteúdo quando a proposta passa na validação, e grava o hash do estado
anterior para o rollback. `--reverter` restaura exatamente aquele hash — se o arquivo mudou desde a
aplicação, recusa, porque rollback cego sobrescreve trabalho de outra pessoa.

Uso:
    python scripts/proposta-aprendizado.py --validar proposta.json
    python scripts/proposta-aprendizado.py --aplicar proposta.json --alvo regras.md
    python scripts/proposta-aprendizado.py --reverter trilha.json --alvo regras.md
    python scripts/proposta-aprendizado.py --autoteste
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAMPOS = ("id", "versao", "motivo", "antes", "depois", "rollback", "aprovado_por", "referencia")


def _hash(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def valida(proposta: dict) -> list[str]:
    erros = []
    for campo in CAMPOS:
        valor = proposta.get(campo)
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            erros.append(f"campo obrigatório ausente: {campo}")
    for campo in ("antes", "depois"):
        nota = proposta.get(campo)
        if nota is None:
            continue
        if not isinstance(nota, (int, float)) or not 0 <= nota <= 100:
            erros.append(f"{campo}: precisa ser nota 0-100")
    antes, depois = proposta.get("antes"), proposta.get("depois")
    if isinstance(antes, (int, float)) and isinstance(depois, (int, float)) and depois < antes:
        erros.append(f"depois ({depois}) menor que antes ({antes}): proposta piora o resultado")
    if proposta.get("rollback") and not any(str(proposta["rollback"]).lower().startswith(p) for p in ("git ", "python scripts/", "--reverter")):
        erros.append("rollback precisa ser comando verificável (git ... / python scripts/... / --reverter)")
    return erros


def aplica(proposta: dict, alvo: Path, trilha: Path) -> dict:
    erros = valida(proposta)
    if erros:
        raise SystemExit("FALHA: proposta inválida — " + "; ".join(erros))
    anterior = alvo.read_text(encoding="utf-8") if alvo.is_file() else ""
    registro = {
        "id": proposta["id"],
        "versao": proposta["versao"],
        "aplicado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "alvo": str(alvo),
        "sha256_antes": _hash(anterior),
        "conteudo_antes": anterior,
        "sha256_depois": _hash(proposta["conteudo"]),
        "aprovado_por": proposta["aprovado_por"],
        "antes": proposta["antes"],
        "depois": proposta["depois"],
        "rollback": proposta["rollback"],
    }
    alvo.write_text(proposta["conteudo"], encoding="utf-8")
    trilha.write_text(json.dumps(registro, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return registro


def reverte(trilha: Path, alvo: Path, original: str | None = None) -> dict:
    registro = json.loads(trilha.read_text(encoding="utf-8"))
    atual = _hash(alvo.read_text(encoding="utf-8")) if alvo.is_file() else _hash("")
    if atual != registro["sha256_depois"]:
        raise SystemExit("FALHA: alvo mudou desde a aplicação — rollback cego sobrescreveria trabalho alheio")
    # O conteúdo original vem da trilha. Antes, o CLI passava o conteúdo ATUAL como "original", e o
    # rollback reescrevia o estado aplicado — defeito só visível ao executar de verdade.
    fonte = original if original is not None else registro.get("conteudo_antes")
    if fonte is None:
        raise SystemExit("FALHA: trilha sem conteúdo original; não há rollback seguro")
    if original is not None and _hash(original) != registro["sha256_antes"]:
        raise SystemExit("FALHA: conteúdo de rollback não confere com o hash registrado")
    alvo.write_text(fonte, encoding="utf-8")
    if _hash(fonte) != registro["sha256_antes"]:
        raise SystemExit("FALHA: rollback não reproduziu o estado anterior")
    return {"revertido": True, "id": registro["id"], "versao": registro["versao"],
            "sha256_restaurado": registro["sha256_antes"]}


def autoteste() -> int:
    base = {"id": "LRN-001", "versao": "1", "motivo": "reduzir falso positivo",
            "antes": 72, "depois": 84, "rollback": "git revert HEAD", "aprovado_por": "proprietário",
            "referencia": "T7.1", "conteudo": "regra nova\n"}
    if valida(base):
        print(f"FALHA: proposta válida reprovada: {valida(base)}")
        return 1
    if not valida({**base, "rollback": ""}):
        print("FALHA: proposta sem rollback passou")
        return 1
    if not valida({**base, "depois": 60}):
        print("FALHA: proposta que piora o resultado passou")
        return 1
    if not valida({**base, "aprovado_por": ""}):
        print("FALHA: proposta sem revisão humana passou")
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        alvo = Path(tmp) / "regras.md"
        trilha = Path(tmp) / "trilha.json"
        alvo.write_text("regra antiga\n", encoding="utf-8")
        original = alvo.read_text(encoding="utf-8")
        aplica(base, alvo, trilha)
        if alvo.read_text(encoding="utf-8") != base["conteudo"]:
            print("FALHA: aplicação não trocou o conteúdo")
            return 1
        r = reverte(trilha, alvo, original)
        if alvo.read_text(encoding="utf-8") != original or not r["revertido"]:
            print("FALHA: rollback não restaurou o estado anterior")
            return 1
        # rollback com alvo alterado depois da aplicação tem de recusar
        aplica(base, alvo, trilha)
        alvo.write_text("mexido por outra pessoa\n", encoding="utf-8")
        try:
            reverte(trilha, alvo, original)
            print("FALHA: rollback cego sobrescreveu alteração posterior")
            return 1
        except SystemExit:
            pass
    print("OK: autoteste — válida passa; sem rollback/piora/sem aprovação reprovam; aplica e reverte; rollback cego recusa")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="proposta de aprendizado versionada com rollback")
    ap.add_argument("--validar")
    ap.add_argument("--aplicar")
    ap.add_argument("--reverter")
    ap.add_argument("--alvo")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    if args.validar:
        erros = valida(json.loads(Path(args.validar).read_text(encoding="utf-8")))
        print("OK: proposta válida" if not erros else "FALHA: " + "; ".join(erros))
        return 0 if not erros else 1

    if args.aplicar and args.alvo:
        proposta = json.loads(Path(args.aplicar).read_text(encoding="utf-8"))
        trilha = Path("docs/evidencias") / f"aprendizado-{proposta['id']}-{proposta['versao']}.json"
        trilha.parent.mkdir(parents=True, exist_ok=True)
        registro = aplica(proposta, Path(args.alvo), trilha)
        print(f"aplicado: {registro['id']} v{registro['versao']} · trilha em {trilha}")
        return 0

    if args.reverter and args.alvo:
        print(json.dumps(reverte(Path(args.reverter), Path(args.alvo)), ensure_ascii=False))
        return 0

    print("FALHA: use --validar, --aplicar+--alvo, --reverter+--alvo ou --autoteste")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
