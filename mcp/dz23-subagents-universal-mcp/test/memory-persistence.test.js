/**
 * memory-persistence.test.js — H1: memória persiste entre execuções e isola projeto.
 *
 * O critério exige duas coisas distintas: retenção entre reinícios E leitura cruzada recusada. A
 * segunda é a que costuma falhar em silêncio — um `getMission(projetoB, idDoProjetoA)` que devolve
 * dado de A vaza estado entre missões sem levantar erro nenhum.
 *
 * Aqui a "reinicialização" é uma instância nova de ProjectMemory apontando para o mesmo diretório,
 * que é o que acontece quando o processo do MCP sobe de novo.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import {ProjectMemory} from '../src/memory.js';
import {tempDir} from './helpers-410.js';

test('H1: missão gravada sobrevive a reinício e mantém o conteúdo', async t => {
  const dir = await tempDir(t);
  const primeira = new ProjectMemory(path.join(dir, 'state'), {durableWrites: false});
  await primeira.startMission('projeto-a', 'm1', {goal: 'meta original'});
  await primeira.updateMission('projeto-a', 'm1', {next_action: 'passo dois'});

  // processo novo, mesmo diretório
  const segunda = new ProjectMemory(path.join(dir, 'state'), {durableWrites: false});
  const lido = await segunda.getMission('projeto-a', 'm1');
  assert.ok(lido, 'missão deveria existir depois do reinício');
  assert.equal(lido.goal, 'meta original');
  assert.equal(lido.next_action, 'passo dois');
});

test('H1: leitura cruzada entre projetos é recusada (sem vazamento silencioso)', async t => {
  const dir = await tempDir(t);
  const pm = new ProjectMemory(path.join(dir, 'state'), {durableWrites: false});
  await pm.startMission('projeto-a', 'm1', {goal: 'segredo de A'});

  const cruzado = await pm.getMission('projeto-b', 'm1');
  assert.equal(cruzado, null, `projeto B não pode ler missão de A; veio ${JSON.stringify(cruzado)}`);

  // e o mesmo id em outro projeto é outro registro, não o mesmo
  await pm.startMission('projeto-b', 'm1', {goal: 'meta de B'});
  const a = await pm.getMission('projeto-a', 'm1');
  const b = await pm.getMission('projeto-b', 'm1');
  assert.equal(a.goal, 'segredo de A');
  assert.equal(b.goal, 'meta de B');
});

test('H1: evento de um projeto não aparece no diário do outro', async t => {
  const dir = await tempDir(t);
  const pm = new ProjectMemory(path.join(dir, 'state'), {durableWrites: false});
  await pm.startMission('projeto-a', 'm1', {goal: 'a'});
  await pm.appendEvent('projeto-a', 'm1', 'teste', {nota: 'só de A'});

  const b = await pm.getMission('projeto-b', 'm1');
  assert.equal(b, null, 'projeto B não deve existir por causa de um evento de A');
});
