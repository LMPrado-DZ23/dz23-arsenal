/**
 * contracts.js — contrato tipado e versionado do núcleo (A1 da MATRIX-v2.0).
 *
 * O servidor tinha validação pontual (ID_PATTERN, validatePlan), mas nenhum contrato versionado do
 * objeto que atravessa as camadas: a missão. Sem contrato, um estado corrompido em disco volta como
 * resposta plausível — e "corrupção de evidências" é falha crítica no mandato.
 *
 * Aqui o contrato é dado (`CONTRATOS`), com versão, e o validador é próprio: o pacote declara zero
 * dependências externas, então trazer um validador de JSON Schema seria quebrar essa promessa. O
 * subconjunto aceito é pequeno e explícito (type, required, enum, properties, items, min/max).
 */
import {ToolError} from './errors.js';

export const CONTRACT_VERSION = '1.0.0';

// Vocabulário real de mission-manager.js:9 (TERMINAL/ACTIVE) + status de harness (ativos/parciais).
// Enum que não cobre o estado real só produz falso positivo: a validação tem de conhecer o domínio.
const STATUS_MISSAO = [
  'queued', 'running', 'iteration_completed', 'paused', 'completed', 'awaiting_acceptance',
  'failed', 'failed_safe', 'cancelled', 'deadline_exceeded', 'resumed', 'orphaned',
  'active', 'partial', 'blocked', 'done',
];

/** Contrato do retrato de missão que atravessa memória → status → handoff. */
export const CONTRATO_MISSAO = Object.freeze({
  versao: CONTRACT_VERSION,
  schema: {
    type: 'object',
    required: ['project_id', 'mission_id', 'status'],
    properties: {
      project_id: {type: 'string', minLength: 1, maxLength: 120},
      mission_id: {type: 'string', minLength: 1, maxLength: 120},
      status: {type: 'string', enum: STATUS_MISSAO},
      sequence: {type: 'integer', minimum: 0},
      goal: {type: 'string'},
      next_action: {type: 'string'},
      checkpoint_at: {type: 'string'},
      counts: {type: 'object'},
      tests: {type: 'object'},
    },
  },
});

function tipoDe(valor) {
  if (valor === null) return 'null';
  if (Array.isArray(valor)) return 'array';
  if (Number.isInteger(valor)) return 'integer';
  return typeof valor;
}

/** Valida contra o subconjunto suportado. Devolve lista de erros (vazia = válido). */
export function valida(schema, valor, caminho = '') {
  const erros = [];
  const onde = caminho || '(raiz)';

  if (schema.type) {
    const real = tipoDe(valor);
    const esperado = schema.type === 'number' ? ['number', 'integer'] : [schema.type];
    if (!esperado.includes(real)) erros.push({caminho: onde, regra: 'type', esperado: schema.type, real});
  }
  if (schema.enum && !schema.enum.includes(valor)) {
    erros.push({caminho: onde, regra: 'enum', esperado: schema.enum, real: valor});
  }
  if (typeof valor === 'string') {
    if (schema.minLength !== undefined && valor.length < schema.minLength) erros.push({caminho: onde, regra: 'minLength', esperado: schema.minLength, real: valor.length});
    if (schema.maxLength !== undefined && valor.length > schema.maxLength) erros.push({caminho: onde, regra: 'maxLength', esperado: schema.maxLength, real: valor.length});
  }
  if (typeof valor === 'number' && schema.minimum !== undefined && valor < schema.minimum) {
    erros.push({caminho: onde, regra: 'minimum', esperado: schema.minimum, real: valor});
  }
  if (tipoDe(valor) === 'object') {
    for (const campo of schema.required || []) {
      if (valor[campo] === undefined) erros.push({caminho: `${onde}.${campo}`, regra: 'required'});
    }
    for (const [campo, sub] of Object.entries(schema.properties || {})) {
      if (valor[campo] !== undefined) erros.push(...valida(sub, valor[campo], `${onde}.${campo}`));
    }
  }
  if (Array.isArray(valor) && schema.items) {
    valor.forEach((item, i) => erros.push(...valida(schema.items, item, `${onde}[${i}]`)));
  }
  return erros;
}

/**
 * Valida o retrato de missão e falha fechado: estado corrompido não vira resposta plausível.
 * O erro carrega os caminhos e regras violados, sem ecoar o conteúdo do estado.
 */
export function exigirRetratoValido(retrato) {
  const erros = valida(CONTRATO_MISSAO.schema, retrato);
  if (erros.length) {
    throw new ToolError('invalid_contract', `mission snapshot violates contract ${CONTRACT_VERSION}`, {
      versao: CONTRACT_VERSION, campos: erros.slice(0, 8).map(e => `${e.caminho}:${e.regra}`),
    });
  }
  return retrato;
}
