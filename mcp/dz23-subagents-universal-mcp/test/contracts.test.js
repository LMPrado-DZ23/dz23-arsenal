/**
 * contracts.test.js — A1: contrato versionado do núcleo e falha fechada em estado corrompido.
 *
 * O teste não confere o validador contra si mesmo: ele exercita o contrato real (CONTRATO_MISSAO)
 * com retratos válidos e inválidos, e verifica que missionStatus recusa estado corrompido em vez de
 * devolvê-lo como resposta plausível.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {CONTRATO_MISSAO, CONTRACT_VERSION, valida, exigirRetratoValido} from '../src/contracts.js';
import {missionStatus} from '../src/mission-manager.js';

const valido = {project_id: 'p', mission_id: 'm', status: 'active', sequence: 3, goal: 'objetivo'};

test('A1: o contrato tem versão declarada e aceita retrato completo', () => {
  assert.equal(CONTRATO_MISSAO.versao, CONTRACT_VERSION);
  assert.deepEqual(valida(CONTRATO_MISSAO.schema, valido), []);
  assert.equal(exigirRetratoValido(valido), valido);
});

test('A1: retrato sem campo obrigatório é recusado com caminho e regra', () => {
  const erros = valida(CONTRATO_MISSAO.schema, {project_id: 'p'});
  assert.ok(erros.some(e => e.caminho === '(raiz).mission_id' && e.regra === 'required'));
  assert.ok(erros.some(e => e.caminho === '(raiz).status' && e.regra === 'required'));
});

test('A1: status fora do contrato e tipo errado são recusados', () => {
  const statusInvalido = valida(CONTRATO_MISSAO.schema, {...valido, status: 'quase_pronto'});
  assert.ok(statusInvalido.some(e => e.regra === 'enum' && e.caminho === '(raiz).status'));
  const sequenciaErrada = valida(CONTRATO_MISSAO.schema, {...valido, sequence: '3'});
  assert.ok(sequenciaErrada.some(e => e.regra === 'type' && e.caminho === '(raiz).sequence'));
});

test('A1: missão com id vazio e sequência negativa é recusada', () => {
  assert.throws(() => exigirRetratoValido({...valido, mission_id: ''}), err => err.code === 'invalid_contract');
  assert.throws(() => exigirRetratoValido({...valido, sequence: -1}), err => err.code === 'invalid_contract');
});

test('A1: missionStatus falha fechado quando o estado persistido está corrompido', async () => {
  const corrompido = {getMission: async () => ({loop_state: {job_id: 'job-x', status: 'quase_pronto'}})};
  // status persistido fora do enum: o contrato tem de barrar antes de devolver
  await assert.rejects(
    missionStatus(corrompido, {job_id: 'job-x', project_id: 'p', mission_id: 'm'}),
    err => err.code === 'invalid_contract');
});

test('A1: retrato válido persistido continua respondendo normalmente', async () => {
  const ok = {getMission: async () => ({loop_state: {job_id: 'job-y', status: 'completed', iteration: 2, max_iterations: 3}})};
  const s = await missionStatus(ok, {job_id: 'job-y', project_id: 'p', mission_id: 'm'});
  assert.equal(s.status, 'completed');
});
