/**
 * scope-guard.js — autorização declarada e escopo verificável antes de ação sensível (D1).
 *
 * O servidor já nega por escopo de papel (B7) e recusa ferramenta desabilitada. O que faltava é a
 * autorização da *ação*: quem mandou, sobre qual alvo, em que janela, com qual referência. Sem isso,
 * "sandbox" e "billable" rodam por existir configuração, não por existir permissão.
 *
 * Regra de falha: quando o mecanismo está ligado (ctx.scopePath ou DZ23_SCOPE_FILE), ação sensível sem
 * autorização válida é RECUSADA. Quando ninguém configurou escopo, o comportamento é o de antes — e o
 * README diz que isso é o canal do operador, não uma garantia.
 *
 * Documento de escopo (`scope.json`):
 *   {authorized_by, reference, window: {from, to}, assets: ["host/app"], actions: ["delegate"]}
 *
 * Nada aqui executa a ação; só decide.
 */
import fs from 'node:fs';
import {ToolError} from './errors.js';

export const ACOES_SENSIVEIS = new Set(['delegate', 'consensus', 'swarm_run', 'mission_start', 'mission_resume', 'patch_validate', 'health_check', 'verify_model']);

const ISO = /^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:\d{2})?)?$/;

export function validaEscopo(doc) {
  const erros = [];
  if (!doc || typeof doc !== 'object') return ['documento ausente ou não-objeto'];
  if (typeof doc.authorized_by !== 'string' || !doc.authorized_by.trim()) erros.push('authorized_by ausente');
  if (typeof doc.reference !== 'string' || !doc.reference.trim()) erros.push('reference ausente (contrato, ticket ou e-mail)');
  if (!Array.isArray(doc.assets) || !doc.assets.length) erros.push('assets vazio');
  if (!Array.isArray(doc.actions) || !doc.actions.length) erros.push('actions vazio');
  const janela = doc.window || {};
  for (const campo of ['from', 'to']) {
    if (typeof janela[campo] !== 'string' || !ISO.test(janela[campo])) erros.push(`window.${campo} inválido`);
  }
  if (!erros.length) {
    const de = Date.parse(janela.from);
    const ate = Date.parse(janela.to);
    if (Number.isNaN(de) || Number.isNaN(ate)) erros.push('window não é data parseável');
    else if (ate <= de) erros.push('window.to precisa ser depois de window.from');
  }
  return erros;
}

export function carregaEscopo(caminho) {
  let bruto;
  try {
    bruto = fs.readFileSync(caminho, 'utf8');
  } catch {
    throw new ToolError('authorization_required', 'scope file could not be read', {caminho: String(caminho).slice(0, 200)});
  }
  let doc;
  try {
    doc = JSON.parse(bruto);
  } catch {
    throw new ToolError('authorization_required', 'scope file is not valid JSON');
  }
  const erros = validaEscopo(doc);
  if (erros.length) throw new ToolError('authorization_required', 'scope file is invalid', {erros: erros.slice(0, 6)});
  return doc;
}

/** Alvo casa por igualdade ou prefixo de caminho — nunca por curinga implícito. */
function alvoCoberto(assets, target) {
  if (!target) return false;
  return assets.some(asset => target === asset || target.startsWith(`${asset}/`));
}

export function permiteAcao(escopo, {action, target, agora = Date.now()} = {}) {
  const de = Date.parse(escopo.window.from);
  const ate = Date.parse(escopo.window.to);
  if (agora < de || agora > ate) return {allowed: false, motivo: 'window_expired'};
  if (!escopo.actions.includes(action)) return {allowed: false, motivo: 'action_not_authorized'};
  if (!alvoCoberto(escopo.assets, target)) return {allowed: false, motivo: 'target_out_of_scope'};
  return {allowed: true, motivo: 'ok', reference: escopo.reference, authorized_by: escopo.authorized_by};
}

/**
 * Porta de entrada usada pelo dispatcher. Só olha ação sensível; o resto segue o fluxo normal.
 * Sem mecanismo configurado (nem ctx.scopePath nem env), devolve null e nada muda.
 */
export function exigeAutorizacao(toolName, ctx, {action, target, agora} = {}) {
  const caminho = ctx?.scopePath || process.env.DZ23_SCOPE_FILE;
  if (!caminho) return null;
  if (!ACOES_SENSIVEIS.has(toolName)) return null;
  const escopo = carregaEscopo(caminho);
  const decisao = permiteAcao(escopo, {action: action || toolName, target, agora});
  if (!decisao.allowed) {
    throw new ToolError('authorization_required', `scope refused: ${decisao.motivo}`, {motivo: decisao.motivo, acao: action || toolName});
  }
  return decisao;
}
