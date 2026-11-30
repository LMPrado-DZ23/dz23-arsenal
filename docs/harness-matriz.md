# Matriz harness × capacidade — instalado, configurado, descoberto, exercitado

> **Quatro estados diferentes, medidos separadamente.** "Instalado" não é "configurado"; "configurado"
> não é "descoberto"; "descoberto" não é "exercitado". Este documento existe para não vender um pelo
> outro.
>
> Medido em 2026-11-30 nesta máquina (Windows 11). Onde a coluna é `NOT_TESTED`, é ausência de medição,
> não hipótese de funcionamento.

## Harnesses na máquina

| Harness | Presente | Alvo de skills | Config MCP | Estado |
|---|---|---|---|---|
| **DeepSeek Harness (DSH)** | sim | `~/.agents/skills` (convenção universal) | perfil do DSH | **exercitado** — skills instaladas e usadas nesta sessão |
| **Codex CLI** | sim (`~/.codex/config.toml`, `auth.json`) | `~/.agents/skills` | `[mcp_servers.*]` | **instalado** · configuração do Arsenal **não exercitada** |
| **Claude Code** | sim (`~/.claude.json`, `~/.claude/skills` com 123 entradas) | `~/.claude/skills` (diretório próprio) | `mcpServers` | **instalado** · configuração do Arsenal **não exercitada** |
| **Gemini CLI** | diretório presente | próprio | próprio | **NOT_TESTED** |
| **Qwen Code** | diretório presente | próprio / `~/.agents/skills` | próprio | **NOT_TESTED** |
| **OpenCode** | diretório presente | próprio | `mcp` | **NOT_TESTED** |
| **Cursor** | diretório presente | próprio | próprio | **NOT_TESTED** |
| **Copilot CLI** | não medido | — | — | **NOT_TESTED** |
| **Kimi** | não medido | — | — | **NOT_TESTED** |
| **Pi** | não medido | — | — | **NOT_TESTED** |

`~/.agents/skills` tinha **122 diretórios** no momento da medição — não são só os 20 do Arsenal:
outras coleções usam o mesmo alvo universal. O instalador do Arsenal registra o que instalou em
`~/.agents/skills/.dz23-install-manifest.json` e o `audit-zips.py` confere **20/20 em dia, 0 divergentes**.

## Capacidades do Arsenal por harness

| Capacidade | DSH | Codex | Claude Code | Outros |
|---|---|---|---|---|
| 20 skills (`~/.agents/skills`) | **descoberto + exercitado** | **descoberto** (mesmo diretório) | **não** — usa `~/.claude/skills`, que não recebeu esta instalação | NOT_TESTED |
| Núcleo MCP (24 ferramentas) | **exercitado** (handshake + chamada real) | não configurado | não configurado | — |
| `refsrv-memory` (terceiro, stdio) | **exercitado** (leitura; escrita recusada) | — | — | — |
| DeepWiki / Context7 (HTTP) | **exercitado** (leitura) | — | — | — |
| Gateway MCP | **exercitado** (autoteste + chamada) | — | — | — |
| Bundle 88 agentes | **exercitado** (perfis carregados nesta sessão) | — | — | — |
| Doctor / Installer | **exercitado** (20/20 instaladas) | — | — | — |

## O que cada estado significa

| Estado | Critério |
|---|---|
| **instalado** | binário/arquivo presente e executável; o doctor confirma versão |
| **configurado** | harness aponta para o servidor/skill (entrada de config existente e válida) |
| **descoberto** | o harness **lista** a capacidade na própria interface (tools/skills visíveis) |
| **exercitado** | uma chamada real foi feita e devolveu resultado verificável, com evidência em `docs/evidence/` |

## Receitas de configuração

As receitas por harness (DSH, Codex, Claude Code, Gemini/Qwen, OpenCode, Cursor/Copilot) estão em
[`docs/harness-integration.md`](harness-integration.md). Elas são **propostas verificadas de formato**,
não instalação automática: o Arsenal não edita configuração de harness sem backup e autorização.

## Limite desta matriz

- Cobre **uma máquina**. Em outra máquina, os estados precisam ser remedidos com
  `python scripts/dz23-install.py doctor --json`.
- "Descoberto" para Codex significa que ele lê o mesmo `~/.agents/skills` medido; para Claude Code,
  significa que `~/.claude/skills` existe como diretório próprio com 123 entradas. **Não** significa que eu
  tenha aberto cada harness e conferido a listagem nesta rodada.
- Nenhuma capacidade ofensiva é configurada por padrão em nenhum harness.
