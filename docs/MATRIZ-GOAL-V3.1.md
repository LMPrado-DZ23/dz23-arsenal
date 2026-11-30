# Matriz consolidada — DZ23 Arsenal GOAL MASTER V3.1 Enterprise

> **Este documento é a resposta direta ao pedido de fechamento.** Cada linha diz o que existe, onde
> está, como foi provado e o que **não** foi provado. Gate verde **não** significa item aprovado; a
> coluna "Evidência" é o que vale.
>
> Medido em 2026-11-30 no commit `8a16b6d` (gate 140/140, log `docs/evidence/gate-20261130T090016Z.log`).
> O inventário é regenerado a cada checkpoint; números abaixo vêm de `docs/inventario-publico.json`.
> CI: execuções `quality`, `provas`, `gitleaks` e `codeql` verdes em `e66ca3b` (ids em `docs/execution-state.json`).

## Legenda

`PASS` comprovado por execução ou evidência verificável · `PARTIAL` existe e funciona, mas cobre só parte
do requisito · `FAIL` não atende · `BLOCKED` depende de credencial/autorização do proprietário ·
`NOT_TESTED` existe sem prova.

---

## 1. Context Intelligence Engine — **PASS**

| | |
|---|---|
| Arquivo | `scripts/dz23-context.py` |
| Check | `contexto:autoteste` (gate) |
| O que faz | resolve versão pelo lockfile, lê documentação local, cache com TTL por versão, filtro de injeção, fallback `FALLBACK_NECESSARIO` quando a fonte não está disponível |
| Evidência | autoteste no gate 140/140 · `docs/integration-map.md` |
| Não prova | qualidade da documentação externa em si; Context7 é provedor **opcional** |

## 2. Context7 e DeepWiki — **PASS (somente leitura)**

| | |
|---|---|
| Evidência | [`docs/evidence/integracoes/deepwiki-context7-20261129.json`](evidence/integracoes/deepwiki-context7-20261129.json) |
| Medido | DeepWiki `read_wiki_structure` respondeu; Context7 `resolve-library-id` respondeu (5 entradas React) |
| Limite | ambos via gateway com allowlist de leitura; sem escrita; Context7 sem chave tem taxa reduzida |

## 3. Universal MCP Gateway — **PASS**

| | |
|---|---|
| Arquivo | `scripts/dz23-gateway.py` · allowlist `docs/mcp-servers.json` |
| Checks | `gateway:autoteste`, `gateway:chamada` |
| Provas | handshake + `tools/list`; **chamada real** `list_models`; HTTP com guarda SSRF (loopback só com flag, privado/169.254.169.254 sempre recusados, redirect e credencial-na-URL recusados); **4 modos de falha** (sai no init, sai na chamada, pendura, lixo) detectados sem pendurar; **circuit breaker** 3 falhas/300 s; teto de 64 KB |
| Evidência | `docs/evidence/integracoes/falhas-servidor-20261129.json`, `circuito-isolamento-20261129.json`, `refsrv-memory-20261129.json` |

## 4. Sandbox Runtime — **PASS (Docker local)** · E2B **BLOCKED**

| | |
|---|---|
| Arquivo | `scripts/dz23-sandbox.py` |
| Check | `sandbox:contrato` (gate, sem Docker) · `--autoteste` com **10 casos reais** de container (local) |
| Política | `--network none`, `--read-only`, `--cap-drop ALL`, `user 65534`, limites de CPU/RAM/pids, tmpfs, timeout e limpeza; recusa montar home, socket Docker e diretórios de credencial |
| Bloqueio | **E2B remoto** exige conta/chave do proprietário — não testado |

## 5. Persistent Memory Engine — **PASS**

| | |
|---|---|
| Arquivo | `scripts/dz23-memory.py` · check `memoria:autoteste` |
| O que faz | `list`, `stats`, `resumo` (extrativo, determinístico, com proveniência), `export`, `purge --antes-de` (manifesto de auditoria antes), `dedup` (só byte-idêntico) |

## 6. Capability Router — **PASS**

| | |
|---|---|
| Arquivos | `scripts/dz23-capabilities.py` · `docs/capacidades.json` (**29** capacidades) |
| Checks | `capacidades:check` (determinismo), `capacidades:autoteste` |
| O que faz | roteador determinístico com aliases PT/EN, stopwords, boost de frase; `gerar --check` falha se o catálogo divergir |

## 7. Integration Hub — **PASS (mapa) / PARTIAL (execução)**

| | |
|---|---|
| Arquivos | `docs/integration-map.md`, `catalog/catalog.json` (**42** fontes), `docs/fontes-externas.json` (**39**) |
| Provas | 4 integrações exercitadas de verdade: DeepWiki (leitura), Context7 (leitura), `@modelcontextprotocol/server-memory` 2.2.2 (leitura; escrita recusada), CLI-Anything (`cli-anything-mermaid` criou projeto e devolveu JSON) |
| Limite | "catálogo não é integração": das 39 fontes, **4** foram exercitadas; as demais são referência catalogada |

## 8. Environment Doctor — **PASS**

| | |
|---|---|
| Arquivo | `scripts/dz23-doctor.py` · checks `doctor:autoteste` |
| O que faz | 8 classificações, **10 perfis** (`minimal`, `developer`, `enterprise`, `multiagent`, `design`, `mobile`, `security-defensive`, `research`, `local-ai`, `full`), `--plan --perfil`, `--json`, `--deep`, RAM/VRAM medidos, detecção por presença de arquivo (sem abrir credencial) |

## 9. Smart Installer — **PASS**

| | |
|---|---|
| Arquivo | `scripts/dz23-install.py` · checks `install:autoteste`, `instalacao:conteudo` |
| Provas | 11 casos de autoteste: plano somente leitura, aprovação parcial, verificação por hash, reparo, retomada com revalidação de diretório, lock fresco bloqueia, lock órfão >900 s assumido; **20/20 skills instaladas em dia, 0 divergentes** nesta máquina |

## 10. Multiagent Engine — **PASS**

| | |
|---|---|
| Arquivos | `bundle/dz23-dsh-agency/` (**88 perfis**) · `mcp/dz23-subagents-universal-mcp/` (**24** ferramentas) |
| Checks | `bundle:consistencia`, `bundle:tamanho`, `bundle:agents-sincronizados`, `mcp:subagents-selftest` (**337 testes**), `mcp:pentagi-selftest` |
| Prova | suíte própria do núcleo 337/337, com 16 execuções limpas pós-correção de flake |

## 11. Análise e absorção das 38 referências — **PASS**

| | |
|---|---|
| Antes | 29 fontes em `docs/fontes-externas.json` |
| Agora | **39** = 38 do GOAL + `HKUDS/CLI-Anything` (fonte anterior que o GOAL manda **preservar**) |
| Como | metadados reais via GitHub API (licença, arquivamento, fork, último push, estrelas), nenhuma fonte antiga removida |
| Ressalva honesta | `modelcontextprotocol/servers` vem com `NOASSERTION` (sem licença declarada no `LICENSE`); `e2b-dev/mcp-server` está **ARQUIVADO** — ambos registrados como tal, não como "ativos" |

## 12. Avaliação dos 17 endpoints MCP — **PARTIAL / NOT_TESTED**

| | |
|---|---|
| Configurados com allowlist | **5** servidores em `docs/mcp-servers.json`: `dz23-subagents`, `pentagi` (BLOCKED, sem build), `deepwiki`, `context7`, `refsrv-memory` |
| Exercitados | **4** (núcleo, DeepWiki, Context7, server-memory) |
| Não testados | os demais endpoints do inventário GOAL (GitHub MCP, E2B, Apify, Desktop Commander, mobile-mcp, mcp-memory-service, OmniBridge…) — cada um exige conta, chave ou app |
| Evidência | `docs/evidence/integracoes/*.json` |

## 13. Dez perfis de instalação — **PASS**

`PERFIS` em `scripts/dz23-doctor.py:61` tem exatamente **10** entradas, incluindo `full` (todos os detectados). `doctor --plan --perfil <x>` resolve dependências sem instalar.

## 14. BASE MASTER V3 — **PASS**

`prompts/BASE_MASTER_v3.md` — 41.029 bytes, sha256 **`83158ff03a9afdf8…`**, igual ao hash exigido no complemento de publicação V3.1.

## 15. Homologação individual das capacidades — **PASS com limites declarados**

| | |
|---|---|
| Base | `docs/homologacao-individual.json` (5 categorias: skills, mcp, core, behavioral, fontes) |
| Evals | **200/210 (95,2%)** registradas · **132** julgados por **agente identificado** (10 lotes em `eval-harness/julgamentos/`, cada veredito com evidência literal), que **não** é revisor humano independente · **18** controles negativos rejeitados |
| Restante | **10 casos de `dz23-penteste` → `BLOCKED`** (exigem alvo autorizado e escopo por escrito) |
| Matriz de certificação | `docs/certification.json` (MATRIX-v2.0, 47 requisitos binários) — 100/100 **no perfil homologado**, com os limites de `LIMITATIONS.md` |

---

## Provas de execução real (o que não é julgamento)

| Verificador | Execução | Resultado |
|---|---|---|
| quality gate | `python scripts/quality-gate.py` | **140/140**, exit 0 (Ubuntu + Windows no CI) |
| preflight Postgres | `scripts/prova-preflight-postgres.py` | Postgres 16 real: **2 FAIL → 0 FAIL**, 1 MANUAL |
| E2E DOM | `scripts/prova-e2e-local.py` | Chromium: **6/6** defeitos detectados |
| E2E fluxo | `scripts/prova-e2e-backend.py` | backend real: **9/9** passos, 404 entre tenants |
| reverse engineering | uImage sintético | CRC de header e dados **OK** |
| release/PyPI | workflow OIDC | `dz23arsenal` **1.8.0** publicado e instalado |
| iOS | workflow macOS | compila, empacota e assina **ad-hoc**; distribuição **BLOCKED** |

## Bloqueios restantes — todos do proprietário

| # | Item | Bloqueio | O que destrava |
|---|---|---|---|
| B1 | Assinatura iOS de distribuição | conta Apple Developer + certificado `.p12` + provisioning | 5 secrets no GitHub; workflow `ios-sign-distribution.yml` já pronto |
| B2 | `dz23-penteste` (10 evals) | alvo autorizado + escopo por escrito | autorização formal com alvo e janela |
| B3 | Supabase específico (anon/authenticated, PostgREST) | projeto + chaves | projeto descartável + DSN read-only |
| B4 | 12 endpoints MCP restantes | conta/chave/app por serviço | credencial de teste por serviço |
| B5 | E2B remoto | conta E2B | chave de sandbox |

## Conclusão

**Todos os requisitos executáveis sem credencial externa estão comprovados** — **13 dos 15 itens em
`PASS`** (11 plenos + 2 com limites declarados: Sandbox sem E2B e Homologação com 10 evals bloqueadas),
**2 em `PARTIAL`** (Integration Hub e endpoints MCP, por escopo de execução), **0 `FAIL`**, e
**10 evals em `BLOCKED`** por falta de alvo autorizado.

Isto **não é 100/100 universal**: é o máximo demonstrável com o ambiente atual, com cada lacuna
nomeada e atribuída. A matriz de 47 requisitos (`docs/certification.json`) está 100/100 **no perfil
homologado**; fora dele, valem os bloqueios acima.
