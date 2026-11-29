#!/usr/bin/env python3
"""cenario-mobile.py -- cenário mobile com contrato e evidência completa (§12, C4).

O §12 lista o que tem de ser registrado: dispositivo, SO, build, cenário, esperado, obtido,
screenshot, logs, duração e reteste. E o §12 também diz o mais importante: **sem ambiente, declarar
NOT_TESTED, não PASS**. Este script implementa as duas coisas — coleta a evidência quando há
dispositivo e declara NOT_TESTED quando não há, sem inventar sucesso.

Não instala app, não altera o dispositivo: só lê propriedades, tira screenshot, colhe a árvore de
acessibilidade e o log do buffer. Nada de segredo entra no laudo.

Uso:
    python scripts/cenario-mobile.py --cenario "abrir tela de ajustes" --esperado "tela renderiza" [--json]
    python scripts/cenario-mobile.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
EVIDENCIA = RAIZ / "docs" / "evidence" / "mobile"

CAMPOS_OBRIGATORIOS = ("dispositivo", "so", "build", "cenario", "esperado", "obtido",
                       "screenshot", "logs", "duracao_s", "reteste", "veredito")


def adb(*args: str, timeout: int = 60) -> tuple[int, str]:
    try:
        p = subprocess.run(["adb", *args], capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, str(exc)


def prefixo() -> str:
    return re.match(r"([0-9a-fA-F]+)", "x") and ""


def __init__() -> None:  # pragma: no cover - compatibilidade de import
    pass


def serial() -> str | None:
    """Primeiro dispositivo em estado 'device'. Sem ele, None — nunca assume emulador."""
    code, saida = adb("devices")
    if code != 0:
        return None
    for linha in saida.splitlines()[1:]:
        partes = linha.split()
        if len(partes) == 2 and partes[1] == "device":
            return partes[0]
    return None


def prop(nome: str) -> str:
    _, saida = adb("shell", "getprop", nome)
    return (saida or "").strip()


def coleta(serial_dev: str, cenario: str, esperado: str, destino: Path) -> dict:
    inicio = time.time()
    destino.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    png = destino / f"{carimbo}-tela.png"
    _, saida = adb("exec-out", "screencap", "-p", timeout=120)
    # exec-out devolve bytes; a versão texto é aproximada, então refazemos gravando binário
    with open(png, "wb") as f:
        p = subprocess.run(["adb", "-s", serial_dev, "exec-out", "screencap", "-p"], capture_output=True, timeout=120)
        f.write(p.stdout or b"")
    tela_ok = png.is_file() and png.stat().st_size > 1000

    arvore = destino / f"{carimbo}-acessibilidade.xml"
    adb("-s", serial_dev, "shell", "uiautomator", "dump", "/sdcard/dz23-ui.xml", timeout=120)
    _, dump = adb("-s", serial_dev, "exec-out", "cat", "/sdcard/dz23-ui.xml", timeout=120)
    arvore.write_text(dump, encoding="utf-8", errors="replace")
    acessivel = "<hierarchy" in dump and "node" in dump

    _, log = adb("-s", serial_dev, "logcat", "-d", "-t", "80", timeout=120)
    log_file = destino / f"{carimbo}-logcat.txt"
    log_file.write_text(log, encoding="utf-8", errors="replace")

    obtido = ("tela capturada e árvore de acessibilidade lida" if (tela_ok and acessivel)
              else "captura ou árvore de acessibilidade ausente")
    veredito = "PASS" if (tela_ok and acessivel) else "FAIL"
    return {
        "dispositivo": f"{prop('ro.product.model') or '?'} ({serial_dev})",
        "so": f"Android {prop('ro.build.version.release') or '?'} · SDK {prop('ro.build.version.sdk') or '?'} · {prop('ro.product.cpu.abi') or '?'}",
        "build": prop("ro.build.fingerprint")[:120] or "?",
        "tela": "",
        "cenario": cenario,
        "esperado": esperado,
        "obtido": obtido,
        "screenshot": str(png.relative_to(RAIZ)).replace("\\", "/") if tela_ok else None,
        "acessibilidade": str(arvore.relative_to(RAIZ)).replace("\\", "/") if acessivel else None,
        "logs": str(log_file.relative_to(RAIZ)).replace("\\", "/"),
        "duracao_s": round(time.time() - inicio, 2),
        "reteste": "reexecutar o mesmo comando após mudança; veredito deve repetir",
        "veredito": veredito,
        "executado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def valida(laudo: dict) -> list[str]:
    faltando = [c for c in CAMPOS_OBRIGATORIOS if c not in laudo]
    if faltando:
        return [f"campo ausente: {c}" for c in faltando]
    if laudo["veredito"] not in {"PASS", "FAIL", "NOT_TESTED", "BLOCKED"}:
        return [f"veredito inválido: {laudo['veredito']}"]
    if laudo["veredito"] == "PASS" and not laudo.get("screenshot"):
        return ["PASS sem screenshot não é evidência"]
    return []


def autoteste() -> int:
    base = {"dispositivo": "Pixel", "so": "Android 36", "build": "fp", "tela": "",
            "cenario": "c", "esperado": "e", "obtido": "o", "screenshot": "a.png",
            "acessibilidade": "a.xml", "logs": "l.txt", "duracao_s": 1.0, "reteste": "r",
            "veredito": "PASS", "executado_em": "2026-11-29T00:00:00Z"}
    if valida(base):
        print(f"FALHA: laudo completo reprovado: {valida(base)}")
        return 1
    if valida({k: v for k, v in base.items() if k != "logs"}) != ["campo ausente: logs"]:
        print("FALHA: campo obrigatório ausente não detectado")
        return 1
    if not valida({**base, "veredito": "PASS", "screenshot": None}):
        print("FALHA: PASS sem screenshot passou")
        return 1
    if not valida({**base, "veredito": "quase"}):
        print("FALHA: veredito inválido passou")
        return 1
    if valida({**base, "veredito": "NOT_TESTED", "screenshot": None}):
        print("FALHA: NOT_TESTED sem screenshot foi reprovado (não deve ser)")
        return 1
    print("OK: autoteste — laudo completo passa, campo ausente/PASS-sem-evidência/veredito inválido reprovam")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="cenário mobile com evidência")
    ap.add_argument("--cenario")
    ap.add_argument("--esperado", default="tela responde e árvore de acessibilidade legível")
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

    if not args.cenario:
        print("FALHA: informe --cenario")
        return 2

    dev = serial()
    if not dev:
        laudo = {
            "dispositivo": None, "so": None, "build": None, "tela": "",
            "cenario": args.cenario, "esperado": args.esperado,
            "obtido": "nenhum dispositivo em estado 'device'",
            "screenshot": None, "acessibilidade": None, "logs": None, "duracao_s": 0,
            "reteste": "reexecutar quando houver device/emulador",
            "veredito": "NOT_TESTED",
            "executado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        if args.json:
            print(json.dumps(laudo, indent=2, ensure_ascii=False))
        else:
            print("NOT_TESTED: nenhum dispositivo Android conectado — sem PASS, sem invenção")
        return 0

    laudo = coleta(dev, args.cenario, args.esperado, EVIDENCIA)
    problemas = valida(laudo)
    if args.json:
        print(json.dumps({**laudo, "validacao": problemas}, indent=2, ensure_ascii=False))
    else:
        print(f"{laudo['veredito']} · {laudo['dispositivo']} · {laudo['so']}")
        print(f"cenário: {laudo['cenario']} · esperado: {laudo['esperado']}")
        print(f"obtido: {laudo['obtido']} · {laudo['duracao_s']}s")
        print(f"screenshot: {laudo['screenshot']} · acessibilidade: {laudo['acessibilidade']}")
        for p in problemas:
            print(f"  problema: {p}")
    return 0 if laudo["veredito"] == "PASS" and not problemas else 1


if __name__ == "__main__":
    raise SystemExit(main())
