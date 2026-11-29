/**
 * e2e-mission.test.js — T1.10: a missão de ponta a ponta pelo servidor, não pelo módulo.
 *
 * Até aqui a prova era de módulo (runDag, contracts). O §26 de F1 pede "missão de teste ponta a
 * ponta": chamada MCP → mission_start → DAG executado → status consultável → artefato. Sem isto,
 * um runDag correto poderia não estar ligado a nada.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {stack, waitFor, lastUserText} from './helpers-410.js';

const TERMINAL = ['completed', 'awaiting_acceptance', 'failed', 'failed_safe', 'cancelled', 'deadline_exceeded', 'paused'];

const settled = async (s, jobId) => {
  let status;
  await waitFor(async () => {
    status = await s.tool('mission_status_job', {job_id: jobId});
    return TERMINAL.includes(status.status);
  });
  return status;
};

test('T1.10: missão com DAG roda pelo caminho MCP e termina com nós concluídos', async t => {
  const s = await stack(t, {caller: async (target, messages) => {
    const texto = lastUserText(messages);
    const id = texto.match(/Your task \((\w+)\)/)?.[1] || 'desconhecido';
    return {content: `resultado-${id}`};
  }});

  await s.tool('project_init', {project_id: 'p', mission_id: 'e2e'});
  const iniciado = await s.tool('mission_start', {
    project_id: 'p', mission_id: 'e2e', goal: 'provar o caminho completo',
    plan: {nodes: [
      {id: 'a', title: 'primeiro', prompt: 'passo a'},
      {id: 'b', title: 'segundo', prompt: 'passo b', depends_on: ['a']},
      {id: 'c', title: 'terceiro', prompt: 'passo c', depends_on: ['a']},
    ]},
  });
  assert.ok(iniciado.job_id, `mission_start sem job_id: ${JSON.stringify(iniciado)}`);

  const final = await settled(s, iniciado.job_id);
  assert.ok(TERMINAL.includes(final.status), `estado inesperado: ${final.status}`);
  assert.equal(final.dag.nodes, 3, 'três nós no grafo');
  assert.equal(final.dag.done, 3, `nós concluídos: ${JSON.stringify(final.dag)}`);

  // O caminho passa pelo prompt real: o dependente recebeu a saída do anterior.
  assert.ok(s.calls.some(c => c.text.includes('resultado-a')), 'o dependente b recebeu a saída de a');
  const ordem = s.calls.map(c => (c.text.match(/Your task \((\w+)\)/)?.[1] || '?'));
  assert.ok(ordem.indexOf('a') < ordem.indexOf('b'), 'a executou antes de b');
});

test('T1.10: cancelamento pelo caminho MCP encerra a missão em estado terminal', async t => {
  const s = await stack(t, {caller: async () => new Promise(() => {})});

  await s.tool('project_init', {project_id: 'p', mission_id: 'e2e-cancel'});
  const iniciado = await s.tool('mission_start', {
    project_id: 'p', mission_id: 'e2e-cancel', goal: 'cancelar no meio',
    plan: {nodes: [{id: 'a', title: 'demora', prompt: 'passo que não termina'}]},
  });

  const cancelado = await s.tool('mission_cancel', {job_id: iniciado.job_id});
  assert.ok(['cancelling', 'cancelled'].includes(cancelado.status), `cancelamento: ${JSON.stringify(cancelado)}`);

  const final = await settled(s, iniciado.job_id);
  assert.equal(final.status, 'cancelled', `estado final: ${JSON.stringify(final)}`);
});
