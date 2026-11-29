# Mapa de integração — o que está conectado, como e com qual prova

> Medido em 2026-11-29. Fonte das capacidades: `docs/capacidades.json` (gerado do disco).
> Este mapa responde três perguntas por integração: **o que é**, **o que ela toca** e **o que foi
> executado de verdade**. Integração registrada não é integração homologada.

## Como ler a coluna "prova"

| Estado | Significa |
|---|---|
| **local** | executa no repositório, sem rede, com autoteste no gate |
| **protocolo** | exercitado pelo protocolo (JSON-RPC/HTTP), não por chamada interna |
| **OAuth** | usa credencial OAuth já existente do CLI; nenhum token novo é criado |
| **NOT_TESTED** | escrito e registrado, mas não exercitado neste ambiente |
| **BLOCKED** | falta pré-requisito (credencial, serviço, plataforma) — com motivo registrado |

## Núcleo do Arsenal

| Integração | O que toca | Prova |
|---|---|---|
| `mcp/dz23-subagents-universal-mcp` | DAG, deadline, retry/backoff, memória por projeto | **protocolo** — `docs/homologacao-mcp.json` (36 registros) |
| `scripts/dz23-capabilities.py` | skills + MCP + scripts → `docs/capacidades.json` | **local** — `--autoteste` e `gerar --check` no gate |
| `scripts/dz23-context.py` | lockfiles, docs locais, cache | **local** — `--autoteste` |
| `scripts/dz23-github.py` | GitHub via `gh` | **OAuth** — `--autoteste` + consulta real a `prs` |
| `scripts/dz23-evidence.py` | `docs/evidence/BUNDLE.json` (hashes das provas) | **local** — `verificar` no gate |
| `scripts/dz23-memory.py` | `~/.dz23-subagents` (projetos/missões) | **local** — autoteste com fixture; export com hash |
| `scripts/dz23-gateway.py` | servidores MCP da allowlist (`docs/mcp-servers.json`) | **protocolo** — handshake real no núcleo, 24 ferramentas |
| `scripts/dz23-sandbox.py` | Docker local | **local** — 10 casos reais em container; no gate roda o **contrato** (sem Docker) |
| `scripts/dz23-install.py` | `~/.agents/skills` | **local** — 11 casos de selftest |

## Plataformas e ferramentas externas

| Integração | Estado | Evidência |
|---|---|---|
| Windows 11 (host) | **testado** | gate + instalação + emulador Android |
| Linux WSL2 (kernel real) | **testado** | `docs/evidence/instalacao/i2-linux-host-20261129.json` |
| Linux container (Alpine) | **testado** (prova separada) | `docs/evidence/instalacao/` |
| macOS / Xcode | **NOT_TESTED** | sem hardware |
| iOS (build por xtool) | **BLOCKED** | ver §iOS abaixo |
| GPU como workload | **NOT_TESTED** | VRAM 4,0 GiB; só render em CPU |

## iOS — o que foi tentado e onde parou

O caminho sem Mac é o `xtool` (Swift + SDK iOS). Execução real:

1. `swift:6.0-noble` → **falhou**: pacote exige Swift tools 6.2.0.
2. `swift:6.2-noble` + `liblzma-dev` → **falhou**: módulo C `lzma`.
3. `swift:6.2-noble` + `liblzma-dev libbz2-dev libimobiledevice-dev libusbmuxd-dev libplist-dev` →
   **falhou**: `idevice_events_unsubscribe` não encontrado (o binding Swift exige versão mais nova do
   `libimobiledevice` que a do Ubuntu 24.04), e a compilação do binário não conclui.

**Atualização — toolchain resolvida (2026-11-29):** compilando do fonte a pilha completa
(`libplist` → `libimobiledevice-glue` → `libtatsu` → `libusbmuxd` → `libimobiledevice`) e aplicando um
patch de uma linha para a regra do Swift 6.2 (`async` em `defer`), o **xtool compila e responde**:
`xtool --help` mostra `setup`, `auth` e `sdk`. Evidência: `docs/evidence/ios/resultado-20261129.json`,
script reproduzível e patch com sha256.

O que isso muda — e o que não muda: a **toolchain** está provada; o **app iOS** não foi construído.

**O bloqueio real foi encontrado na rodada seguinte:** `xtool sdk install` exige o caminho de um
**Xcode.xip** baixado à mão do site da Apple (login de conta Apple, ~15 GB). O xtool **não** baixa o
Darwin SDK sozinho. Ou seja, o impedimento não é "não ter Mac": é **não ter o SDK do Xcode**, que a
Apple só entrega para conta autenticada. Sem isso, `xtool dev build` pergunta o caminho do Xcode e
aborta (`Input ended before a response was received`).

Imagem reutilizável com a toolchain: `docs/evidence/ios/Dockerfile` (`dz23-xtool:1`). Fixture de app
pronta para o dia em que houver SDK: `docs/evidence/ios/fixture-app/`.

iOS segue **`PARTIAL`**, com a distinção que importa:

| Etapa | Estado | Evidência |
|---|---|---|
| Toolchain Linux (xtool) | PASS | `docs/evidence/ios/resultado-20261129.json` |
| **Compilação iOS em macOS na nuvem** | **PASS** | run 46310711087 · `docs/evidence/ios/resultado-macos-ci-20261129.json` |
| **Empacotamento `.app` + assinatura ad-hoc + `.ipa`** | **PASS** | run 46318001900 · `docs/evidence/ios/resultado-pacote-20261129.json` |
| Assinatura de distribuição | **BLOCKED** | exige Apple Developer Program (US$ 99/ano) + `.p12` + provisioning |
| Instalação em iPhone físico / App Store | **BLOCKED** | depende da assinatura |

O workflow `.github/workflows/ios-macos-proof.yml` roda em `macos-latest` (**grátis para repositório
público**), compila para `arm64-apple-ios17.0` (dispositivo) e `-simulator`, e **reprova** se o binário
não for Mach-O arm64 com `platform 2` (iOS) / `7` (simulador). Medido: macOS 26.7.2, Xcode 26.6,
SDK iOS 26.5; binários com sha256 registrados e artefato baixado em `docs/evidence/ios/binarios/`.

Isso é o que muda a frase anterior: **não é falta de macOS** — é falta de conta Apple para assinar.
O passo a passo dos secrets e do disparo está em [`docs/evidence/ios/SIGNING.md`](evidence/ios/SIGNING.md).

## Integrações externas candidatas (não instaladas)

### Homologadas por chamada real (somente leitura)

| Integração | Ferramenta chamada | Resultado | Evidência |
|---|---|---|---|
| **DeepWiki** (`https://mcp.deepwiki.com/mcp`) | `read_wiki_structure` | páginas da wiki de `modelcontextprotocol/servers` retornadas | `docs/evidence/integracoes/deepwiki-context7-20261129.json` |
| **Context7** (`https://mcp.context7.com/mcp`) | `resolve-library-id` | 5 entradas de React com score e contagem de snippets | idem |
| **circuito** (estado em `~/.cache/dz23-gateway/circuito.json`) | 3 falhas seguidas | abre e bloqueia sem subir processo; fecha em 300 s; sucesso reseta | `scripts/dz23-gateway.py --autoteste` |
| **servidor quebrado** (fixture própria) | 5 modos de falha | todos detectados; `pendura` **não pendura** o gateway | `docs/evidence/integracoes/falhas-servidor-20261129.json` |
| **server-memory** (`@modelcontextprotocol/server-memory` 2.2.2, stdio) | `read_graph` | grafo vazio retornado; `create_entities` **recusada** pelo gateway (escrita fora da allowlist) | `docs/evidence/integracoes/refsrv-memory-20261129.json` |

Ambas rodaram pelo gateway com allowlist de ferramenta, **sem credencial** (DeepWiki é público;
Context7 respondeu sem chave). O schema foi descoberto por erro real: `resolve-library-id` exige
`query` **e** `libraryName` — a primeira tentativa mandou só um e a API recusou com mensagem clara.

Do inventário de 38 fontes e 16 endpoints (`docs/AVALIACAO-EXPANSAO.md`), as demais continuam
**candidatas**, com veredito individual:

- **GitHub MCP** — coberto funcionalmente pelo `dz23-github.py` via OAuth do `gh`; o servidor MCP
  oficial fica como opcional para quem quiser ferramentas MCP em vez de CLI.
- **Context7 / DeepWiki** — o motor local (`dz23-context.py`) resolve versão e doc por lockfile e
  devolve `FALLBACK_NECESSARIO` quando não há doc local. Ligar provedor remoto exige rede + credencial.
- **Supabase, Figma, Linear, Notion, Stripe, Zapier** — `NOT_TESTED` por falta de conta de teste;
  nenhum endpoint é tratado como oficial sem verificação.
