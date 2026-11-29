// mcp-quebrado.mjs — servidor MCP de fixture que falha de propósito.
//
// Não é mock de teste unitário: é um processo real, falando JSON-RPC por stdio, usado para provar que
// o gateway (a) detecta a falha, (b) não pendura e (c) encerra o processo filho.
//
// MODO controla o tipo de falha:
//   sai_no_init   -> encerra antes de responder o initialize
//   sai_na_chamada-> responde initialize e tools/list, encerra ao receber tools/call
//   pendura       -> responde initialize e depois nunca mais escreve
//   lixo          -> escreve texto que não é JSON
//   sem_tools     -> initialize ok, tools/list vazio
import process from "node:process";

const modo = process.env.MODO || "sai_no_init";
let buffer = "";

function responde(id, result) {
  process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id, result }) + "\n");
}

if (modo === "sai_no_init") {
  process.exit(3);
}

process.stdin.setEncoding("utf-8");
process.stdin.on("data", (pedaco) => {
  buffer += pedaco;
  let fim;
  while ((fim = buffer.indexOf("\n")) >= 0) {
    const linha = buffer.slice(0, fim).trim();
    buffer = buffer.slice(fim + 1);
    if (!linha) continue;
    let pedido;
    try {
      pedido = JSON.parse(linha);
    } catch {
      continue;
    }
    if (modo === "lixo") {
      process.stdout.write("isto nao e json\n");
      continue;
    }
    if (pedido.method === "initialize") {
      responde(pedido.id, {
        protocolVersion: "2024-11-05",
        capabilities: { tools: {} },
        serverInfo: { name: "quebrado", version: "0" },
      });
      continue;
    }
    if (pedido.method === "tools/list") {
      responde(pedido.id, {
        tools: modo === "sem_tools"
          ? []
          : [{ name: "echo", inputSchema: { type: "object", properties: {} } }],
      });
      continue;
    }
    if (pedido.method === "tools/call") {
      if (modo === "sai_na_chamada") process.exit(4);
      if (modo === "pendura") continue;
      responde(pedido.id, { content: [{ type: "text", text: "ok" }] });
    }
  }
});
