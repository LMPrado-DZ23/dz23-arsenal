# Homologação individual — ADENDO 02

> Gerado por `scripts/gera-homologacao.py` a partir de
> `docs/homologacao-individual.json` (que registra o instante da coleta). **Não editar à mão.**

## Cobertura e sucesso, medidos separadamente

| Categoria | Componentes | Registros | PASS | PARTIAL | FAIL | N/A | BLOCKED |
|---|---|---|---|---|---|---|---|
| skills | 20 | 88 | 86 | 2 | 0 | 0 | 0 |
| mcp_ferramentas | 24 | 36 | 34 | 0 | 0 | 2 | 0 |
| nucleo | — | 5 | 4 | 1 | 0 | 0 | 0 |
| behavioral | 6 | 6 | 6 | 0 | 0 | 0 | 0 |
| fontes | 28 | 28 | 0 | 0 | 0 | 28 | 0 |

**Skills homologadas (20):** `dz23-autonomous-improvement-ultimate`, `dz23-backend-data-architect`, `dz23-codebase-cartographer`, `dz23-devops-cloud-deployer`, `dz23-e2e-browser-verifier`, `dz23-penteste`, `dz23-performance-scalability-engine`, `dz23-postgres-prod-preflight`, `dz23-project-governance`, `dz23-reverse-engineer-anything`, `dz23-spec-to-system-engine`, `dz23-ultimate-pro-max`, `prune-tests`, `replica-brand`, `replica-diff`, `replica-entrepreneur`, `replica-launch`, `replica-recon`, `untangle-codebase`, `web-design-guidelines`

## O que ainda não foi executado

- cenário comportamental por skill instrucional com LLM real (só estrutural e determinístico aqui)
- todas as 24 ferramentas MCP com chamada válida de efeito (só leitura segura foi exercitada)
- missão completa com provedor real (custo e credencial)
- cancelamento e retomada com worker vivo
- iOS, host Linux nativo, GPU como workload

Fonte catalogada entra como `N/A` com justificativa — não há código nosso para rodar, e
isso não remove o requisito do denominador.

## Registros por categoria

### skills — 88 registro(s), 2 não-PASS

| ID | Estado | Esperado | Observado |
|---|---|---|---|
| `SK-dz23-spec-to-system-engine-SCRIPTS` | PARTIAL | exit 0 | INVALID arquivo não encontrado: --help  |
| `SK-dz23-spec-to-system-engine-SCRIPTS` | PARTIAL | exit 0 | INVALID arquivo não encontrado: --help  |

### mcp — 36 registro(s), 0 não-PASS

Todos os registros desta categoria PASS.

### core — 5 registro(s), 1 não-PASS

| ID | Estado | Esperado | Observado |
|---|---|---|---|
| `CORE-MISSAO-INEXISTENTE` | PARTIAL | erro de domínio ou null explícito | {"erro":null,"isError":false,"state":"ausente","comando":"tools/call mission_sta |

### behavioral — 6 registro(s), 0 não-PASS

Todos os registros desta categoria PASS.

### fontes — 28 registro(s), 0 não-PASS

Todos os registros desta categoria PASS.
