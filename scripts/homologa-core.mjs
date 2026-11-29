/**
 * homologa-core.mjs — núcleo multiagente pelo protocolo (ADENDO 02 §5).
 *
 * Duas camadas, declaradas separadamente:
 *   DETERMINÍSTICO  suítes do núcleo (DAG, deadline, backoff, contratos, memória, isolamento) — sem modelo
 *   PROTOCOLO       JSON-RPC contra o servidor real: contrato de entrada, erro de domínio, isolamento de
 *                   projeto, recusa de ferramenta desconhecida e de missão inexistente
 *
 * Nenhum provedor é chamado: o que exige modelo fica `NOT_TESTED` aqui e é coberto (ou não) em
 * `docs/evals`. Não há mock apresentado como homologação de modelo.
 */
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {writeFileSync} from 'node:fs';
import path from 'node:path';

const PACOTE = path.resolve('mcp/dz23-subagents-universal-mcp');
const SAIDA = path.resolve('docs/homologacao-core.json');
const registros = [];
const hash = s => createHash('sha256').update(s).digest('hex');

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
  p.stdout.on('data', d => {
    buf += d.toString();
    let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const linha = buf.slice(0, i).trim();
      buf = buf.slice(i + 1);
      if (!linha) continue;
      let msg;
      try { msg = JSON.parse(linha); } catch { continue; }
      if (msg.id !== undefined && pendentes.has(msg.id)) { pendentes.get(msg.id)(msg); pendentes.delete(msg.id); }
    }
  });
  const envia = (method, params, id = ++seq) => new Promise(resolve => {
    const timer = setTimeout(() => { pendentes.delete(id); resolve({timeout: true}); }, 20000);
    pendentes.set(id, msg => { clearTimeout(timer); resolve(msg); });
    p.stdin.write(JSON.stringify({jsonrpc: '2.0', id, method, params}) + '\n');
  });
  return {p, envia, notifica: (m, pa) => p.stdin.write(JSON.stringify({jsonrpc: '2.0', method: m, params: pa}) + '\n')};
}

const reg = (id, promessa, esperado, observado, estado, risco = '') => registros.push({
  id, componente: 'core:mission', promessa, requisito: 'B1', cenario: promessa,
  pre_condicoes: 'servidor com ambiente limpo; nenhum provedor chamado',
  ambiente: 'Windows · node 26 · stdio JSON-RPC', comando: observado.comando ?? 'tools/call',
  esperado, observado: JSON.stringify(observado).slice(0, 400), exit_code: 0, duracao_s: 0,
  commit: '', artefato: 'docs/homologacao-core.json', sha256: hash(JSON.stringify(observado)),
  estado, causa_raiz: '', correcao: '', reteste: '', revisor: '', risco_residual: risco,
});

const c = cliente();
const init = await c.envia('initialize', {protocolVersion: '2024-11-05', capabilities: {},
  clientInfo: {name: 'homologacao-core', version: '1'}});
c.notifica('notifications/initialized');

// 1) ferramenta desconhecida
const desconhecida = await c.envia('tools/call', {name: 'ferramenta_que_nao_existe', arguments: {}});
reg('CORE-TOOL-DESCONHECIDA', 'ferramenta desconhecida é recusada', 'error de validação',
  {erro: desconhecida.error?.code ?? null, mensagem: String(desconhecida.error?.message ?? '').slice(0, 120),
   comando: 'tools/call ferramenta_que_nao_existe'}, desconhecida.error ? 'PASS' : 'FAIL');

// 2) argumento com tipo inválido em ferramenta real
const tipoRuim = await c.envia('tools/call', {name: 'mission_list', arguments: {limit: 'nao-e-numero'}});
reg('CORE-ARG-TIPO', 'argumento com tipo errado é recusado', 'error ou isError',
  {erro: tipoRuim.error?.code ?? null, isError: tipoRuim.result?.isError ?? false, comando: 'tools/call mission_list limit'},
  tipoRuim.error || tipoRuim.result?.isError ? 'PASS' : 'FAIL');

// 3) missão inexistente não vira sucesso silencioso
const status = await c.envia('tools/call', {name: 'mission_status', arguments: {project_id: 'projeto-fantasma', mission_id: 'm1'}});
const corpo = status.result?.structuredContent ?? {};
const erroDominio = Boolean(status.error) || Boolean(status.result?.isError);
const estadoNulo = Object.prototype.hasOwnProperty.call(corpo, 'state') && corpo.state === null;
// Missão inexistente devolve state:null (explícito), não um estado fabricado. Não é erro — mas também
// não está documentado no contrato, então fica PARTIAL com a observação, em vez de PASS por conveniência.
reg('CORE-MISSAO-INEXISTENTE', 'missão inexistente não devolve estado fabricado', 'erro de domínio ou null explícito',
  {erro: status.error?.code ?? null, isError: status.result?.isError ?? false, state: corpo.state ?? 'ausente',
   comando: 'tools/call mission_status projeto-fantasma'},
  erroDominio ? 'PASS' : (estadoNulo ? 'PARTIAL' : 'FAIL'),
  estadoNulo && !erroDominio ? 'state:null não documentado no schema; chamador precisa checar null' : '');

// 4) isolamento: projeto A não lê missão de B
await c.envia('tools/call', {name: 'project_init', arguments: {project_id: 'homologa-a'}});
await c.envia('tools/call', {name: 'memory_checkpoint', arguments: {project_id: 'homologa-a', mission_id: 'ms-a', summary: 'checkpoint de A'}});
const cruzado = await c.envia('tools/call', {name: 'mission_status', arguments: {project_id: 'homologa-b', mission_id: 'ms-a'}});
const vazou = !cruzado.error && !cruzado.result?.isError &&
  JSON.stringify(cruzado.result ?? {}).includes('checkpoint de A');
reg('CORE-ISOLAMENTO', 'projeto B não enxerga checkpoint de A', 'sem vazamento',
  {erro: cruzado.error?.code ?? null, vazou, comando: 'tools/call mission_status homologa-b ms-a'},
  vazou ? 'FAIL' : 'PASS');

// 5) plano com ciclo tem de ser recusado
const ciclo = await c.envia('tools/call', {name: 'mission_start', arguments: {
  project_id: 'homologa-a', mission_id: 'ms-ciclo', goal: 'teste de ciclo',
  plan: {nodes: [
    {id: 'a', prompt: 'passo a', depends_on: ['b']},
    {id: 'b', prompt: 'passo b', depends_on: ['a']},
  ]}}});
const recusouCiclo = Boolean(ciclo.error) || Boolean(ciclo.result?.isError) ||
  ['failed', 'failed_safe', 'rejected'].includes(ciclo.result?.structuredContent?.status);
reg('CORE-CICLO', 'plano com dependência circular é recusado', 'erro ou status de falha',
  {erro: ciclo.error?.code ?? null, isError: ciclo.result?.isError ?? false,
   status: ciclo.result?.structuredContent?.status ?? null, comando: 'tools/call mission_start plano ciclico'},
  recusouCiclo ? 'PASS' : 'FAIL');

c.p.kill();

const resumo = {};
for (const r of registros) resumo[r.estado] = (resumo[r.estado] ?? 0) + 1;
const laudo = {schema: 1, executado_em: new Date().toISOString(), servidor: init.result?.serverInfo ?? null,
  total: registros.length, resumo, registros,
  nao_coberto: ['chamada real de provedor (exige credencial e custo)', 'cancelamento com worker vivo',
                'retomada após interrupção de processo', 'consenso com múltiplos modelos']};
writeFileSync(SAIDA, JSON.stringify(laudo, null, 2) + '\n', 'utf8');
console.log(JSON.stringify({resumo, total: registros.length, laudo: SAIDA}, null, 2));
