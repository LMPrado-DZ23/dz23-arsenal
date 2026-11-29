/**
 * core-deadline.test.js — B3 pelo lado que faltava: timeout de missão, não cancelamento.
 *
 * O cancelamento já é provado em core-lifecycle.test.js (abort devolve o nó a pendente). O critério
 * B3 da MATRIX-v2.0 exige os dois: cancelar E timeout. Aqui a missão recebe um deadline curtíssimo
 * e o provedor nunca responde; o estado terminal tem de ser `deadline_exceeded`, não `cancelled`,
 * e a missão não pode continuar chamando o provedor depois do estouro.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {missionStart, missionStatus} from '../src/mission-manager.js';

const espera = ms => new Promise(r => setTimeout(r, ms));

async function ateTerminar(memory, jobId, limiteMs = 3000) {
  const fim = Date.now() + limiteMs;
  let s = await missionStatus(memory, {job_id: jobId});
  while (!['deadline_exceeded', 'cancelled', 'failed', 'completed', 'awaiting_acceptance'].includes(s.status) && Date.now() < fim) {
    await espera(10);
    s = await missionStatus(memory, {job_id: jobId});
  }
  return s;
}

test('B3: deadline estourado termina em deadline_exceeded e para de chamar o provedor', async () => {
  let chamadas = 0;
  const memory = {
    startMission: async () => ({}),
    updateMission: async () => undefined,
    getMission: async () => ({}),
    appendEvent: async () => undefined,
  };
  const deps = {
    router: {
      cfg: {missionDeadlineMs: 60, maxMissionJobs: 2},
      // Provedor que respeita o sinal de abort, como o roteador real faz: sem isso o duplo ficaria
      // pendurado para sempre e o teste mediria o duplo, não o deadline.
      delegate: req => new Promise((_, rejeita) => {
        chamadas++;
        req.signal?.addEventListener('abort', () => rejeita(new Error('abortado')), {once: true});
      }),
    },
    memory,
  };
  const iniciado = missionStart(deps, {
    project_id: 'p', mission_id: 'm', goal: 'demora de proposito',
    plan: {nodes: [{id: 'a', prompt: 'tarefa que nunca responde'}]},
  });

  const final = await ateTerminar(memory, iniciado.job_id);
  assert.equal(final.status, 'deadline_exceeded', 'estado terminal próprio do timeout');
  assert.equal(final.reason, 'deadline_exceeded');

  const congelado = chamadas;
  await espera(120);
  assert.equal(chamadas, congelado, 'depois do estouro nenhuma chamada nova ao provedor');
});

test('B3 negativo: sem deadline estourado a missão não inventa estado terminal', async () => {
  const memory = {startMission: async () => ({}), updateMission: async () => undefined, getMission: async () => ({}), appendEvent: async () => undefined};
  const deps = {
    router: {
      cfg: {missionDeadlineMs: 5000, maxMissionJobs: 2},
      delegate: async () => ({content: 'ok', provider: 'stub', model: 'stub'}),
    },
    memory,
  };
  const iniciado = missionStart(deps, {
    project_id: 'p', mission_id: 'm2', goal: 'termina rapido',
    plan: {nodes: [{id: 'a', prompt: 'tarefa simples'}]},
  });
  await espera(80);
  const s = await missionStatus(memory, {job_id: iniciado.job_id});
  assert.notEqual(s.status, 'deadline_exceeded', 'sem estouro não há deadline_exceeded');
});
