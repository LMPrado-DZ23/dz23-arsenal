#!/usr/bin/env python3
"""conector-autorizado.py -- conector com allowlist explícita de origem (T5.3, §13).

O extrator de fixture falava só com 127.0.0.1, o que é correto mas não é allowlist: se alguém
apontasse a origem para fora, nada recusaria. Aqui a origem é **declarada antes**, com finalidade,
autor e prazo, e o conector recusa tudo o que não está na lista.

Decisões que o código toma, não o operador no calor do momento:
- só http/https; qualquer outro esquema é recusado antes de abrir socket;
- comparação por esquema+host+porta exata, sem curinga e sem sufixo implícito;
- entrada expirada não vale;
- **redirect para origem não declarada é recusado** — seguir redirect é como allowlist vira sugestão;
- tamanho máximo de resposta, para não transformar conector em vetor de memória.

Uso:
    python scripts/conector-autorizado.py --url http://127.0.0.1:PORTA/x --registro docs/conectores.json
    python scripts/conector-autorizado.py --check
    python scripts/conector-autorizado.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = RAIZ / "docs" / "conectores.json"
LIMITE_BYTES = 2 * 1024 * 1024


class Recusado(Exception):
    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


def origem_de(url: str) -> tuple[str, str, int]:
    partes = urllib.parse.urlsplit(url)
    if partes.scheme not in {"http", "https"}:
        raise Recusado(f"esquema não permitido: {partes.scheme or '(vazio)'}")
    if not partes.hostname:
        raise Recusado("url sem host")
    porta = partes.port or (443 if partes.scheme == "https" else 80)
    return partes.scheme, partes.hostname.lower(), porta


def carrega(registro: Path) -> dict:
    if not registro.is_file():
        raise Recusado(f"registro ausente: {registro}")
    doc = json.loads(registro.read_text(encoding="utf-8"))
    if not isinstance(doc.get("conectores"), list) or not doc["conectores"]:
        raise Recusado("registro sem conectores")
    return doc


def permite(doc: dict, url: str, agora: datetime | None = None) -> dict:
    agora = agora or datetime.now(timezone.utc)
    esquema, host, porta = origem_de(url)
    for c in doc["conectores"]:
        try:
            c_esquema, c_host, c_porta = origem_de(c.get("origem", ""))
        except Recusado:
            continue
        if (c_esquema, c_host, c_porta) != (esquema, host, porta):
            continue
        expira = c.get("expira_em")
        if expira:
            try:
                if datetime.fromisoformat(expira.replace("Z", "+00:00")) < agora:
                    raise Recusado(f"autorização expirada em {expira}")
            except ValueError:
                raise Recusado("expira_em inválido no registro")
        if not (c.get("autorizado_por") and c.get("referencia")):
            raise Recusado("conector sem autor ou referência")
        return {"conector": c.get("id"), "origem": c.get("origem"), "finalidade": c.get("finalidade"), "autorizado_por": c.get("autorizado_por")}
    raise Recusado(f"origem não declarada: {esquema}://{host}:{porta}")


class SemRedirect(urllib.request.HTTPRedirectHandler):
    """Redirect é tratado no laço do chamador; aqui ele não segue sozinho."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


def busca(doc: dict, url: str) -> dict:
    autorizacao = permite(doc, url)
    abertura = urllib.request.build_opener(SemRedirect)
    atual = url
    for _ in range(3):
        req = urllib.request.Request(atual, headers={"User-Agent": "dz23-conector-autorizado"})
        try:
            with abertura.open(req, timeout=10) as r:  # noqa: S310 - allowlist já validou a origem
                corpo = r.read(LIMITE_BYTES + 1)
                if len(corpo) > LIMITE_BYTES:
                    raise Recusado(f"resposta acima de {LIMITE_BYTES} bytes")
                return {"url_final": atual, "bytes": len(corpo), "autorizacao": autorizacao,
                        "proveniencia": {"coletado_em": datetime.now(timezone.utc).isoformat(timespec="seconds")}}
        except urllib.error.HTTPError as exc:
            if exc.code in {301, 302, 303, 307, 308}:
                destino = exc.headers.get("Location", "")
                permite(doc, urllib.parse.urljoin(atual, destino))  # recusa se fora da lista
                atual = urllib.parse.urljoin(atual, destino)
                continue
            raise Recusado(f"http {exc.code}")
    raise Recusado("redirects demais")


def autoteste() -> int:
    pagina = b"<html><body>conector autorizado</body></html>"

    class H(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            if self.path == "/redir":
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{self.server.outra_porta}/x")
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(pagina)))
            self.end_headers()
            self.wfile.write(pagina)

        def log_message(self, *_a):
            pass

    a = ThreadingHTTPServer(("127.0.0.1", 0), H)
    b = ThreadingHTTPServer(("127.0.0.1", 0), H)
    a.outra_porta = b.server_address[1]
    for srv in (a, b):
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        doc = {"conectores": [{
            "id": "fixture-local", "origem": f"http://127.0.0.1:{a.server_address[1]}",
            "finalidade": "fixture de teste", "autorizado_por": "teste", "referencia": "T5.3",
            "expira_em": "2030-01-01T00:00:00Z",
        }]}
        ok = busca(doc, f"http://127.0.0.1:{a.server_address[1]}/x")
        if ok["bytes"] != len(pagina):
            print("FALHA: origem autorizada não foi lida")
            return 1
        try:
            busca(doc, f"http://127.0.0.1:{b.server_address[1]}/x")
            print("FALHA: origem NÃO declarada foi aceita")
            return 1
        except Recusado as exc:
            if "não declarada" not in exc.motivo:
                print(f"FALHA: motivo errado para origem não declarada: {exc.motivo}")
                return 1
        try:
            busca(doc, f"http://127.0.0.1:{a.server_address[1]}/redir")
            print("FALHA: redirect para origem não declarada foi seguido")
            return 1
        except Recusado:
            pass
        expirado = {"conectores": [{**doc["conectores"][0], "expira_em": "2000-01-01T00:00:00Z"}]}
        try:
            permite(expirado, doc["conectores"][0]["origem"] + "/x")
            print("FALHA: autorização expirada foi aceita")
            return 1
        except Recusado as exc:
            if "expirada" not in exc.motivo:
                print(f"FALHA: motivo errado para expiração: {exc.motivo}")
                return 1
        try:
            permite(doc, "file:///etc/passwd")
            print("FALHA: esquema file foi aceito")
            return 1
        except Recusado:
            pass
        print("OK: autoteste — autorizada lê, não declarada recusa, redirect fora recusa, expirada recusa, esquema file recusa")
        return 0
    finally:
        for srv in (a, b):
            srv.shutdown()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="conector com allowlist de origem")
    ap.add_argument("--url")
    ap.add_argument("--registro", default=str(REGISTRO))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    try:
        doc = carrega(Path(args.registro))
        if args.check:
            for c in doc["conectores"]:
                origem_de(c.get("origem", ""))
                if not (c.get("autorizado_por") and c.get("referencia")):
                    raise Recusado(f"conector {c.get('id')} sem autor ou referência")
            print(f"OK: {len(doc['conectores'])} conector(es) declarado(s) e coerente(s)")
            return 0
        if not args.url:
            print("FALHA: informe --url (ou use --check/--autoteste)")
            return 2
        r = busca(doc, args.url)
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    except Recusado as exc:
        print(f"RECUSADO: {exc.motivo}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
