# dz23-arsenal

**20 skills (12 próprias + 8 incorporadas), 2 MCPs e 1 bundle de 88 agentes** para agentes de IA que trabalham em engenharia de software. Cada capacidade vem com verificador, evidência e limites declarados — não com promessa.

`140 checks` no quality gate · `39` fontes catalogadas · `10` prompts · `210` casos de eval declarados

## O que é isto

Não é um framework nem uma coleção de prompts soltos. É um arsenal com três camadas:

1. **Skills** — capacidades com `SKILL.md`, referências, scripts executáveis e evals.
2. **Núcleo de orquestração** — MCP com DAG, deadline, retry/backoff, memória e isolamento.
3. **Verificadores** — quality gate offline que reprova documentação, contrato e evidência.

## Público

- Quem usa agentes de código (Claude Code, Codex, DeepSeek Harness, Cursor) e quer capacidades com teste.
- Quem precisa de auditoria, governança e evidência, não de "IA que faz tudo".
- Quem vai manter o repositório: tudo aqui é legível, versionado e verificável.

## Instalar pelo PyPI (pacote `dz23arsenal`)

O mesmo código do repositório, empacotado com skills, prompts, MCP e scripts:

```bash
pip install dz23arsenal        # wheel publicado por Trusted Publishing (OIDC, sem token)
dz23 version                   # versão + raiz de dados + quantidade de skills
dz23 doctor                    # diagnóstico somente leitura
dz23 doctor --plan --perfil developer
dz23 capabilities rota "revisar migracao de banco"
```

O CLI é uma casca fina: cada comando chama o verificador original empacotado e **preserva o
exit code**. Nada é reimplementado para o PyPI — o que roda lá é o mesmo código do repo.

## Quick start a partir do repositório

```bash
git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git
cd dz23-arsenal
python scripts/dz23-install.py doctor        # diagnóstico, somente leitura
python scripts/dz23-install.py install --dry-run   # plano, sem efeito
python scripts/dz23-install.py install       # instala as skills aprovadas
python scripts/quality-gate.py               # 125 checagens offline
```

## Instalação assistida por IA (copie e cole)

```text
Instale o DZ23 Arsenal a partir do repositório oficial. Leia AGENTS.md e INSTALL.md.
Execute diagnóstico somente leitura, identifique dependências ausentes e incompatíveis,
apresente plano com origem/versão/privilégios/custo e solicite minha autorização antes de
instalar. Preserve programas existentes. Instale apenas o aprovado, configure meu harness,
teste cada capacidade selecionada e entregue relatório com limitações e rollback.
```

O contrato completo (doctor → plano → consentimento → apply → verify → rollback) está em [INSTALL.md](INSTALL.md) e [AGENTS.md](AGENTS.md).

## Arquitetura

```mermaid
flowchart LR
  U[Usuário] --> H[Harness]
  H --> S[Skills: 20]
  H --> M[MCP dz23-subagents]
  M --> P[Provedores / CLIs]
  M --> D[(Memória por projeto)]
  S --> V[Verificadores]
  M --> V
  V --> G[Quality gate: 125 checks]
  G --> E[Evidência versionada]
```

### Catálogo de skills

| Skill | Versão | Tipo | Descrição e gatilhos |
|---|---|---|---|
| [`dz23-autonomous-improvement-ultimate`](skills/dz23-autonomous-improvement-ultimate/SKILL.md) | 2.2.0 | própria | Orquestra objetivos /goal em ciclos autônomos e verificáveis de auditoria, diagnóstico de causa raiz, implementação, testes, revisão adversarial, correção e reteste. Usar em desenvolvimento, depuração, refatoração, QA e  |
| [`dz23-backend-data-architect`](skills/dz23-backend-data-architect/SKILL.md) | 1.1.2 | própria | Skill de engenharia de backend, banco de dados, contratos de API, migrações seguras, multi-tenancy, segurança de aplicação e observabilidade. Ative ao criar, revisar, refatorar ou depurar serviços, endpoints, schemas, mi |
| [`dz23-codebase-cartographer`](skills/dz23-codebase-cartographer/SKILL.md) | 1.2.0 | própria | Engenharia de contexto e mapeamento de codebase: transforma um repositório desconhecido em mapa verificável antes de qualquer mudança — topologia, entry points, grafo real de dependências, fluxo de dados, convenções do r |
| [`dz23-devops-cloud-deployer`](skills/dz23-devops-cloud-deployer/SKILL.md) | 1.3.0 | própria | DevSecOps, containers e deploy autônomo com evidência: imagem mínima e reproduzível, pipeline com gates, configuração e segredos por ambiente, identidade sem chave estática, deploy progressivo (blue-green/canary), rollba |
| [`dz23-e2e-browser-verifier`](skills/dz23-e2e-browser-verifier/SKILL.md) | 1.2.0 | própria | Automação de testes E2E com browser real (Playwright + cross-browser). Verifica fluxos críticos de UI, captura evidências (screenshot, vídeo, trace, network, console), audita acessibilidade (axe + WCAG 2.2 AA) e emite ve |
| [`dz23-penteste`](skills/dz23-penteste/SKILL.md) | 0.1.0 | própria | - Governança e triagem de avaliações de segurança autorizadas com seleção dos motores PentAGI, ARTEX, RAPTOR e REA; valida escopo, aprovações e evidências. |
| [`dz23-performance-scalability-engine`](skills/dz23-performance-scalability-engine/SKILL.md) | 1.3.4 | própria | Plano cirúrgico de otimização de performance e escalabilidade em 4 camadas — Frontend/Interface (UX e renderização), Comunicação/Rede (APIs e fluxos), Backend/Banco (arquitetura) e Infraestrutura/Deploy (DevOps e observa |
| [`dz23-postgres-prod-preflight`](skills/dz23-postgres-prod-preflight/SKILL.md) | 1.2.0 | própria | - Auditoria de pré-produção para Postgres e Supabase: 10 gates de segurança e integridade que a IA costuma deixar passar (RLS sem FORCE, statement_timeout ausente, search_path mutável, constraints fora do banco, view exp |
| [`dz23-project-governance`](skills/dz23-project-governance/SKILL.md) | 1.0.0 | própria | Govern L1-L3 project work with a decision gate, evidence-based planning, architecture, execution, verification, and a panel derived from the canonical plan. |
| [`dz23-reverse-engineer-anything`](skills/dz23-reverse-engineer-anything/SKILL.md) | 1.2.0 | própria | Engenharia reversa de binários nativos e firmware com motor próprio em Python puro (zero dependências, offline): parser de U-Boot uImage com CRC, tabela de partição ESP com MD5, UF2 com reconstrução, FIT/Devicetree, Inte |
| [`dz23-spec-to-system-engine`](skills/dz23-spec-to-system-engine/SKILL.md) | 1.3.0 | própria | Transforma pedido, ideia ou documento em especificação executável e plano de construção: requisitos verificáveis, critério de aceite, decomposição em fatias verticais, contratos de interface antes de paralelizar, riscos/ |
| [`dz23-ultimate-pro-max`](skills/dz23-ultimate-pro-max/SKILL.md) | 2.2.6 | própria | Skill de direção de arte premium, UX, frontend, arquitetura de interface, segurança, acessibilidade, performance, QA visual e entrega verificável para sites, SaaS, CRM, ERP, B-3PO, desktop e mobile. Ative ao criar, revis |
| [`prune-tests`](skills/prune-tests/SKILL.md) | 1.0.0 | incorporada | Poda todo teste que não guarda comportamento. Uma suíte cheia de testes que não falham numa regressão (ou que falham sem regressão) custa manutenção e dá falsa confiança: o agente confia num verde que não prova nada. Dia |
| [`replica-brand`](skills/replica-brand/SKILL.md) | 1.0.0 | incorporada | Nomeia e rebranda um clone de app para ser o do próprio usuário: candidatos a nome com as checagens de trademark, domínio, loja e handle a rodar; uma paleta nova conferida para contraste; um brief de logo; um guia de voz |
| [`replica-diff`](skills/replica-diff/SKILL.md) | 1.0.0 | incorporada | Compara um clone contra o app original: um score de paridade de features a partir da matriz (pesado por must/should/could) com a lista do que falta em ordem de construção, mais um diff de layout por screenshot que ignora |
| [`replica-entrepreneur`](skills/replica-entrepreneur/SKILL.md) | 1.0.0 | incorporada | Pesquisa o app que está sendo clonado e lê o que os usuários reais dizem em avaliações públicas (App Store, Google Play, G2, Capterra, Trustpilot, Reddit, Hacker News, o board de feature-request dele), ranqueia o que ode |
| [`replica-launch`](skills/replica-launch/SKILL.md) | 1.0.0 | incorporada | Escreve o lançamento de um clone: a landing page construída sobre o ângulo de posicionamento, o preço fixado contra o preço público do original e as reclamações dos usuários, e a listagem de App Store e Google Play confe |
| [`replica-recon`](skills/replica-recon/SKILL.md) | 1.0.0 | incorporada | Engenharia reversa black-box de um app em um mapa de recon: inventário de telas, fluxos de usuário, lista de componentes, modelo de dados inferido e matriz de features — a partir de páginas públicas, screenshots, listage |
| [`untangle-codebase`](skills/untangle-codebase/SKILL.md) | 1.0.0 | incorporada | Desembaraça um codebase inteiro num passe só, para que agentes que trabalham nele leiam menos por mudança, quebrem menos sem perceber e depurem mais rápido. Diagnóstico estrutural por "estas peças mudam juntas?": catalog |
| [`web-design-guidelines`](skills/web-design-guidelines/SKILL.md) | 1.0.0 | incorporada | Revisa código de UI contra as Web Interface Guidelines (104 regras em 17 categorias: acessibilidade, foco, formulários, animação, tipografia, performance, dark mode, i18n, hidratação, anti-padrões e mais). O conhecimento |

## MCPs e bundle

| Item | O que é | Verificação |
|---|---|---|
| [`dz23-subagents-universal-mcp`](mcp/dz23-subagents-universal-mcp/) | Núcleo: DAG, deadline, retry/backoff, memória por projeto, 24 ferramentas expostas | `python scripts/dz23-doctor.py --deep` |
| [`pentagi-mcp`](mcp/pentagi-mcp/) | Integração PentAGI — **não** é instalação padrão; exige endpoint e escopo autorizado | `python scripts/dz23-doctor.py` |
| [`dz23-dsh-agency`](bundle/dz23-dsh-agency/) | 88 perfis de especialistas + Diretor | `python bundle/dz23-dsh-agency/build.py --check` |

## Ferramentas do Arsenal

| Ferramenta | Para que serve | Verificação |
|---|---|---|
| `scripts/dz23-install.py` | doctor, plan, install, verify, repair, rollback, lock e retomada | `python scripts/dz23-install.py --selftest` |
| `scripts/dz23-sandbox.py` | execução isolada (sem rede, raiz ro, limites, limpeza) | `python scripts/dz23-sandbox.py --autoteste` |
| `scripts/dz23-capabilities.py` | registro canônico + roteador de capacidade | `python scripts/dz23-capabilities.py --autoteste` |
| `scripts/dz23-github.py` | GitHub somente leitura via OAuth do `gh` | `python scripts/dz23-github.py --autoteste` |
| `scripts/dz23-context.py` | contexto de dependências offline-first, com cache e filtro de injeção | `python scripts/dz23-context.py --autoteste` |
| `scripts/dz23-gateway.py` | gateway MCP por allowlist: handshake, ferramentas e latência | `python scripts/dz23-gateway.py --autoteste` |
| `scripts/dz23-memory.py` | memória do núcleo: export com hash, TTL/purge e dedup exato | `python scripts/dz23-memory.py --autoteste` |

## Arsenal tools

| Tool | What it does | Verification |
|---|---|---|
| `scripts/dz23-install.py` | doctor, plan, install, verify, repair, rollback, lock and resume | `python scripts/dz23-install.py --selftest` |
| `scripts/dz23-sandbox.py` | isolated run (no network, read-only root, limits, cleanup) | `python scripts/dz23-sandbox.py --autoteste` |
| `scripts/dz23-capabilities.py` | canonical registry + capability router | `python scripts/dz23-capabilities.py --autoteste` |
| `scripts/dz23-github.py` | read-only GitHub through `gh` OAuth | `python scripts/dz23-github.py --autoteste` |
| `scripts/dz23-context.py` | offline-first dependency context, cache and injection filter | `python scripts/dz23-context.py --autoteste` |
| `scripts/dz23-gateway.py` | allowlisted MCP gateway: handshake, tools and latency | `python scripts/dz23-gateway.py --autoteste` |
| `scripts/dz23-memory.py` | core memory: hashed export, TTL/purge and exact dedup | `python scripts/dz23-memory.py --autoteste` |

## Documentação

| Documento | Para quê |
|---|---|
| [AGENTS.md](AGENTS.md) | mapa para agentes: fluxo, segurança, evidência |
| [INSTALL.md](INSTALL.md) | contrato de instalação, plano, verificação e rollback |
| [QUICKSTART.md](QUICKSTART.md) | cinco minutos até a primeira capacidade |
| [DEPENDENCIES.md](DEPENDENCIES.md) | dependência por capacidade, com estado medido |
| [COMPATIBILITY.md](COMPATIBILITY.md) | plataforma e harness, com o que não foi testado |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | sintoma → causa → correção |
| [docs/integration-map.md](docs/integration-map.md) | o que está conectado e como foi provado |
| [docs/RESOURCE-PROFILE.md](docs/RESOURCE-PROFILE.md) | RAM, VRAM e limites adotados |
| [cli/install-windows.md](cli/install-windows.md) · [cli/install-linux.md](cli/install-linux.md) | instalação por sistema |

## Documentation

| Document | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | agent map: flow, security, evidence |
| [INSTALL.md](INSTALL.md) | install contract, plan, verify and rollback |
| [QUICKSTART.md](QUICKSTART.md) | five minutes to the first capability |
| [DEPENDENCIES.md](DEPENDENCIES.md) | dependency per capability with measured state |
| [COMPATIBILITY.md](COMPATIBILITY.md) | platform and harness, including what was not tested |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | symptom → cause → fix |
| [docs/integration-map.md](docs/integration-map.md) | what is connected and how it was proven |
| [docs/harness-matriz.md](docs/harness-matriz.md) | installed / configured / discovered / exercised per harness |
| [docs/RESOURCE-PROFILE.md](docs/RESOURCE-PROFILE.md) | RAM, VRAM and adopted limits |
| [cli/install-windows.md](cli/install-windows.md) · [cli/install-linux.md](cli/install-linux.md) | per-OS install |

## Prompts

10 prompts em [`prompts/`](prompts/), incluindo o [BASE MASTER v3](prompts/BASE_MASTER_v3.md) — prompt universal de engenharia, preservado byte a byte do anexo (hash em [`BASE_MASTER_v3.meta.json`](prompts/BASE_MASTER_v3.meta.json)).

## Dependências

Obrigatórias: Python ≥ 3.10 e Git. Opcionais por capacidade (Node, Docker, Blender, FFmpeg, PostgreSQL, Android SDK, Playwright, harnesses).

`python scripts/dz23-install.py doctor --json` classifica cada uma como `PRESENT_OK`, `MISSING`, `INCOMPATIBLE`, `NEEDS_AUTH`, `NEEDS_RESTART`, `NOT_TESTED` ou `BLOCKED` — presença não é funcionamento. Tabela detalhada em [DEPENDENCIES.md](DEPENDENCIES.md).

## Compatibilidade

| Plataforma | Estado |
|---|---|
| Windows x64 | testado (gate, instalação, mobile por emulador) |
| Linux (WSL2, kernel real) | testado (instalação e rollback) |
| Linux (container Alpine) | testado (instalação, separado do host) |
| macOS | **não testado** — declarado em [COMPATIBILITY.md](COMPATIBILITY.md) |

## Exemplos por domínio

| Quero… | Use |
|---|---|
| governar um projeto com portão de decisão | `dz23-project-governance` |
| especificar e fatiar um sistema | `dz23-spec-to-system-engine` |
| revisar backend, schema e migração | `dz23-backend-data-architect` |
| verificar UI/UX e acessibilidade | `dz23-ultimate-pro-max`, `web-design-guidelines` |
| testar fluxo no navegador | `dz23-e2e-browser-verifier` |
| performance e orçamento | `dz23-performance-scalability-engine` |
| segurança defensiva com escopo | `dz23-penteste`, `dz23-reverse-engineer-anything` |
| clonar um app com paridade medida | `replica-recon`, `replica-diff` |

## Capacidades condicionais (5 bloqueios externos)

Cinco itens **não** estão homologados e não viram PASS por omissão. Cada um tem o que falta e
o que destrava — detalhe em [`docs/MATRIZ-GOAL-V3.1.md`](docs/MATRIZ-GOAL-V3.1.md) e
[`LIMITATIONS.md`](LIMITATIONS.md).

| ID | Item | Estado | Bloqueio | Destrava com |
|---|---|---|---|---|
| B1 | Assinatura iOS de distribuição | `BLOCKED` | Apple Developer + certificado `.p12` + provisioning | 5 secrets; workflow pronto |
| B2 | `dz23-penteste` (10 evals) | `BLOCKED` | alvo autorizado e escopo por escrito | autorização formal |
| B3 | Supabase específico | `NOT_TESTED` | projeto + chaves | DSN read-only descartável |
| B4 | 12 endpoints MCP | `NOT_TESTED` | conta/chave por serviço | credencial de teste |
| B5 | E2B remoto | `NOT_TESTED` | conta E2B | chave de sandbox |

O que **está** provado por execução: quality gate 140/140 em Ubuntu e Windows; preflight contra
Postgres 16 real (2 FAIL → 0 FAIL); E2E em Chromium (6/6 defeitos) e com backend (9/9 passos,
404 entre tenants); uImage com CRC; pacote `dz23arsenal` publicado por OIDC; iOS compilado e
assinado **ad-hoc** em macOS na nuvem.

## Evidência e certificação

- Matriz MATRIX-v2.0: [CERTIFICATION-MATRIX.md](docs/CERTIFICATION-MATRIX.md) · relatório: [CERTIFICATION-REPORT.md](docs/CERTIFICATION-REPORT.md)
- Homologação individual (skills, ferramentas, núcleo, comportamento, fontes): [HOMOLOGACAO-INDIVIDUAL.md](docs/HOMOLOGACAO-INDIVIDUAL.md)
- Números publicados: [docs/inventario-publico.json](docs/inventario-publico.json) (gerado do disco)

## Limitações

Leia [LIMITATIONS.md](LIMITATIONS.md). Resumo: iOS e GPU como workload são `NOT_TESTED`; ferramentas de efeito do MCP não foram todas exercitadas; nenhuma avaliação externa de produto; nenhuma adoção externa registrada.

## Segurança

Sem `curl | sh`, sem `sudo` automático, sem segredo em log. Ferramentas ofensivas não são instalação padrão. Ver [SECURITY.md](SECURITY.md) e [AGENTS.md](AGENTS.md).

## Licenças

Código próprio em MIT. Skills incorporadas mantêm a licença original — ver [LICENSE-MATRIX.md](LICENSE-MATRIX.md) e [THIRD-PARTY.md](THIRD-PARTY.md).

## Contribuir e suporte

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [CHANGELOG.md](CHANGELOG.md) · issues no repositório oficial.

**English:** [README.en.md](README.en.md)
