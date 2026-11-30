#!/usr/bin/env python3
"""app.py — backend mínimo **com isolamento entre tenants**, para prova E2E real.

Não é mock: é um servidor HTTP de verdade, com autenticação por token, autorização por tenant e estados
de erro. Serve para provar que o verificador E2E detecta vazamento entre tenants quando ele existe e
confirma quando ele não existe.

Rotas:
    GET  /                 página de login
    POST /login            {usuario, senha} -> {token}  (A -> tenant-a, B -> tenant-b)
    GET  /api/orders       lista pedidos do tenant do token (200) ou 401 sem token
    GET  /api/orders/{id}   pedido do tenant (200) ou **404** se o pedido for de outro tenant
    GET  /health           200 ok

Dados em memória, sem dependência externa. Uso: python app.py --porta 0  (imprime a porta escolhida)
"""
from __future__ import annotations

import argparse
import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

USUARIOS = {
    "ana": {"senha": "senha-ana", "tenant": "tenant-a"},
    "bruno": {"senha": "senha-bruno", "tenant": "tenant-b"},
    "carla": {"senha": "senha-carla", "tenant": "tenant-c"},  # sem pedidos: exercita o estado vazio
}
PEDIDOS = {
    1: {"id": 1, "tenant": "tenant-a", "item": "caneca", "total_cents": 3500},
    2: {"id": 2, "tenant": "tenant-a", "item": "camiseta", "total_cents": 7900},
    3: {"id": 3, "tenant": "tenant-b", "item": "fone", "total_cents": 19900},
}
SESSOES: dict[str, dict] = {}

LOGIN_HTML = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>DZ23 fixture — login</title></head><body>
<h1>Entrar</h1>
<form id="login" method="post" action="/login">
  <label for="usuario">Usuário</label>
  <input id="usuario" name="usuario" autocomplete="username" required>
  <label for="senha">Senha</label>
  <input id="senha" name="senha" type="password" autocomplete="current-password" required>
  <button type="submit">Entrar</button>
</form>
<p id="erro" role="alert" hidden></p>
</body></html>"""

PAINEL_HTML = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>DZ23 fixture — pedidos</title></head><body>
<h1>Pedidos</h1>
<ul id="lista"></ul>
<p id="vazio" hidden>Nenhum pedido ainda</p>
<p id="erro" role="alert" hidden></p>
<div id="link-cruzado"><a id="outro-tenant" href="#">Abrir pedido 3</a></div>
<script>
const token = new URLSearchParams(location.search).get('token');
async function carrega() {
  const r = await fetch('/api/orders', {headers: {authorization: 'Bearer ' + token}});
  if (!r.ok) { document.getElementById('erro').hidden = false;
               document.getElementById('erro').textContent = 'Erro ao carregar'; return; }
  const pedidos = await r.json();
  const lista = document.getElementById('lista');
  if (!pedidos.length) document.getElementById('vazio').hidden = false;
  for (const p of pedidos) {
    const li = document.createElement('li');
    li.textContent = p.item + ' — ' + (p.total_cents / 100).toFixed(2);
    li.dataset.id = p.id;
    lista.appendChild(li);
  }
}
document.getElementById('outro-tenant').addEventListener('click', async (ev) => {
  ev.preventDefault();
  const r = await fetch('/api/orders/3', {headers: {authorization: 'Bearer ' + token}});
  document.getElementById('erro').hidden = false;
  document.getElementById('erro').textContent = 'status ' + r.status;
});
carrega();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "dz23-fixture/1.0"

    def log_message(self, *args):  # silencia log de acesso
        pass

    def _json(self, codigo: int, corpo: dict) -> None:
        dados = json.dumps(corpo).encode()
        self.send_response(codigo)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def _html(self, html: str, codigo: int = 200) -> None:
        dados = html.encode()
        self.send_response(codigo)
        self.send_header("content-type", "text/html; charset=utf-8")
        self.send_header("content-length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def _sessao(self):
        cabecalho = self.headers.get("authorization", "")
        if not cabecalho.startswith("Bearer "):
            return None
        return SESSOES.get(cabecalho[7:])

    def do_GET(self) -> None:
        if self.path == "/health":
            return self._json(200, {"ok": True})
        if self.path.startswith("/api/orders"):
            sessao = self._sessao()
            if not sessao:
                return self._json(401, {"erro": "sem token"})
            tenant = sessao["tenant"]
            partes = self.path.strip("/").split("/")
            if len(partes) == 3:
                try:
                    pedido_id = int(partes[2])
                except ValueError:
                    return self._json(400, {"erro": "id inválido"})
                pedido = PEDIDOS.get(pedido_id)
                # Isolamento: pedido de outro tenant responde 404, nunca 200 e nunca 403 (não vaza existência).
                if not pedido or pedido["tenant"] != tenant:
                    return self._json(404, {"erro": "pedido não encontrado"})
                return self._json(200, pedido)
            return self._json(200, [p for p in PEDIDOS.values() if p["tenant"] == tenant])
        if self.path.startswith("/painel"):
            return self._html(PAINEL_HTML)
        return self._html(LOGIN_HTML)

    def do_POST(self) -> None:
        if self.path != "/login":
            return self._json(404, {"erro": "rota inexistente"})
        tamanho = int(self.headers.get("content-length", "0") or 0)
        bruto = self.rfile.read(tamanho).decode("utf-8", "replace")
        tipo = (self.headers.get("content-type") or "").lower()
        if "application/json" in tipo:
            try:
                dados = json.loads(bruto or "{}")
            except json.JSONDecodeError:
                return self._json(400, {"erro": "json inválido"})
        else:  # formulário
            from urllib.parse import parse_qs

            dados = {k: v[0] for k, v in parse_qs(bruto).items()}
        usuario = dados.get("usuario", "")
        senha = dados.get("senha", "")
        registro = USUARIOS.get(usuario)
        if not registro or registro["senha"] != senha:
            return self._json(401, {"erro": "credenciais inválidas"})
        token = secrets.token_urlsafe(24)
        SESSOES[token] = {"usuario": usuario, "tenant": registro["tenant"]}
        return self._json(200, {"token": token, "tenant": registro["tenant"]})


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="backend fixture com isolamento entre tenants")
    p.add_argument("--porta", type=int, default=0)
    p.add_argument("--imprimir-porta", action="store_true", default=True)
    args = p.parse_args(argv)
    servidor = ThreadingHTTPServer(("127.0.0.1", args.porta), Handler)
    porta = servidor.server_address[1]
    print(json.dumps({"porta": porta}), flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
