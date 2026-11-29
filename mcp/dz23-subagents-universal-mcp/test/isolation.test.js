/**
 * isolation.test.js — prova que a suite nao depende do ambiente da maquina.
 *
 * O primeiro teste depende do host (numa maquina com `DZ23_PROVIDERS` declarado
 * ele denuncia o vazamento; numa maquina limpa ele passa trivialmente). O
 * segundo nao depende do host: ele injeta um valor hostil num processo filho e
 * cobra que o guard o remova — esse e o teste que continua valendo no CI.
 */
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {fileURLToPath, pathToFileURL} from 'node:url';

const GUARD = fileURLToPath(new URL('./ambient-guard.js', import.meta.url));
const GUARD_URL = pathToFileURL(GUARD).href;
const PREFIXO = 'DZ23_';

test('nenhuma configuracao DZ23_* da maquina chega aos testes', () => {
  const visiveis = Object.keys(process.env).filter(key => key.startsWith(PREFIXO));
  assert.deepEqual(visiveis, [],
    `o host declara ${visiveis.join(', ')}; o guard deveria ter removido antes dos testes. ` +
    'Rode a suite via npm test / --import ./test/ambient-guard.js.');
});

test('o guard remove DZ23_* injetado no processo, sem tocar em PATH nem HOME', () => {
  const sonda = `
    import {scrubbed} from ${JSON.stringify(GUARD_URL)};
    const restante = Object.keys(process.env).filter(k => k.startsWith('DZ23_')).sort();
    process.stdout.write(JSON.stringify({restante, scrubbed: scrubbed.sort(),
      path: process.env.PATH !== undefined || process.env.Path !== undefined,
      home: process.env.HOME !== undefined || process.env.USERPROFILE !== undefined}));
  `;
  const p = spawnSync(process.execPath, ['--input-type=module', '-e', sonda], {
    env: {...process.env, DZ23_PROVIDERS: 'ghost', DZ23_GHOST_BASE_URL: 'https://ghost.invalid'},
    encoding: 'utf8',
  });
  assert.equal(p.status, 0, p.stderr);
  const out = JSON.parse(p.stdout);
  assert.deepEqual(out.restante, [], 'o processo filho manteve DZ23_* apos o guard');
  assert.deepEqual(out.scrubbed, ['DZ23_GHOST_BASE_URL', 'DZ23_PROVIDERS']);
  assert.equal(out.path, true, 'o guard nao pode derrubar PATH');
  assert.equal(out.home, true, 'o guard nao pode derrubar HOME/USERPROFILE');
});
