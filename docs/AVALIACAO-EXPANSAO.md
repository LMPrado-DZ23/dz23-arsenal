# Avaliação de expansão — o que já temos e o que agrega valor

> Medido em 2026-11-29. Fonte dos números: `docs/inventario-publico.json` (gerado do disco) e
> `docs/fontes-externas.json` (catálogo com 28 fontes). Este documento **não instala nada**: classifica
> e propõe, para que a adoção de cada item seja decisão consciente.

## 1. O que o Arsenal já tem (medido, não declarado)

| Camada | Hoje |
|---|---|
| Skills próprias | **12** (`dz23-*`) |
| Skills incorporadas | **8** (`untangle-codebase`, `prune-tests`, `web-design-guidelines`, `replica-*`) |
| MCPs no repositório | **2** — núcleo de orquestração (24 ferramentas expostas) + `pentagi-mcp` |
| MCPs disponíveis no ambiente desta sessão | **7** — além dos dois acima: Blender, Desktop Commander, OmniBridge, Playwright, REA, pepy |
| Bundle | 1, com **88** perfis de especialistas |
| Fontes catalogadas | **28** repos+projetos, com licença e status |
| Verificadores | **140 checks** offline + auditores de alegação, sensibilidade e publicação |
| Instalador | `detect`, `doctor`, `install`, `rollback`, `--selftest` |

**Conclusão da camada de ferramentas:** a lista de programas-base que você colou está quase toda
coberta pelo `doctor`, com uma exceção real que vale corrigir: **`uv`, `yarn`, `gh`, `playwright`,
`ollama` e `qemu` não eram detectados**. Implementado neste mesmo commit (ver §6).

## 2. O que a lista traz de novo em relação ao catálogo

Dos **38 repositórios** da lista, **28 já estão catalogados**. Os que faltam:

| Fonte | O que é | Licença | Estado | Valor para nós | Veredito |
|---|---|---|---|---|---|
| `github/github-mcp-server` (zip anexado) | MCP oficial do GitHub em Go | MIT | ativo (v2) | operar PR/issue/código sem shell, com escopo de token | **ADOTAR como opcional** |
| `modelcontextprotocol/servers` (zip anexado) | servidores de referência (filesystem, memory, sequentialthinking…) | Apache-2.0/MIT | ativo (0.6.2) | referência de contrato MCP; redundante em memória | **CATALOGAR** |
| `e2b-dev/mcp-server` (zip anexado) | sandbox de execução em nuvem | Apache-2.0 | **descontinuado pelo autor** | execução remota de código, contraria nosso perfil offline | **NÃO ADOTAR** |
| `upstash/context7` | documentação atualizada de bibliotecas via MCP | MIT | ativo | reduz alucinação de API em backend/frontend | **HOMOLOGADO (leitura)** — chamada real em 2026-11-29 |
| `xtool-org/xtool` | build de app iOS fora do macOS | verificar no repo | ativo | único caminho para tirar iOS de `NOT_TESTED` sem Mac | **AVALIAR** (toolchain Swift) |
| `GoogleChrome/modern-web-guidance` (+ `-src`) | guia de web moderna (CLI + dados) | verificar no repo | ativo | já temos `web-design-guidelines` offline; este traz dados novos | **CATALOGAR** (evitar duplicar skill) |

## 3. Endpoints MCP da lista (16) — o que eles resolvem e o custo

| Endpoint | Skill nossa que se beneficia | Precisa de | Veredito |
|---|---|---|---|
| `mcp.github.com/mcp` | governança, revisão, release | token com escopo | **AVALIAR** |
| `mcp.supabase.com/mcp` | `dz23-postgres-prod-preflight` | PAT Supabase + projeto | **AVALIAR** (somente leitura) |
| `mcp.playwright` (já ativo aqui) | `dz23-e2e-browser-verifier` | nenhum | **JÁ TEMOS** |
| `mcp.figma.com/mcp` | `dz23-ultimate-pro-max`, design | OAuth Figma | **AVALIAR** |
| `mcp.stripe.com` | nenhuma skill atual | chave de pagamento | **NÃO ADOTAR** (sem caso de uso) |
| `mcp.linear.app`, `mcp.notion.com`, `mcp.zapier.com`, `mcp.composio.dev` | governança/produto | OAuth por conta | **CATALOGAR** |
| `mcp.tavily.com`, `mcp.exa.ai`, `mcp.firecrawl.dev`, `huggingface.co/mcp` | pesquisa | API key paga | **CATALOGAR** |
| `remote.mcpservers.org/{fetch,sequentialthinking}` | fetch e raciocínio | nenhum | **NÃO ADOTAR** (fetch já coberto pelo harness; raciocínio é do modelo) |
| `mcp.deepwiki.com/mcp` | leitura de repositórios públicos | nenhum | **HOMOLOGADO (leitura)** — wiki de repositório público retornada |
| `app.openmemory.dev` | memória | conta | **NÃO ADOTAR** (já temos memória por projeto no núcleo) |

## 4. O que NÃO vale adotar, e por quê

1. **E2B MCP** — descontinuado pelo próprio autor e depende de sandbox em nuvem; nosso instalador é
   offline por construção.
2. **Segunda memória** (`mcp-memory-service`, `app.openmemory.dev`) — o núcleo já tem memória por
   projeto com isolamento; duas memórias criam divergência e risco de PII.
3. **Ferramentas ofensivas como padrão** (`strix-agent`, `ARTEX`, `RAPTOR`) — permanecem somente
   catálogo, com escopo autorizado e ambiente isolado. A instalação padrão segue defensiva.
4. **Coleções de skills inteiras** (`vercel-labs/skills`, `obra/superpowers`, `caldoai/skills`) —
   absorver em bloco duplicaria capacidades; a política é avaliar **capacidade por capacidade**.
5. **`sequentialthinking`** — não é ferramenta, é prompt; nossa governança já impõe o método.

## 5. Prioridade recomendada (maior valor por risco)

| # | Ação | Valor | Risco/custo | Precisa de autorização |
|---|---|---|---|---|
| 1 | **GitHub MCP oficial** como opcional | alto: PR/issue/código nativo | token com escopo mínimo | sim (token) |
| 2 | **Context7** como fonte de docs | alto: menos API inventada | rede; terceiro | sim (rede) |
| 3 | **xtool** para tirar iOS de `NOT_TESTED` | alto: fecha lacuna real | toolchain Swift; build lento | sim (instalação) |
| 4 | **Supabase MCP somente leitura** no preflight | médio-alto: advisor real | token; dados de projeto | sim (token) |
| 5 | **DeepWiki MCP** para cartografia | médio: mapa de repo público | rede | sim (rede) |

O que já foi feito sem esperar decisão: detectores de `uv`, `yarn`, `gh`, `playwright`, `ollama` e
`qemu` no `doctor` — diagnóstico é sempre somente leitura e não depende de autorização.

## 6. O que foi implementado neste commit

- `scripts/dz23-doctor.py`: seis detectores novos com versão mínima e classificação; `doctor` continua
  sem instalar, sem elevar e sem ler credencial.
- `DEPENDENCIES.md` regenerado a partir do doctor (estado medido por programa).
- Este documento, com o mapeamento das 38 fontes e dos 16 endpoints e o veredito de cada um.

## 7. O que este documento não prova

- **Licença de `xtool` e `modern-web-guidance`** não foi verificada na API do GitHub nesta rodada —
  está marcada como "verificar no repo" e é pré-requisito antes de qualquer adoção.
- **Valor medido** das integrações: nenhuma foi instalada, então não há ganho comprovado, só hipótese
  fundamentada. Adoção exige um caso de uso com critério de aceite antes/depois.
- Os três ZIPs anexados foram apenas inventariados (`sha256` abaixo); nenhum código deles foi executado.

| Arquivo | Bytes | SHA-256 (16) | Conteúdo verificado |
|---|---|---|---|
| `mcp-server-main.zip` | 219.467 | `a0ae803b21d53daa` | E2B MCP Server, Apache-2.0, README declara **deprecated** |
| `github-mcp-server-main.zip` | 1.998.971 | `8f4431e4b6f8245b` | GitHub MCP Server, MIT, Go 1.27 |
| `servers-main.zip` | 1.964.654 | `8b58e7c615b902b0` | `@modelcontextprotocol/servers` 0.6.2 |
