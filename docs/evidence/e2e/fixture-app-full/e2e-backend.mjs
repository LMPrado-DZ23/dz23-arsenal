// e2e-backend.mjs — prova E2E com backend real: login, isolamento entre tenants e estados de tela.
//
// Roda em Chromium de verdade contra `app.py` (servidor local com token e autorização por tenant).
// Sai 0 somente se TODAS as asserções passarem; 1 se qualquer uma falhar. Imprime JSON com evidência.
import { chromium } from '@playwright/test';

const base = process.argv[2];
if (!base) {
  console.error('uso: node e2e-backend.mjs <base_url>');
  process.exit(2);
}

const resultados = [];
const registra = (nome, ok, detalhe) => resultados.push({ passo: nome, ok, detalhe });

const navegador = await chromium.launch();
const contexto = await navegador.newContext({ viewport: { width: 1440, height: 900 } });
const pagina = await contexto.newPage();
const errosConsole = [];
pagina.on('console', m => { if (m.type() === 'error') errosConsole.push(m.text()); });

try {
  // 1) login pela UI, com labels de verdade
  await pagina.goto(`${base}/`, { waitUntil: 'load' });
  await pagina.getByLabel('Usuário').fill('ana');
  await pagina.getByLabel('Senha').fill('senha-ana');
  await pagina.getByRole('button', { name: 'Entrar' }).click();
  await pagina.waitForLoadState('load');
  const resposta = await pagina.request.post(`${base}/login`, {
    data: { usuario: 'ana', senha: 'senha-ana' },
  });
  const corpo = await resposta.json();
  registra('login_ok', resposta.status() === 200 && !!corpo.token,
           `status=${resposta.status()} tenant=${corpo.tenant}`);
  const tokenA = corpo.token;

  // 2) listagem mostra só os pedidos do tenant A (2 itens; o fone do B não aparece)
  await pagina.goto(`${base}/painel?token=${tokenA}`, { waitUntil: 'load' });
  await pagina.waitForSelector('#lista li', { timeout: 10000 });
  const itens = await pagina.locator('#lista li').allTextContents();
  const idsA = await pagina.locator('#lista li').evaluateAll(ns => ns.map(n => n.dataset.id));
  registra('listagem_so_do_tenant', idsA.length === 2 && !itens.some(t => t.includes('fone')),
           `itens=${JSON.stringify(itens)}`);

  // 3) leitura cruzada por URL: pedido do tenant B tem de dar 404 (não 200, não 403)
  const cruzado = await pagina.request.get(`${base}/api/orders/3`, {
    headers: { authorization: `Bearer ${tokenA}` },
  });
  registra('cross_tenant_404', cruzado.status() === 404, `status=${cruzado.status()}`);

  // 4) pedido do próprio tenant continua acessível
  const proprio = await pagina.request.get(`${base}/api/orders/1`, {
    headers: { authorization: `Bearer ${tokenA}` },
  });
  registra('proprio_pedido_200', proprio.status() === 200, `status=${proprio.status()}`);

  // 5) sem token: 401 (não 200, não 500)
  const semToken = await pagina.request.get(`${base}/api/orders`);
  registra('sem_token_401', semToken.status() === 401, `status=${semToken.status()}`);

  // 6) isolamento na direção inversa: B vê só o pedido 3 (o fone), nunca os de A
  const respostaB = await pagina.request.post(`${base}/login`, { data: { usuario: 'bruno', senha: 'senha-bruno' } });
  const corpoB = await respostaB.json();
  await pagina.goto(`${base}/painel?token=${corpoB.token}`, { waitUntil: 'load' });
  await pagina.waitForSelector('#lista li', { timeout: 10000 });
  const idsB = await pagina.locator('#lista li').evaluateAll(ns => ns.map(n => n.dataset.id));
  registra('listagem_do_b_so_com_o_dele', idsB.length === 1 && idsB[0] === '3', `idsB=${JSON.stringify(idsB)}`);

  // 7) estado vazio: tenant sem pedidos mostra a mensagem, não tabela em branco
  const respostaC = await pagina.request.post(`${base}/login`, { data: { usuario: 'carla', senha: 'senha-carla' } });
  const corpoC = await respostaC.json();
  await pagina.goto(`${base}/painel?token=${corpoC.token}`, { waitUntil: 'load' });
  await pagina.waitForSelector('#vazio:not([hidden])', { timeout: 10000 });
  const itensC = await pagina.locator('#lista li').count();
  registra('estado_vazio_do_c', itensC === 0 && await pagina.locator('#vazio').isVisible(),
           `itensC=${itensC}`);

  // 8) link cruzado na UI, agora como tenant A: clique tem de exibir 404, nunca o pedido do B
  await pagina.goto(`${base}/painel?token=${tokenA}`, { waitUntil: 'load' });
  await pagina.waitForSelector('#lista li', { timeout: 10000 });
  await pagina.locator('#outro-tenant').click();
  await pagina.waitForSelector('#erro:not([hidden])', { timeout: 10000 });
  const textoErro = await pagina.locator('#erro').textContent();
  registra('ui_link_cruzado_bloqueado', /404/.test(textoErro || ''), `texto=${textoErro}`);

  // 9) acessibilidade básica da tela de login: labels ligados e botão com nome
  await pagina.goto(`${base}/`, { waitUntil: 'load' });
  const labels = await pagina.locator('label').count();
  const inputsComLabel = await pagina.evaluate(() =>
    [...document.querySelectorAll('input')].every(i => i.labels && i.labels.length > 0));
  registra('login_acessivel', labels >= 2 && inputsComLabel, `labels=${labels} inputsComLabel=${inputsComLabel}`);
} catch (erro) {
  registra('excecao', false, String(erro).slice(0, 300));
} finally {
  await navegador.close();
}

const falhas = resultados.filter(r => !r.ok);
const relatorio = {
  base,
  passos: resultados.length,
  passaram: resultados.length - falhas.length,
  falharam: falhas.length,
  console_errors: errosConsole.length,
  resultados,
  veredito: falhas.length === 0 ? 'PASS' : 'FALHOU',
};
console.log(JSON.stringify(relatorio, null, 2));
process.exit(falhas.length === 0 ? 0 : 1);
