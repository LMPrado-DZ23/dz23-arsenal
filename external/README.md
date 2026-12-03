# Skills externas recomendadas

**Vinte e dois** projetos mantidos por outras organizações que **complementam** as skills DZ23. Nenhum deles
está redistribuído aqui — cada arquivo documenta o repositório oficial, o gap que preenche e os cuidados.

Treze são **skills**, uma é **coleção de skills** (Caldo), seis são **plataformas** (PentAGI, Modern Web
Guidance, Astryx, phone-agent-harness, OpenBot, Paperclip) e uma é **ferramenta de instalação** (Skills CLI).
Duas entraram em 2026-11-29 ao fechar a fila de PRs antigos: **App Store Compliance** (source-available,
só ponteiro) e **OmniBridge** (ponte para CAD/BIM/3D).

## Índice

| Skill | Autor | Gap que preenche |
|---|---|---|
| [Superpowers](superpowers.md) | obra | processo de SDLC completo (brainstorm → spec → plan → TDD → review) |
| [UI UX Pro Max](ui-ux-pro-max.md) | nextlevelbuilder | **design intelligence por segmento e stack** (paleta, tipografia, estados) |
| [REA](rea.md) | morluto | engenharia reversa com motor real (Ghidra, IDA, Kuna) |
| [Cloudflare Security Audit](cloudflare-security-audit.md) | cloudflare | auditoria de segurança de **source** |
| [Anthropic Skills](anthropic-skills.md) | anthropic | geração de Office (pdf/docx/xlsx/pptx) e meta-skills |
| [Vercel React Best Practices](vercel-react-best-practices.md) | vercel-labs | performance React/Next específica |
| [Supabase Postgres Best Practices](supabase-postgres-best-practices.md) | supabase | Postgres/Supabase específico |
| [Playwright MCP](playwright-mcp.md) | microsoft | automação de browser via MCP |
| [Terraform AWS VPC](terraform-aws-vpc.md) | terraform-aws-modules | módulo VPC AWS canônico |
| [PentAGI](pentagi.md) | VXControl | **executa** pentest autônomo (não só revisa) |
| [Modern Web Guidance](modern-web-guidance.md) | Chrome/Edge/Firefox/MDN | plataforma web **moderna** (209 guias) |
| [Astryx](astryx.md) | Meta | design system React 19 com CLI para agentes |
| [phone-agent-harness](phone-agent-harness.md) | comunidade | agente que **liga e atende** telefone |
| [Skills CLI](skills-cli.md) | vercel-labs | **instalador** de skills para ~70 agentes, com lock e update |
| [Caldo Skills](caldoai-skills.md) | caldoai | poda de testes sem valor e desemaranhado de codebase |
| [OpenBot](openbot.md) | nightly-labs | workspace desktop com agentes persistentes, fila e browser |
| [Paperclip](paperclip.md) | paperclipai | time de agentes com organograma, metas e orçamento |
| [CLI-Anything](cli-anything.md) | HKUDS | **~80 CLIs agent-native** para apps sem API (Apache-2.0) |
| [App Store Compliance](app-store-compliance.md) | mjmirza | auditoria **pré-submissão** de App Store/Google Play (licença ORA: só referência) |
| [OmniBridge](omnibridge.md) | ayoubmep | **CAD/BIM/3D por MCP**, com scripts que rodam dentro do app |
| [Hallmark](hallmark.md) | Nutlope | **piso de design anti-AI-slop**: 48 regras, 51 temas e linter com gates |
| [Floorplan](floorplan.md) | Hayden Smith | **mapa navegável do codebase**: rotas, imports e chamadas HTTP com nome e descrição |

## Como escolher

| Se você precisa… | Instale |
|---|---|
| de processo, não só de execução | Superpowers |
| de direção visual por segmento antes de codar UI | UI UX Pro Max |
| desmontar binário com pseudocódigo | REA |
| revisar segurança de código | Cloudflare Security Audit |
| gerar `.docx`/`.xlsx`/`.pdf` | Anthropic Skills |
| otimizar React/Next | Vercel React Best Practices |
| modelar Postgres/Supabase | Supabase Postgres Best Practices |
| automatizar browser via MCP | Playwright MCP |
| montar VPC na AWS | Terraform AWS VPC |
| executar pentest autorizado | PentAGI (ponte MCP em `mcp/pentagi-mcp`) |
| escrever UI com API web atual | Modern Web Guidance |
| app React 19 com biblioteca pronta | Astryx |
| agente que fala ao telefone | pat-phone-agent-tool (ver `phone-agent-harness.md`) |
| instalar/atualizar skills em vários harnesses | Skills CLI (`npx skills add`, `check`, `update`) |
| limpar suíte de testes e emaranhado antes de mexer | Caldo Skills |
| equipe de agentes viva, com fila e browser compartilhado | OpenBot (licença noncommercial, ver o arquivo) |
| time com metas, cargos e orçamento num painel | Paperclip (`http://127.0.0.1:3100`) |
| impedir o visual "cara de IA" e provar por gate | Hallmark (`sloplint`, 51 temas, hook de lint) |
| entender um repo inteiro de relance, com rotas e imports | Floorplan (`floorplan/index.html`, atualizável por `refresh`) |

## Regra de convivência

Skills externas e DZ23 **coexistem** em `~/.agents/skills/`. Não há conflito de namespace porque cada uma
tem nome próprio. O que não se deve fazer é instalar duas skills que reivindicam o mesmo comando.

## Aviso sobre números

Este repositório **não** publica contagem de estrelas, downloads ou "popularidade" das skills externas:
números assim mudam toda semana e, quando não verificados, viram desinformação. Para cada uma, consulte o
próprio repositório.

## Plataformas vs skills

`PentAGI`, `Modern Web Guidance`, `Astryx` e `phone-agent-harness` não são skills no sentido do arsenal:

| Projeto | Instala como | Descoberta |
|---|---|---|
| PentAGI | stack Docker + **ponte MCP** (`mcp/pentagi-mcp`) | ferramentas `pentagi_*` no harness |
| Modern Web Guidance | skill por agente (`~/.agents/skills`) | skill + CLI `npx modern-web-guidance` |
| Astryx | CLI global npm + skill | skill + `astryx docs/component/search` |
| phone-agent-harness | MCP `pat-phone` (Python) | ferramentas `place_call`/`get_call`/`end_call` |
| Skills CLI | binário npm global (`skills`) | comando `skills` + lock em `~/.agents/.skill-lock.json` |
| Caldo Skills | 2 skills via Skills CLI | skills `prune-tests` e `untangle-codebase` |
| OpenBot | app desktop (Electron/Bun) + CLIs via ACP | app próprio; agentes ficam dentro dele |
| Paperclip | servidor Node + UI React (`paperclipai run`) | painel web em `127.0.0.1:3100` |
| Hallmark | skill + scripts Node (`install.mjs`) | skill em `~/.agents/skills` + `sloplint` e hook de lint |
| Floorplan | plugin oficial (Claude/Codex) + skill copiada | skill `floorplan` + mapa em `floorplan/index.html` |

Como registrar em cada harness: [`docs/harness-integration.md`](../docs/harness-integration.md).
