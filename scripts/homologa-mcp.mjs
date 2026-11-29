/**
 * homologa-mcp.mjs — homologação das ferramentas MCP pelo protocolo (ADENDO 02 §4).
 *
 * Não chama função interna: fala JSON-RPC pelo stdio do servidor real, como um cliente faria.
 * Para cada ferramenta anunciada:
 *   ANUNCIADA  entrada em tools/list com inputSchema válido
 *   NEGATIVO   chamada com argumentos vazios tem de ser recusada (contrato de entrada)
 *   SEGURO     chamada de leitura com argumento mínimo, quando a ferramenta é segura sem efeito
 * Protocolo: método desconhecido, reinicialização e desligamento.
 *
 * Saída: JSON em stdout e em docs/homologacao-mcp.json.
 */
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {writeFileSync} from 'node:fs';
import path from 'node:path';

const PACOTE = path.resolve('mcp/dz23-subagents-universal-mcp');
const SAIDA = path.resolve('docs/homologacao-mcp.json');

const SEGUROS = {
  list_models: {},
  provider_inventory: {},
  account_status: {},
  routing_explain: {role: 'worker'},
  cost_estimate: {tool: 'delegate', prompt: 'oi'},
  mission_list: {},
  playbook_get: {},
  discover_models: {cache_only: true},
};

function ambienteLimpo() {
  const env = {...process.env};
  for (const k of Object.keys(env)) if (k.startsWith('DZ23_')) delete env[k];
  return env;
}

function cliente() {
  const p = spawn(process.execPath, ['src/index.js', '--stdio'],
    {cwd: PACOTE, stdio: ['pipe', 'pipe', 'pipe'], env: ambienteLimpo()});
  let buf = '';
  let seq = 0;
  const pendentes = new Map();
  const eventos = [];
  p.stdout.on('data', d => {
    buf += d.toString();
    let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const linha = buf.slice(0, i).trim();
      buf = buf.slice(i + 1);
      if (!linha) continue;
      let msg;
      try { msg = JSON.parse(linha); } catch { eventos.push({tipo: 'linha_invalida', linha: linha.slice(0, 80)}); continue; }
      if (msg.id !== undefined && pendentes.has(msg.id)) {
        pendentes.get(msg.id)(msg);
        pendentes.delete(msg.id);
      }
    }
  });
  const envia = (method, params, id = ++seq) => new Promise(resolve => {
    const timer = setTimeout(() => { pendentes.delete(id); resolve({timeout: true}); }, 20000);
    pendentes.set(id, msg => { clearTimeout(timer); resolve(msg); });
    p.stdin.write(JSON.stringify({jsonrpc: '2.0', id, method, params}) + '\n');
  });
  const notifica = (method, params) => p.stdin.write(JSON.stringify({jsonrpc: '2.0', method, params}) + '\n');
  return {p, envia, notifica, eventos};
}

async function sessao() {
  const c = cliente();
  const init = await c.envia('initialize', {protocolVersion: '2024-11-05', capabilities: {},
    clientInfo: {name: 'homologacao-adendo02', version: '1'}});
  c.notifica('notifications/initialized');
  return {c, init};
}

const registros = [];
const hash = s => createHash('sha256').update(s).digest('hex');
const reg = (id, bloco, esperado, observado, estado, extra = {}) => registros.push({
  id, componente: 'mcp:dz23-subagents-universal', promessa: bloco, requisito: 'B1',
  cenario: bloco, pre_condicoes: 'servidor iniciado com ambiente limpo (sem DZ23_*)',
  ambiente: 'Windows · node 26 · stdio JSON-RPC', comando: extra.comando || 'tools/call',
  esperado, observado: JSON.stringify(observado).slice(0, 400), exit_code: extra.exit ?? 0,
  duracao_s: extra.duracao ?? 0, commit: '', artefato: 'docs/homologacao-mcp.json',
  sha256: hash(JSON.stringify(observado)), estado, causa_raiz: extra.causa || '',
  correcao: '', reteste: '', revisor: '', risco_residual: extra.risco || '',
});

const t0 = Date.now();
const {c, init} = await sessao();
const info = init.result?.serverInfo ?? null;
reg('MCP-INITIALIZE', 'handshake initialize responde com serverInfo', 'result.serverInfo presente',
  {serverInfo: info}, info ? 'PASS' : 'FAIL', {duracao: (Date.now() - t0) / 1000});

const lista = await c.envia('tools/list', {});
const ferramentas = lista.result?.tools ?? [];
const semSchema = ferramentas.filter(t => !t.inputSchema || t.inputSchema.type !== 'object');
reg('MCP-TOOLS-LIST', 'todo tool anunciado traz inputSchema de objeto',
  `${ferramentas.length} ferramentas com schema`, {total: ferramentas.length, sem_schema: semSchema.map(t => t.name)},
  ferramentas.length > 0 && semSchema.length === 0 ? 'PASS' : 'FAIL');

for (const t of ferramentas) {
  const requeridos = t.inputSchema?.required ?? [];
  if (requeridos.length > 0) {
    // Contrato de entrada: com campo obrigatório, chamada vazia TEM de ser recusada.
    const r = await c.envia('tools/call', {name: t.name, arguments: {}});
    const recusou = Boolean(r.error) || Boolean(r.result?.isError);
    reg(`MCP-${t.name}-NEGATIVO`, `ferramenta ${t.name} recusa entrada vazia (exige ${requeridos.join(',')})`,
      'error ou isError', {erro: r.error?.code ?? null, isError: r.result?.isError ?? false},
      recusou ? 'PASS' : 'FAIL', {comando: `tools/call ${t.name} {}`});
  } else {
    // Sem campo obrigatório, chamada vazia é legítima: o controle negativo passa a ser TIPO inválido.
    const props = Object.entries(t.inputSchema?.properties ?? {});
    const tipado = props.find(([, s]) => ['integer', 'number', 'array', 'boolean'].includes(s?.type))
      ?? props.find(([, s]) => Array.isArray(s?.enum))
      ?? props.find(([, s]) => s?.type === 'string');
    if (tipado) {
      const s = tipado[1];
      const ruim = Array.isArray(s?.enum) ? 'valor-fora-do-enum'
        : s?.type === 'array' ? 'nao-e-array'
        : s?.type === 'boolean' ? 'nao-e-booleano'
        : s?.type === 'string' ? 12345
        : 'nao-e-numero';
      const r = await c.envia('tools/call', {name: t.name, arguments: {[tipado[0]]: ruim}});
      const recusou = Boolean(r.error) || Boolean(r.result?.isError);
      reg(`MCP-${t.name}-NEGATIVO`, `ferramenta ${t.name} recusa tipo inválido em ${tipado[0]}`,
        'error ou isError', {erro: r.error?.code ?? null, isError: r.result?.isError ?? false},
        recusou ? 'PASS' : 'FAIL', {comando: `tools/call ${t.name} {${tipado[0]}: tipo errado}`});
    } else {
      reg(`MCP-${t.name}-NEGATIVO`, `ferramenta ${t.name} sem campo obrigatório nem tipado para exercitar`,
        'nada a exercitar', {required: [], properties: props.map(([k]) => k)},
        'N/A', {risco: 'sem controle negativo possível por contrato'});
    }
  }
  if (Object.prototype.hasOwnProperty.call(SEGUROS, t.name)) {
    const ok = await c.envia('tools/call', {name: t.name, arguments: SEGUROS[t.name]});
    const falhou = Boolean(ok.error) || Boolean(ok.result?.isError);
    reg(`MCP-${t.name}-SEGURO`, `ferramenta segura ${t.name} responde com argumento mínimo`,
      'result sem isError', {erro: ok.error?.code ?? null, isError: ok.result?.isError ?? false},
      falhou ? 'FAIL' : 'PASS', {comando: `tools/call ${t.name} ${JSON.stringify(SEGUROS[t.name])}`});
  }
}

const desconhecido = await c.envia('metodo/que-nao-existe', {});
reg('MCP-METODO-DESCONHECIDO', 'método desconhecido é recusado', 'error -32601',
  {erro: desconhecido.error?.code ?? null}, desconhecido.error?.code === -32601 ? 'PASS' : 'FAIL');

c.p.kill();
const {c: c2, init: init2} = await sessao();
reg('MCP-REINICIO', 'servidor reinicia e completa handshake de novo', 'serverInfo presente',
  {serverInfo: init2.result?.serverInfo?.name ?? null}, init2.result ? 'PASS' : 'FAIL');
c2.p.kill();

const resumo = {};
for (const r of registros) resumo[r.estado] = (resumo[r.estado] ?? 0) + 1;
const laudo = {schema: 1, executado_em: new Date().toISOString(), servidor: info, total: registros.length,
  resumo, registros};
writeFileSync(SAIDA, JSON.stringify(laudo, null, 2) + '\n', 'utf8');
console.log(JSON.stringify({ferramentas: ferramentas.length, resumo, laudo: SAIDA}, null, 2));
