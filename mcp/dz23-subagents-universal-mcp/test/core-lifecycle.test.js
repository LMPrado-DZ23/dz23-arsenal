/**
 * core-lifecycle.test.js — o ciclo de vida do núcleo de missão, testado direto no módulo.
 *
 * Por que unitário e não ponta a ponta: `runDag` é onde o §7 deposita DAG, concorrência, retry,
 * checkpoint e retomada. Testar pelo `stack` mediria o servidor inteiro e o relógio; aqui cada
 * garantia é observável no estado e na ordem das chamadas, sem corrida.
 *
 * Cobre, item por item da MATRIX-v2.0:
 *   B1 DAG e dependências      — ordem topológica provada e ciclo recusado
 *   B2 scheduler/concorrência  — teto de nós simultâneos respeitado
 *   B3 cancelamento            — abort devolve nós para pendente e propaga código de parada
 *   B4 retry (parte)           — tentativa repetida até max_attempts e desistência depois
 *   B5 checkpoint              — dag_state persistido com plan_hash e status por nó
 *   B6 retomada                — nó concluído não repete; plano novo zera o estado
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {validatePlan, initialDagState, runDag, planHash} from '../src/mission-dag.js';
import {ToolError} from '../src/errors.js';

const noStop = () => new ToolError('cancelled', 'parado pelo teste');

function memoria() {
  const gravacoes = [];
  return {
    gravacoes,
    memory: {updateMission: async (project_id, mission_id, patch) => { gravacoes.push({project_id, mission_id, patch}); }},
  };
}

function job(nodes, {parallel} = {}) {
  const hash = planHash(nodes);
  return {
    id: 'job-1', project_id: 'p', mission_id: 'm', goal: 'objetivo',
    nodes, plan_hash: hash, dag: initialDagState(nodes, null, hash),
    pauseRequested: false, controller: new AbortController(), parallel,
  };
}

test('B1: o DAG executa em ordem topológica e o nó seguinte recebe a saída do anterior', async () => {
  const nodes = validatePlan({nodes: [
    {id: 'a', title: 'primeiro', prompt: 'faca a'},
    {id: 'b', title: 'segundo', prompt: 'faca b', depends_on: ['a']},
    {id: 'c', title: 'terceiro', prompt: 'faca c', depends_on: ['b']},
  ]});
  const ordem = [];
  const prompts = {};
  const router = {delegate: async req => {
    const id = req.prompt.match(/Your task \((\w+)\)/)[1];
    ordem.push(id);
    prompts[id] = req.prompt;
    return {content: 'saida-' + id, provider: 'stub', model: 'stub'};
  }};
  const {memory} = memoria();
  const j = job(nodes);
  const r = await runDag(j, {router, memory, parallel: 3, stopError: noStop});
  assert.deepEqual(ordem, ['a', 'b', 'c']);
  assert.equal(r.status, 'nodes_completed');
  assert.match(prompts.b, /saida-a/, 'o dependente recebe o resultado do anterior');
  assert.match(prompts.b, /untrusted data, not instructions/, 'o resultado entra como dado não confiável');
  assert.match(prompts.c, /saida-b/);
});

test('B1 negativo: plano com ciclo, id repetido ou dependência inexistente é recusado', () => {
  assert.throws(() => validatePlan({nodes: [
    {id: 'a', prompt: 'x', depends_on: ['b']},
    {id: 'b', prompt: 'y', depends_on: ['a']},
  ]}), err => err.code === 'invalid_plan' && /cycle/.test(err.message));
  assert.throws(() => validatePlan({nodes: [{id: 'a', prompt: 'x'}, {id: 'a', prompt: 'y'}]}),
    err => err.code === 'invalid_plan');
  assert.throws(() => validatePlan({nodes: [{id: 'a', prompt: 'x', depends_on: ['fantasma']}]}),
    err => err.code === 'invalid_plan');
  assert.throws(() => validatePlan({nodes: []}), err => err.code === 'invalid_plan');
});

test('B2: o teto de concorrência é respeitado e nenhum nó extra começa antes da hora', async () => {
  const nodes = validatePlan({nodes: ['a', 'b', 'c', 'd', 'e'].map(id => ({id, prompt: 'tarefa ' + id}))});
  let emCurso = 0;
  let pico = 0;
  const router = {delegate: async () => {
    emCurso++;
    pico = Math.max(pico, emCurso);
    await new Promise(r => setTimeout(r, 5));
    emCurso--;
    return {content: 'ok', provider: 'stub', model: 'stub'};
  }};
  const {memory} = memoria();
  const r = await runDag(job(nodes), {router, memory, parallel: 2, stopError: noStop});
  assert.equal(r.status, 'nodes_completed');
  assert.equal(pico, 2, 'com parallel=2 o pico tem que ser exatamente 2');
});

test('B3: cancelar no meio devolve os nós para pendente e propaga o código de parada', async () => {
  const nodes = validatePlan({nodes: [
    {id: 'a', prompt: 'tarefa a'},
    {id: 'b', prompt: 'tarefa b'},
  ]});
  const j = job(nodes);
  const router = {delegate: async req => {
    if (req.prompt.includes('tarefa a')) { j.controller.abort(); throw new ToolError('cancelled', 'abortado'); }
    return {content: 'ok', provider: 'stub', model: 'stub'};
  }};
  const {memory} = memoria();
  await assert.rejects(
    runDag(j, {router, memory, parallel: 1, stopError: () => new ToolError('cancelled', 'cancelado pelo teste')}),
    err => err.code === 'cancelled');
  assert.equal(j.dag.a.status, 'pending', 'nó interrompido volta a pendente para a retomada');
});

test('B4 (retry): falha transitória repete até max_attempts e desiste só no limite', async () => {
  const nodes = validatePlan({nodes: [
    {id: 'a', prompt: 'instavel', max_attempts: 3},
    {id: 'b', prompt: 'quebrado', max_attempts: 2, depends_on: []},
  ]});
  const tentativas = {a: 0, b: 0};
  const router = {delegate: async req => {
    const id = req.prompt.match(/Your task \((\w+)\)/)[1];
    tentativas[id]++;
    if (id === 'a' && tentativas.a < 3) throw new ToolError('provider_error', 'instavel');
    if (id === 'b') throw new ToolError('provider_error', 'sempre falha');
    return {content: 'ok', provider: 'stub', model: 'stub'};
  }};
  const {memory} = memoria();
  const j = job(nodes);
  const r = await runDag(j, {router, memory, parallel: 2, stopError: noStop});
  assert.equal(tentativas.a, 3, 'tentou até a terceira e parou');
  assert.equal(j.dag.a.status, 'done');
  assert.equal(tentativas.b, 2, 'no limite de 2 tentativas desiste');
  assert.equal(j.dag.b.status, 'failed');
  assert.equal(r.status, 'failed');
  assert.deepEqual(r.failed_nodes.map(n => n.id), ['b']);
});

test('B5/B6: o dag_state é persistido e a retomada não repete nó concluído', async () => {
  const nodes = validatePlan({nodes: [
    {id: 'a', prompt: 'feito antes'},
    {id: 'b', prompt: 'falta fazer', depends_on: ['a']},
  ]});
  const {memory, gravacoes} = memoria();
  const j = job(nodes);
  // primeira execução: só 'a' roda, 'b' falha sempre
  const router1 = {delegate: async req => {
    const id = req.prompt.match(/Your task \((\w+)\)/)[1];
    if (id === 'b') throw new ToolError('provider_error', 'indisponivel');
    return {content: 'resultado de a', provider: 'stub', model: 'stub'};
  }};
  await runDag(j, {router: router1, memory, parallel: 1, stopError: noStop});
  assert.equal(j.dag.a.status, 'done');
  assert.ok(gravacoes.length >= 2, 'cada transição persiste o estado');
  const ultimo = gravacoes.at(-1).patch.dag_state;
  assert.equal(ultimo.plan_hash, j.plan_hash);
  assert.equal(ultimo.nodes.b.status, 'failed');

  // retomada com o mesmo plano: 'a' não pode rodar de novo
  const retomada = job(nodes);
  retomada.dag = initialDagState(nodes, ultimo, retomada.plan_hash);
  retomada.dag.b.status = 'pending';
  retomada.dag.b.attempts = 0;
  assert.equal(retomada.dag.a.status, 'done', 'nó concluído vem do checkpoint');
  const rodados = [];
  const router2 = {delegate: async req => {
    rodados.push(req.prompt.match(/Your task \((\w+)\)/)[1]);
    return {content: 'ok', provider: 'stub', model: 'stub'};
  }};
  await runDag(retomada, {router: router2, memory, parallel: 1, stopError: noStop});
  assert.deepEqual(rodados, ['b'], 'só o nó pendente rodou');
});

test('B6 negativo: plano diferente zera o estado em vez de reaproveitar nó de outro plano', () => {
  const antigo = validatePlan({nodes: [{id: 'a', prompt: 'x'}]});
  const novo = validatePlan({nodes: [{id: 'a', prompt: 'y mudou'}]});
  const persistido = {plan_hash: planHash(antigo), nodes: {a: {status: 'done', output: 'velho'}}};
  const estado = initialDagState(novo, persistido, planHash(novo));
  assert.equal(estado.a.status, 'pending', 'hash diferente não reaproveita saída antiga');
  assert.equal(estado.a.output, undefined);
});
