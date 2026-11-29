/**
 * ambient-guard.js — a suite nao herda a configuracao `DZ23_*` da maquina.
 *
 * Por que isto existe (defeito medido): varios testes montam o registro de
 * provedores a partir do processo — `providerRegistry(process.env)` em
 * account-providers-430.test.js:85, e o CLI roda com o env do processo. Se o
 * operador declara `DZ23_PROVIDERS` na maquina (uso legitimo do pacote, nao um
 * defeito dele), esses provedores entram nos testes; o registro passa a exigir
 * `DZ23_<NOME>_BASE_URL` e estoura "Generic provider ... needs ..." na
 * construcao. Resultado na maquina de referencia: 9 testes vermelhos e o gate do
 * arsenal inteiro vermelho, sem nenhum defeito no codigo de producao.
 *
 * Medicao (node v26.13.1, 293 testes):
 *   DZ23_PROVIDERS declarado -> pass 283 | fail 9
 *   sem DZ23_*               -> pass 292 | fail 0 | skip 1
 *
 * Regra: **teste declara o proprio ambiente** (`withEnv`, `env({...})`); nada
 * entra de fora. Removemos somente o prefixo `DZ23_`, que e a configuracao deste
 * pacote. PATH/SystemRoot/HOME/TEMP continuam intactos porque os testes de CLI
 * precisam deles para achar o node e o diretorio temporario.
 *
 * Carregado por `--import` (package.json e scripts/selftest-subagents-mcp.py do
 * arsenal), entao vale para cada arquivo de teste que o runner abre.
 */

/** Nomes das variaveis removidas (apenas nomes — valor nunca e lido nem logado). */
export const scrubbed = [];

for (const key of Object.keys(process.env)) {
  if (!key.startsWith('DZ23_')) continue;
  scrubbed.push(key);
  delete process.env[key];
}
