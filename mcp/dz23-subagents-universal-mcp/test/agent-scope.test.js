/**
 * agent-scope.test.js — B7: o papel do agente limita ferramentas, e escalada é recusada.
 *
 * O teste não confere uma tabela contra si mesma: ele cruza `ROLE_SCOPES` com as políticas reais de
 * `TOOL_POLICIES` e com o mesmo `authorize` que o servidor usa. Se alguém relaxar um escopo numa
 * ponta e não na outra, este teste fica vermelho.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {ROLE_SCOPES, escoposDoPapel, papelValido, exigePapelParaEscopo} from '../src/agent-scope.js';
import {TOOL_POLICIES} from '../src/tools.js';
import {ROLES} from '../src/constants.js';

/** Mesma regra de mcp.js authorize(): sem escopos não há restrição; com escopos, todos precisam estar. */
function permite(role, tool) {
  const policy = TOOL_POLICIES[tool];
  if (!policy) throw new Error(`ferramenta sem política: ${tool}`);
  return policy.scopes.every(scope => ROLE_SCOPES[role].includes(scope));
}

test('B7: todo papel declarado tem escopo e papel inventado é recusado', () => {
  for (const role of ROLES) {
    assert.ok(Array.isArray(ROLE_SCOPES[role]) && ROLE_SCOPES[role].length, `papel sem escopo: ${role}`);
    assert.equal(papelValido(role), true);
  }
  assert.equal(papelValido('root'), false);
  assert.throws(() => escoposDoPapel('root'), err => err.code === 'invalid_role');
  assert.equal(escoposDoPapel(undefined), null, 'sem papel não inventa escopo');
});

test('B7: worker não controla missão — a recusa vem da política real da ferramenta', () => {
  for (const tool of ['mission_start', 'mission_pause', 'mission_cancel', 'mission_resume', 'mission_claim']) {
    assert.equal(permite('worker', tool), false, `worker não pode usar ${tool}`);
  }
  assert.equal(permite('architect', 'mission_cancel'), true);
  assert.equal(permite('devops', 'mission_start'), true);
});

test('B7: revisor não delega em nome da missão nem executa health pago', () => {
  assert.equal(permite('reviewer', 'delegate'), false, 'revisor não delega');
  assert.equal(permite('reviewer', 'swarm_run'), false);
  assert.equal(permite('reviewer', 'health_check'), false, 'health_check é billable');
  assert.equal(permite('reviewer', 'workspace_read'), true, 'revisor lê');
  assert.equal(permite('reviewer', 'memory_checkpoint'), true, 'revisor escreve parecer');
});

test('B7: worker não alcança sandbox nem inventário de admin', () => {
  assert.equal(permite('worker', 'patch_validate'), false, 'sandbox exige escopo próprio');
  assert.equal(permite('worker', 'provider_inventory'), false);
  assert.equal(permite('worker', 'delegate'), true, 'worker delega — é o trabalho dele');
});

test('B7: a mensagem de negação diz qual escopo faltou', () => {
  assert.throws(() => exigePapelParaEscopo('worker', TOOL_POLICIES.mission_cancel),
    err => err.code === 'permission_denied' && /mission:control/.test(err.message));
  assert.doesNotThrow(() => exigePapelParaEscopo('architect', TOOL_POLICIES.mission_cancel));
});

test('B7: nenhum papel não-worker herda mission:control por acidente', () => {
  for (const role of ['backend', 'frontend', 'security', 'qa']) {
    assert.equal(permite(role, 'mission_cancel'), false, `${role} não deveria controlar missão`);
  }
});
