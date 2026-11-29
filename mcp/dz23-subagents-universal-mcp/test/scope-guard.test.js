/**
 * scope-guard.test.js — D1: ação sensível exige autorização declarada, e alvo fora do escopo é recusado.
 *
 * Três níveis: o documento (inválido não passa), a decisão (janela, ação, alvo) e o dispatcher real
 * (`tool()` com ctx.scopePath), que é onde a recusa precisa acontecer para valer alguma coisa.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {stack, waitFor, tempDir} from './helpers-410.js';
import {validaEscopo, permiteAcao, carregaEscopo} from '../src/scope-guard.js';

const agora = Date.parse('2026-11-29T12:00:00Z');
const escopoBase = {
  authorized_by: 'proprietário',
  reference: 'TICKET-123',
  window: {from: '2026-11-29T00:00:00Z', to: '2026-11-30T00:00:00Z'},
  assets: ['projeto-a'],
  actions: ['delegate'],
};

function escreveEscopo(dir, doc) {
  const p = path.join(dir, 'scope.json');
  fs.writeFileSync(p, JSON.stringify(doc), 'utf8');
  return p;
}

test('D1: documento de escopo sem referência, janela ou alvo é recusado', () => {
  assert.deepEqual(validaEscopo(escopoBase), []);
  assert.ok(validaEscopo({...escopoBase, reference: ''}).some(e => /reference/.test(e)));
  assert.ok(validaEscopo({...escopoBase, assets: []}).some(e => /assets/.test(e)));
  assert.ok(validaEscopo({...escopoBase, window: {from: 'x', to: 'y'}}).some(e => /window/.test(e)));
  assert.ok(validaEscopo({...escopoBase, window: {from: '2026-11-30T00:00:00Z', to: '2026-11-29T00:00:00Z'}}).some(e => /depois/.test(e)));
});

test('D1: janela vencida, ação não autorizada e alvo fora do escopo são recusados', () => {
  assert.equal(permiteAcao(escopoBase, {action: 'delegate', target: 'projeto-a', agora}).allowed, true);
  assert.equal(permiteAcao(escopoBase, {action: 'delegate', target: 'projeto-a', agora: Date.parse('2026-12-01T00:00:00Z')}).motivo, 'window_expired');
  assert.equal(permiteAcao(escopoBase, {action: 'swarm_run', target: 'projeto-a', agora}).motivo, 'action_not_authorized');
  assert.equal(permiteAcao(escopoBase, {action: 'delegate', target: 'projeto-b', agora}).motivo, 'target_out_of_scope');
  assert.equal(permiteAcao(escopoBase, {action: 'delegate', target: undefined, agora}).motivo, 'target_out_of_scope');
});

test('D1: arquivo de escopo inválido falha fechado', async t => {
  const dir = await tempDir(t);
  const ruim = escreveEscopo(dir, {assets: ['x']});
  assert.throws(() => carregaEscopo(ruim), err => err.code === 'authorization_required');
  assert.throws(() => carregaEscopo(path.join(dir, 'nao-existe.json')), err => err.code === 'authorization_required');
});

test('D1: pelo dispatcher, delegate sem autorização é recusado e com autorização passa', async t => {
  const s = await stack(t, {caller: async () => ({content: 'ok'})});
  const dir = await tempDir(t);
  const valido = escreveEscopo(dir, {...escopoBase, window: {from: '2020-01-01T00:00:00Z', to: '2030-01-01T00:00:00Z'}});

  // fora do escopo: o alvo (project_id) não está em assets
  const fora = await s.tool('delegate', {project_id: 'projeto-b', mission_id: 'm', prompt: 'x'}, {scopePath: valido});
  assert.equal(fora.rpcError?.data?.reason ?? fora.error?.code, 'authorization_required');

  // dentro do escopo: mesmo arquivo, alvo autorizado
  const dentro = await s.tool('delegate', {project_id: 'projeto-a', mission_id: 'm', prompt: 'x'}, {scopePath: valido});
  assert.equal(dentro.error, undefined, `deveria passar: ${JSON.stringify(dentro)}`);
});

test('D1: sem mecanismo de escopo configurado nada muda (canal do operador)', async t => {
  const s = await stack(t, {caller: async () => ({content: 'ok'})});
  const r = await s.tool('delegate', {project_id: 'qualquer', mission_id: 'm', prompt: 'x'});
  assert.equal(r.error, undefined, `sem escopo configurado, comportamento antigo: ${JSON.stringify(r)}`);
});
