// audita-fixture.mjs — auditoria mecânica da fixture E2E com Chromium real.
//
// Roda seis checagens no DOM de verdade: botão só-ícone sem nome acessível, div com handler de clique,
// input sem label, imagem sem alt, contraste de texto e link para recurso de outro tenant.
// Imprime JSON e sai 0 quando TODOS os defeitos plantados são encontrados; 1 se algum passar batido
// (ou seja: o verificador sabe ficar vermelho).
import { chromium } from '@playwright/test';

const url = process.argv[2];
if (!url) {
  console.error('uso: node audita-fixture.mjs <url>');
  process.exit(2);
}

const navegador = await chromium.launch();
const pagina = await navegador.newPage({ viewport: { width: 1440, height: 900 } });
const erros = [];
pagina.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
await pagina.goto(url, { waitUntil: 'load' });

const achados = await pagina.evaluate(() => {
  const saida = [];

  // 1) botão só-ícone sem nome acessível
  for (const b of document.querySelectorAll('button')) {
    const texto = (b.textContent || '').trim();
    const rotulo = (b.getAttribute('aria-label') || b.getAttribute('title') || '').trim();
    // Nome acessível só por glifo (✕, ⚙, 🔍) não é nome: exige aria-label/title.
    const soGlifo = texto.length > 0 && !/[\p{L}\p{N}]/u.test(texto);
    if (!rotulo && (texto.length === 0 || soGlifo)) {
      saida.push({ regra: 'icon-only buttons need aria-label', seletor: 'button', node: b.id });
    }
  }

  // 2) div com handler de clique
  for (const d of document.querySelectorAll('div')) {
    if (d.getAttribute('onclick') || d.onclick) {
      saida.push({ regra: '<button> for actions (not <div onClick>)', seletor: 'div[onclick]', node: d.id });
    }
  }

  // 3) input sem label associado
  for (const i of document.querySelectorAll('input, select, textarea')) {
    const temLabel = i.labels && i.labels.length > 0;
    const temAria = i.getAttribute('aria-label') || i.getAttribute('aria-labelledby');
    if (!temLabel && !temAria) {
      saida.push({ regra: 'form controls need <label> or aria-label', seletor: 'input', node: i.id });
    }
  }

  // 4) imagem sem alt
  for (const img of document.querySelectorAll('img')) {
    if (!img.hasAttribute('alt')) {
      saida.push({ regra: 'images need alt', seletor: 'img', node: img.getAttribute('src').slice(0, 24) });
    }
  }

  // 5) contraste de texto (razão simples sobre o fundo computado)
  const lum = cor => {
    const [r, g, b] = cor.match(/\d+/g).slice(0, 3).map(Number).map(v => {
      const c = v / 255;
      return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  for (const el of document.querySelectorAll('p, span, a, button, div')) {
    const t = (el.textContent || '').trim();
    if (!t || el.children.length) continue;
    const estilo = getComputedStyle(el);
    const razao = (() => {
      const a = lum(estilo.color), b = lum(estilo.backgroundColor === 'rgba(0, 0, 0, 0)' ? 'rgb(255, 255, 255)' : estilo.backgroundColor);
      const [hi, lo] = a > b ? [a, b] : [b, a];
      return (hi + 0.05) / (lo + 0.05);
    })();
    if (razao < 4.5) {
      saida.push({ regra: 'text contrast >= 4.5:1', seletor: el.tagName.toLowerCase(), node: el.id, razao: Number(razao.toFixed(2)) });
    }
  }

  // 6) link para recurso de outro tenant (padrão de IDOR por URL)
  for (const a of document.querySelectorAll('a[href]')) {
    if (/\/api\/(pedidos|orders)\/\d+/.test(a.getAttribute('href'))) {
      saida.push({ regra: 'tenant isolation: no cross-tenant URL without check', seletor: 'a[href]', node: a.id, href: a.getAttribute('href') });
    }
  }
  return saida;
});

const esperadas = [
  'icon-only buttons need aria-label',
  '<button> for actions (not <div onClick>)',
  'form controls need <label> or aria-label',
  'images need alt',
  'text contrast >= 4.5:1',
  'tenant isolation: no cross-tenant URL without check',
];
const regrasVistas = new Set(achados.map(a => a.regra));
const faltando = esperadas.filter(r => !regrasVistas.has(r));

const relatorio = {
  url,
  viewport: '1440x900',
  regras_esperadas: esperadas.length,
  regras_encontradas: regrasVistas.size,
  faltando,
  console_errors: erros.length,
  achados,
};
console.log(JSON.stringify(relatorio, null, 2));
await navegador.close();
process.exit(faltando.length === 0 ? 0 : 1);
