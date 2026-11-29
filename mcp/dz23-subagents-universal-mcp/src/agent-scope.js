import {ROLES} from './constants.js';
import {ToolError} from './errors.js';

/**
 * Escopo por papel de agente (B7 da MATRIX-v2.0).
 *
 * O servidor já tinha a infraestrutura de autorização por escopo: `TOOL_POLICIES` declara os escopos
 * que cada ferramenta exige e `authorize(ctx, policy)` recusa quando `ctx.scopes` não cobre. O que
 * faltava era **quem define os escopos do agente**: até aqui, quem chamava ou mandava o conjunto
 * inteiro ou nada.
 *
 * Aqui o papel vira escopo. Um `worker` nunca recebe `mission:control`, então `mission_start`,
 * `mission_pause`, `mission_cancel` e as ferramentas de lease caem na recusa que já existe — sem
 * reimplementar autorização e sem criar segundo motor de política.
 *
 * Limite honesto: o papel é declarado por quem chama (`role` no contexto), como `identity` em
 * `mission_claim`. Isso barra escalada acidental e caminho de worker que tenta controlar missão; não
 * é fronteira de autenticação contra operador malicioso, e o README não deve prometer isso.
 */
// ROLES é um array congelado: Object.keys devolveria os índices ("0","1"...), não os papéis.
const TODOS = Object.freeze([...ROLES]);

const BASE = ['provider:discover', 'memory:read', 'memory:write'];

export const ROLE_SCOPES = Object.freeze({
  // Executa trabalho, escreve memória, consulta provedor. Não controla missão, não mexe em sandbox,
  // não inventaria admin.
  worker: Object.freeze([...BASE, 'delegate:execute']),
  // Arquitetos planejam e conduzem a missão.
  architect: Object.freeze([...BASE, 'delegate:execute', 'mission:control', 'mission:lease', 'git:read', 'workspace:read']),
  backend: Object.freeze([...BASE, 'delegate:execute', 'git:read', 'workspace:read']),
  frontend: Object.freeze([...BASE, 'delegate:execute', 'git:read', 'workspace:read']),
  security: Object.freeze([...BASE, 'delegate:execute', 'git:read', 'workspace:read']),
  qa: Object.freeze([...BASE, 'delegate:execute', 'git:read', 'workspace:read']),
  devops: Object.freeze([...BASE, 'delegate:execute', 'mission:control', 'mission:lease', 'git:read', 'workspace:read', 'health:execute']),
  // Revisor não delega em nome da missão nem controla: lê e escreve parecer.
  reviewer: Object.freeze(['provider:discover', 'memory:read', 'memory:write', 'git:read', 'workspace:read']),
});

if (Object.keys(ROLE_SCOPES).length !== TODOS.length) {
  throw new Error('ROLE_SCOPES precisa cobrir exatamente os papéis de ROLES');
}
for (const papel of TODOS) {
  if (!ROLE_SCOPES[papel]) throw new Error(`papel sem escopo declarado: ${papel}`);
}

/** Papéis conhecidos; qualquer outro valor é erro de uso, não "worker por omissão". */
export function papelValido(role) {
  return typeof role === 'string' && Object.hasOwn(ROLE_SCOPES, role);
}

/**
 * Converte o papel declarado em `ctx.scopes`. Sem papel, devolve null e a autorização existente
 * segue como estava (caminho do operador, que já manda os próprios escopos ou nenhum).
 */
export function escoposDoPapel(role) {
  if (role === undefined || role === null) return null;
  if (!papelValido(role)) throw new ToolError('invalid_role', `unknown agent role: ${String(role).slice(0, 32)}`);
  return new Set(ROLE_SCOPES[role]);
}

/** Negação explícita antes de chegar à ferramenta: mensagem que diz o que faltou. */
export function exigePapelParaEscopo(role, policy) {
  const faltando = policy.scopes.filter(scope => !ROLE_SCOPES[role]?.includes(scope));
  if (faltando.length) throw new ToolError('permission_denied', `role ${role} lacks ${faltando.join(', ')}`);
}
