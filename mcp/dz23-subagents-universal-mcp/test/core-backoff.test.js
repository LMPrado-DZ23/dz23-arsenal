/**
 * core-backoff.test.js — B4 pelo lado que faltava: a espera entre tentativas, com teto.
 *
 * O retry já existia (repete até max_attempts), mas repetia imediatamente: um provedor degradado
 * levava rajada de chamadas em vez de espera. Este teste mede o intervalo entre tentativas, não só
 * a contagem — sem ele, "backoff" seria uma palavra no relatório.
 *
 * O failover entre provedores não é reinventado aqui: já é provado por
 * test/router.test.js:17 ("quota failover preserves mission context and continues on next provider"),
 * que roda na suíte do pacote dentro do quality gate.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {validatePlan, initialDagState, runDag, planHash, espera_backoff} from '../src/mission-dag.js';
import {ToolError} from '../src/errors.js';

const noStop = () => new ToolError('cancelled', 'parado pelo teste');

function jobDe(nodes, extra = {}) {
  const hash = planHash(nodes);
  return {
    id: 'job-backoff', project_id: 'p', mission_id: 'm', goal: 'medir espera',
    nodes, plan_hash: hash, dag: initialDagState(nodes, null, hash),
    pauseRequested: false, controller: new AbortController(), ...extra,
  };
}

function memoria() {
  const gravacoes = [];
  return {gravacoes, memory: {updateMission: async (p, m, patch) => { gravacoes.push(patch); }}};
}

test('B4: a espera entre tentativas cresce e a segunda tentativa não sai colada na primeira', async () => {
  const nodes = validatePlan({nodes: [{id: 'a', prompt: 'sempre falha', max_attempts: 3}]});
  const marcas = [];
  const router = {delegate: async () => {
    marcas.push(Date.now());
    throw new ToolError('provider_error', 'indisponível');
  }};
  const {memory} = memoria();
  const j = jobDe(nodes, {retry_backoff_ms: 60, retry_max_backoff_ms: 500});
  const r = await runDag(j, {router, memory, parallel: 1, stopError: noStop});

  assert.equal(r.status, 'failed');
  assert.equal(marcas.length, 3, 'três tentativas');
  const primeira = marcas[1] - marcas[0];
  const segunda = marcas[2] - marcas[1];

  // O CRESCIMENTO é afirmado no AGENDAMENTO (determinístico), não no relógio de parede.
  // Motivo medido: sob carga concorrente (CI e execuções paralelas), o intervalo observado da
  // primeira tentativa pode inflar — escalonamento atrasa a chamada — e ficar MAIOR que o da
  // segunda, reprovando `segunda > primeira` sem nenhum defeito no backoff. Esse era o teste
  // intermitente 1/337 registrado em LIMITATIONS.md (R-FLAKE-1).
  assert.equal(espera_backoff(j, 1), 60, 'primeira espera agendada');
  assert.equal(espera_backoff(j, 2), 120, 'segunda espera agendada (dobra)');
  assert.ok(espera_backoff(j, 2) > espera_backoff(j, 1), 'o agendamento cresce entre tentativas');

  // Os pisos observados continuam: setTimeout nunca dispara antes do prazo, então atraso só
  // aumenta o intervalo. É o que garante que a segunda tentativa não saiu colada na primeira.
  assert.ok(primeira >= 48, `primeira espera deveria ser ~60ms, foi ${primeira}ms`);
  assert.ok(segunda >= 96, `segunda espera deveria ser ~120ms, foi ${segunda}ms`);
});

test('B4: o teto limita a espera e o grafo não fica preso', async () => {
  // max_attempts é limitado a 3 pelo validatePlan (mission-dag.js:26), então o teto se prova em 2 esperas.
  const nodes = validatePlan({nodes: [{id: 'a', prompt: 'sempre falha', max_attempts: 9}]});
  const marcas = [];
  const router = {delegate: async () => {
    marcas.push(Date.now());
    throw new ToolError('provider_error', 'indisponível');
  }};
  const {memory} = memoria();
  const j = jobDe(nodes, {retry_backoff_ms: 200, retry_max_backoff_ms: 250});
  const inicio = Date.now();
  const r = await runDag(j, {router, memory, parallel: 1, stopError: noStop});
  const total = Date.now() - inicio;

  assert.equal(r.status, 'failed');
  assert.equal(marcas.length, 3, 'validatePlan limita max_attempts a 3');
  const primeira = marcas[1] - marcas[0];
  const segunda = marcas[2] - marcas[1];
  assert.ok(primeira >= 160 && primeira <= 400, `primeira espera deveria ser ~200ms, foi ${primeira}ms`);
  assert.ok(segunda <= 420, `com teto de 250ms a segunda espera não pode dobrar para 400ms, foi ${segunda}ms`);
  assert.ok(total < 3000, `grafo não pode ficar preso esperando, levou ${total}ms`);
});

test('B4: falha transitória ainda conclui o nó e o retry_at é persistido no checkpoint', async () => {
  const nodes = validatePlan({nodes: [{id: 'a', prompt: 'instável', max_attempts: 3}]});
  let tentativas = 0;
  const router = {delegate: async () => {
    tentativas++;
    if (tentativas < 3) throw new ToolError('provider_error', 'instável');
    return {content: 'ok', provider: 'stub', model: 'stub'};
  }};
  const {memory, gravacoes} = memoria();
  const j = jobDe(nodes, {retry_backoff_ms: 20, retry_max_backoff_ms: 100});
  const r = await runDag(j, {router, memory, parallel: 1, stopError: noStop});

  assert.equal(r.status, 'nodes_completed');
  assert.equal(j.dag.a.status, 'done');
  assert.equal(tentativas, 3);
  const algumRetry = gravacoes.some(g => g.dag_state?.nodes?.a?.retry_at);
  assert.ok(algumRetry, 'o instante do retry entra no dag_state persistido');
});
