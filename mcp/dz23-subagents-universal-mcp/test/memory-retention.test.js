/**
 * memory-retention.test.js — H2: exportação, exclusão e retenção por projeto.
 *
 * Três operações destrutivas ou sensíveis, com o cuidado que cada uma exige:
 * - exportar devolve bundle auditável (projeto + missões + contagem de checkpoints);
 * - excluir exige `confirm` igual ao id, para que apagar estado não dependa de parâmetro esquecido;
 * - reter (prune) diz QUAIS missões saíram — expurgo silencioso é indistinguível de perda de dado.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import fs from 'node:fs/promises';
import {ProjectMemory} from '../src/memory.js';
import {tempDir} from './helpers-410.js';

async function memoriaComProjeto(t, projeto = 'projeto-a') {
  const dir = await tempDir(t);
  const pm = new ProjectMemory(path.join(dir, 'state'), {durableWrites: false});
  await pm.startMission(projeto, 'm1', {goal: 'meta 1'});
  await pm.updateMission(projeto, 'm1', {next_action: 'passo 2'});
  return {pm, dir};
}

test('H2: exportação traz projeto, missões e CONTEÚDO dos checkpoints', async t => {
  const {pm} = await memoriaComProjeto(t);
  // revisor independente apontou que só contar checkpoints não permite auditoria nem restauração
  const dirCkpt = pm.checkpointDir('projeto-a', 'm1');
  await fs.mkdir(dirCkpt, {recursive: true});
  await fs.writeFile(path.join(dirCkpt, 'ck1.json'), '{"passo":1}', 'utf8');
  const bundle = await pm.exportProject('projeto-a');
  assert.ok(bundle, 'bundle deveria existir');
  assert.equal(bundle.schema, 1);
  assert.equal(bundle.missoes.length, 1);
  assert.equal(bundle.missoes[0].mission_id, 'm1');
  assert.equal(bundle.missoes[0].estado.goal, 'meta 1');
  assert.equal(bundle.missoes[0].checkpoints.length, 1);
  assert.equal(bundle.missoes[0].checkpoints[0].conteudo, '{"passo":1}');
  assert.match(bundle.missoes[0].checkpoints[0].sha256, /^[0-9a-f]{64}$/);
  // exportar projeto inexistente devolve null, não bundle vazio fingindo sucesso
  assert.equal(await pm.exportProject('projeto-fantasma'), null);
});

test('H2: exclusão exige confirm e não toca em outro projeto', async t => {
  const dir = await tempDir(t);
  const pm = new ProjectMemory(path.join(dir, 'state'), {durableWrites: false});
  await pm.startMission('projeto-a', 'm1', {goal: 'a'});
  await pm.startMission('projeto-b', 'm1', {goal: 'b'});

  await assert.rejects(() => pm.deleteProject('projeto-a'), err => err.code === 'invalid_request');
  await assert.rejects(() => pm.deleteProject('projeto-a', {confirm: 'projeto-b'}), err => err.code === 'invalid_request');
  assert.ok(await pm.getMission('projeto-a', 'm1'), 'projeto não pode sumir sem confirm correto');

  const r = await pm.deleteProject('projeto-a', {confirm: 'projeto-a'});
  assert.equal(r.removido, true);
  assert.equal(await pm.getMission('projeto-a', 'm1'), null);
  assert.equal(await pm.exportProject('projeto-a'), null);
  const b = await pm.getMission('projeto-b', 'm1');
  assert.equal(b.goal, 'b', 'projeto vizinho tem de continuar intacto');
});

test('H2: retenção remove só o que passou do corte e diz o que saiu', async t => {
  const dir = await tempDir(t);
  const pm = new ProjectMemory(path.join(dir, 'state'), {durableWrites: false});
  await pm.startMission('projeto-a', 'antiga', {goal: 'velha'});
  await pm.startMission('projeto-a', 'recente', {goal: 'nova'});

  // envelhece a missão 'antiga' escrevendo updated_at no passado
  await pm.mutateMission('projeto-a', 'antiga', estado => ({...estado, updated_at: '2020-01-01T00:00:00.000Z'}));

  const r = await pm.pruneProject('projeto-a', {olderThanDays: 30});
  assert.deepEqual(r.removidas, ['antiga']);
  assert.deepEqual(r.mantidas, ['recente']);
  assert.equal(await pm.getMission('projeto-a', 'antiga'), null);
  assert.ok(await pm.getMission('projeto-a', 'recente'), 'missão dentro da retenção não pode ser apagada');
});
