#!/usr/bin/env python3
"""extrai-web.py -- extração estruturada com schema, deduplicação e proveniência (C5).

O §13 pede extração controlada com JSON Schema, paginação, deduplicação, proveniência e exportação —
e proíbe depender obrigatoriamente de cloud. Aqui o alvo é sempre um **servidor local de fixture**:
nada sai para a internet, nada contorna autenticação, e o resultado é reproduzível.

Regras que o script impõe:
- toda linha carrega proveniência (url + instante da coleta), sem a qual a extração não vale;
- deduplicação por chave estável, preservando a primeira origem e registrando as repetições;
- validação contra schema antes de exportar: item sem campo obrigatório não entra no arquivo;
- exporta JSON e CSV, nunca escreve fora do diretório de saída informado.

Uso:
    python scripts/extrai-web.py --fixture docs/fixtures/web --saida out/
    python scripts/extrai-web.py --autoteste
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import tempfile
import threading
import time
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCHEMA = RAIZ / "docs" / "schemas" / "extracao-item.json"


class Coletor(HTMLParser):
    """Extrai itens de <li class="item" data-id="..."> com <a href> e texto."""

    def __init__(self):
        super().__init__()
        self.itens = []
        self._atual = None
        self._texto = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "li" and "item" in (attrs.get("class") or "").split():
            self._atual = {"id": attrs.get("data-id", "").strip(), "href": None}
            self._texto = []
        elif tag == "a" and self._atual is not None:
            self._atual["href"] = attrs.get("href")

    def handle_data(self, data):
        if self._atual is not None:
            self._texto.append(data.strip())

    def handle_endtag(self, tag):
        if tag == "li" and self._atual is not None:
            titulo = re.sub(r"\s+", " ", " ".join(t for t in self._texto if t)).strip()
            self.itens.append({"id": self._atual["id"], "titulo": titulo, "href": self._atual["href"]})
            self._atual = None


def valida_schema(item: dict, schema: dict) -> list[str]:
    erros = []
    for campo in schema.get("required", []):
        if not item.get(campo):
            erros.append(f"campo obrigatório ausente: {campo}")
    for campo, regra in (schema.get("properties") or {}).items():
        if campo in item and regra.get("type") == "string" and not isinstance(item[campo], str):
            erros.append(f"{campo}: esperado string")
        if campo in item and regra.get("minLength") and len(str(item[campo])) < regra["minLength"]:
            erros.append(f"{campo}: menor que minLength")
    return erros


def serve(fixture: Path) -> tuple[ThreadingHTTPServer, str]:
    handler = lambda *a, **kw: SimpleHTTPRequestHandler(*a, directory=str(fixture), **kw)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def extrai(base: str, paginas: list[str], schema: dict) -> dict:
    vistos: dict[str, dict] = {}
    repetidos: list[dict] = []
    paginas_lidas = []
    for pagina in paginas:
        url = f"{base}/{pagina}"
        with urllib.request.urlopen(url, timeout=10) as r:  # noqa: S310 - alvo é servidor local do teste
            html = r.read().decode("utf-8", "replace")
        coletor = Coletor()
        coletor.feed(html)
        paginas_lidas.append({"pagina": pagina, "itens": len(coletor.itens)})
        agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for bruto in coletor.itens:
            item = {
                "id": bruto["id"],
                "titulo": bruto["titulo"],
                "origem": f"{pagina}#{bruto['id']}",
                "proveniencia": {"url": url, "coletado_em": agora},
            }
            erros = valida_schema(item, schema)
            if erros:
                raise SystemExit(f"FALHA: item fora do schema ({bruto['id']}): {erros}")
            if item["id"] in vistos:
                repetidos.append({"id": item["id"], "origem_repetida": item["origem"]})
                continue
            vistos[item["id"]] = item
    return {"itens": list(vistos.values()), "repetidos": repetidos, "paginas": paginas_lidas}


def exporta(dados: dict, saida: Path) -> dict:
    saida.mkdir(parents=True, exist_ok=True)
    json_path = saida / "extracao.json"
    csv_path = saida / "extracao.csv"
    json_path.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "titulo", "origem", "url", "coletado_em"])
        for i in dados["itens"]:
            w.writerow([i["id"], i["titulo"], i["origem"], i["proveniencia"]["url"], i["proveniencia"]["coletado_em"]])
    return {"json": str(json_path), "csv": str(csv_path)}


FIXTURE = {
    "p1.html": """<html><body><ul>
      <li class="item" data-id="a"><a href="/a">Alfa</a></li>
      <li class="item" data-id="b"><a href="/b">Beta</a></li>
    </ul></body></html>""",
    "p2.html": """<html><body><ul>
      <li class="item" data-id="b"><a href="/b">Beta repetido</a></li>
      <li class="item" data-id="c"><a href="/c">Gama</a></li>
    </ul></body></html>""",
}


def autoteste() -> int:
    if not SCHEMA.is_file():
        print(f"FALHA: schema ausente: {SCHEMA.relative_to(RAIZ)}")
        return 1
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        fixture = Path(tmp) / "web"
        fixture.mkdir()
        for nome, corpo in FIXTURE.items():
            (fixture / nome).write_text(corpo, encoding="utf-8")
        httpd, base = serve(fixture)
        try:
            dados = extrai(base, ["p1.html", "p2.html"], schema)
            saida = exporta(dados, Path(tmp) / "out")
        finally:
            httpd.shutdown()

        ids = [i["id"] for i in dados["itens"]]
        if ids != ["a", "b", "c"]:
            print(f"FALHA: extração/deduplicação errada: {ids}")
            return 1
        if len(dados["repetidos"]) != 1 or dados["repetidos"][0]["id"] != "b":
            print(f"FALHA: repetição não registrada: {dados['repetidos']}")
            return 1
        if any(not i["proveniencia"]["url"] or "127.0.0.1" not in i["proveniencia"]["url"] for i in dados["itens"]):
            print("FALHA: item sem proveniência de origem local")
            return 1
        if not (Path(saida["json"]).is_file() and Path(saida["csv"]).is_file()):
            print("FALHA: exportação JSON/CSV ausente")
            return 1
        # controle negativo: item sem campo obrigatório derruba a validação
        if not valida_schema({"id": "", "titulo": "x", "origem": "o"}, schema):
            print("FALHA: item inválido passou pelo schema")
            return 1
        print(f"OK: autoteste — 3 itens de 4 linhas (1 duplicata registrada), proveniência local e JSON+CSV")
        return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="extração web local com schema, dedup e proveniência")
    ap.add_argument("--fixture")
    ap.add_argument("--saida", default="out/extracao")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()
    if not args.fixture:
        print("FALHA: informe --fixture (diretório de páginas locais)")
        return 2

    fixture = Path(args.fixture).resolve()
    if not fixture.is_dir():
        print(f"FALHA: fixture inexistente: {fixture}")
        return 2
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    paginas = sorted(p.name for p in fixture.glob("*.html"))
    if not paginas:
        print("FALHA: nenhuma página .html na fixture")
        return 2

    httpd, base = serve(fixture)
    try:
        dados = extrai(base, paginas, schema)
    finally:
        httpd.shutdown()
    caminhos = exporta(dados, Path(args.saida))
    print(f"{len(dados['itens'])} itens · {len(dados['repetidos'])} duplicata(s) removida(s) · {len(paginas)} página(s)")
    print(f"json: {caminhos['json']} · csv: {caminhos['csv']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
