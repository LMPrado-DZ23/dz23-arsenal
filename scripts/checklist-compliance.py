#!/usr/bin/env python3
"""checklist-compliance.py -- gates de publicação mobile com casos positivos e negativos (C7).

O §17 pede: manifestos, permissões, privacidade, coleta de dados, dependências, assinatura e checklist
de publicação — e manda consultar regra oficial atual quando necessário, **sem prometer aprovação de
loja**. Este script não promete aprovação: ele reprova o que é objetivamente reprovável e diz o que
consultar.

Regras (mínimo objetivo, não opinião de loja):
  CMP-01 targetSdkVersion >= 35            CMP-05 assinatura v2 ou superior
  CMP-02 privacy policy em https           CMP-06 exclusão de conta quando há login
  CMP-03 cada permissão perigosa com finalidade declarada
  CMP-04 cada dado coletado declarado no data safety
  CMP-07 rastreamento declarado quando há SDK de anúncio

Uso:
    python scripts/checklist-compliance.py --descritor app.json [--json]
    python scripts/checklist-compliance.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PERIGOSAS = {
    "android.permission.CAMERA", "android.permission.RECORD_AUDIO",
    "android.permission.ACCESS_FINE_LOCATION", "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.READ_CONTACTS", "android.permission.READ_SMS",
    "android.permission.READ_EXTERNAL_STORAGE", "android.permission.READ_PHONE_STATE",
    "android.permission.POST_NOTIFICATIONS",
}
SDK_MINIMO = 35


def _lista(descritor: dict, campo: str) -> list:
    valor = descritor.get(campo)
    return valor if isinstance(valor, list) else []


def audita(d: dict) -> dict:
    checks = []

    def add(regra, ok, detalhe, obrigatorio=True):
        checks.append({"regra": regra, "ok": bool(ok), "detalhe": detalhe, "obrigatorio": obrigatorio})

    sdk = d.get("target_sdk")
    add("CMP-01", isinstance(sdk, int) and sdk >= SDK_MINIMO,
        f"targetSdkVersion={sdk} (mínimo {SDK_MINIMO})")

    url = str(d.get("privacy_policy") or "")
    add("CMP-02", url.startswith("https://"), f"privacy policy: {url or '(ausente)'}")

    declaradas = {p.get("nome"): p.get("finalidade") for p in _lista(d, "permissoes") if isinstance(p, dict)}
    faltando = [p for p in PERIGOSAS if p in declaradas and not declaradas[p]]
    ausentes = [p for p in PERIGOSAS if p not in declaradas and p in _lista(d, "permissoes_em_uso")]
    add("CMP-03", not faltando and not ausentes,
        f"sem finalidade: {faltando or 'nenhuma'} · em uso sem declaração: {ausentes or 'nenhuma'}")

    coletados = set(_lista(d, "dados_coletados"))
    declarados_ds = set(_lista(d, "data_safety"))
    add("CMP-04", coletados <= declarados_ds,
        f"coletados fora do data safety: {sorted(coletados - declarados_ds) or 'nenhum'}")

    assinatura = _lista(d, "assinatura")
    add("CMP-05", any(v in assinatura for v in ("v2", "v3")), f"esquemas de assinatura: {assinatura or 'nenhum'}")

    if d.get("tem_login"):
        add("CMP-06", bool(d.get("exclusao_de_conta")), "login presente exige caminho de exclusão de conta")
    else:
        add("CMP-06", True, "sem login declarado: exigência não se aplica", obrigatorio=False)

    if _lista(d, "sdk_anuncio"):
        add("CMP-07", bool(d.get("rastreamento_declarado")), "SDK de anúncio exige declaração de rastreamento")
    else:
        add("CMP-07", True, "sem SDK de anúncio: exigência não se aplica", obrigatorio=False)

    falhas = [c for c in checks if not c["ok"] and c["obrigatorio"]]
    return {"checks": checks, "falhas": falhas, "veredito": "PASS" if not falhas else "FAIL",
            "nota": "checklist objetivo; não garante aprovação de loja — consulte as regras oficiais vigentes"}


BOA = {
    "package": "com.example.app", "target_sdk": 35, "privacy_policy": "https://example.com/privacidade",
    "permissoes": [{"nome": "android.permission.CAMERA", "finalidade": "ler QR code da nota"}],
    "permissoes_em_uso": ["android.permission.CAMERA"],
    "dados_coletados": ["email", "foto"], "data_safety": ["email", "foto"],
    "assinatura": ["v2", "v3"], "tem_login": True, "exclusao_de_conta": "Configurações > Conta > Excluir",
    "sdk_anuncio": [], "rastreamento_declarado": False,
}

RUIM = {
    "package": "com.example.app", "target_sdk": 33, "privacy_policy": "http://example.com/p",
    "permissoes": [{"nome": "android.permission.READ_CONTACTS", "finalidade": ""}],
    "permissoes_em_uso": ["android.permission.READ_CONTACTS", "android.permission.CAMERA"],
    "dados_coletados": ["email", "localizacao"], "data_safety": ["email"],
    "assinatura": ["v1"], "tem_login": True, "exclusao_de_conta": "",
    "sdk_anuncio": ["admob"], "rastreamento_declarado": False,
}


def autoteste() -> int:
    bom = audita(BOA)
    if bom["veredito"] != "PASS":
        print(f"FALHA: descritor bom reprovado: {[c['regra'] for c in bom['falhas']]}")
        return 1
    ruim = audita(RUIM)
    regras = {c["regra"] for c in ruim["falhas"]}
    esperadas = {"CMP-01", "CMP-02", "CMP-03", "CMP-04", "CMP-05", "CMP-06", "CMP-07"}
    if ruim["veredito"] != "FAIL" or not esperadas <= regras:
        print(f"FALHA: descritor ruim não reprovou tudo: faltou {sorted(esperadas - regras)}")
        return 1
    # se não há login nem anúncio, as exigências condicionais não viram falha
    sem_login = audita({**BOA, "tem_login": False, "exclusao_de_conta": ""})
    if sem_login["veredito"] != "PASS":
        print("FALHA: exigência condicional virou falha sem o gatilho")
        return 1
    print(f"OK: autoteste — bom passa, ruim reprova em {len(regras)} regras, condicional não pune sem gatilho")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="checklist de compliance mobile")
    ap.add_argument("--descritor")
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
    if not args.descritor:
        print("FALHA: informe --descritor (ou use --autoteste)")
        return 2

    d = json.loads(Path(args.descritor).read_text(encoding="utf-8"))
    r = audita(d)
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        for c in r["checks"]:
            print(f"{'OK ' if c['ok'] else 'NAO'} {c['regra']} — {c['detalhe']}")
        print(f"{r['veredito']} · {len(r['falhas'])} falha(s) obrigatória(s)")
        print(r["nota"])
    return 0 if r["veredito"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
