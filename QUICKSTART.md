# Quick start — 5 minutos

## 1. Requisitos mínimos

Python ≥ 3.10 e Git. Nada mais é obrigatório para instalar as skills.

```bash
python --version && git --version
```

## 2. Clone e diagnóstico

```bash
git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git
cd dz23-arsenal
python scripts/dz23-install.py doctor
```

Você verá algo como:

```
PRESENT_OK     Python                    3.12.10
PRESENT_OK     Git                       2.56.0
PRESENT_OK     Docker CLI                29.9.3
MISSING        PostgreSQL client
NEEDS_AUTH     Qwen Code                 0.28.0
```

`MISSING` não impede o uso das skills que não dependem daquele programa. Cada skill declara suas
dependências e recusa com `BLOCKED_BY_EXTERNAL_DEPENDENCY` quando falta o que ela precisa.

## 3. Plano e instalação

```bash
python scripts/dz23-install.py install --dry-run   # veja o que seria feito
python scripts/dz23-install.py install             # instala em ~/.agents/skills
```

## 4. Verificação

```bash
python scripts/dz23-install.py doctor --deep   # ambiente + handshake do MCP
python scripts/quality-gate.py                 # 125 checks offline (~8 min)
```

## 5. Primeira capacidade

Escolha uma skill pelo problema, não pelo nome:

| Problema | Skill | Comando de consulta |
|---|---|---|
| organizar um projeto grande | `dz23-project-governance` | leia `skills/dz23-project-governance/SKILL.md` |
| especificar antes de codar | `dz23-spec-to-system-engine` | `python skills/dz23-spec-to-system-engine/scripts/check_gherkin.py arquivo.feature` |
| revisar migração de banco | `dz23-backend-data-architect` | `python skills/dz23-backend-data-architect/scripts/consulta-backend.py --help` |
| comparar clone com o original | `replica-diff` | `python skills/replica-diff/scripts/parity.py matriz.csv` |
| revisar UI e acessibilidade | `web-design-guidelines` | `python skills/web-design-guidelines/scripts/consulta-web.py listar` |

## 6. Usar com seu harness

| Harness | Como as skills aparecem |
|---|---|
| Claude Code | `~/.claude/skills` (diretório próprio; ver `docs/harness-matriz.md`) |
| Codex | `~/.agents/skills` (alvo universal) |
| DeepSeek Harness | `~/.agents/skills` |
| Cursor | diretório próprio — `NOT_TESTED` |

Se o seu harness não estiver na lista, leia `docs/harness-integration.md` antes de assumir suporte.

## 7. Se algo der errado

- Dependência ausente: [DEPENDENCIES.md](DEPENDENCIES.md)
- Erro de PATH, Docker, browser, autenticação: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- Quer desfazer: `python scripts/dz23-install.py rollback`
- O que **não** está provado: [LIMITATIONS.md](LIMITATIONS.md)
