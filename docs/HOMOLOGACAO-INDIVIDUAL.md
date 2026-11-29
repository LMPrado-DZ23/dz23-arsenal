# Homologação individual — ADENDO 02

> Gerado por `scripts/gera-homologacao.py` a partir de
> `docs/homologacao-individual.json` (que registra o instante da coleta). **Não editar à mão.**

## Cobertura e sucesso, medidos separadamente

| Categoria | Componentes | Registros | PASS | PARTIAL | FAIL | N/A | BLOCKED |
|---|---|---|---|---|---|---|---|
| skills | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mcp_ferramentas | 24 | 36 | 34 | 0 | 0 | 2 | 0 |
| nucleo | — | 5 | 4 | 1 | 0 | 0 | 0 |
| fontes | 28 | 28 | 0 | 0 | 0 | 28 | 0 |

**Skills homologadas (0):** 

## O que ainda não foi executado

- cenário comportamental por skill instrucional com LLM real (só estrutural e determinístico aqui)
- todas as 24 ferramentas MCP com chamada válida de efeito (só leitura segura foi exercitada)
- missão completa com provedor real (custo e credencial)
- cancelamento e retomada com worker vivo
- iOS, host Linux nativo, GPU como workload

Fonte catalogada entra como `N/A` com justificativa — não há código nosso para rodar, e
isso não remove o requisito do denominador.

## Registros por categoria

### skills — 0 registro(s), 0 não-PASS

Todos os registros desta categoria PASS.

### mcp — 36 registro(s), 0 não-PASS

Todos os registros desta categoria PASS.

### core — 5 registro(s), 1 não-PASS

| ID | Estado | Esperado | Observado |
|---|---|---|---|
| `CORE-MISSAO-INEXISTENTE` | PARTIAL | erro de domínio ou null explícito | {"erro":null,"isError":false,"state":"ausente","comando":"tools/call mission_sta |

### fontes — 28 registro(s), 0 não-PASS

Todos os registros desta categoria PASS.
