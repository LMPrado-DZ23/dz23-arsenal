# Limitações — dz23-arsenal

Retrato honesto, **atualizado em 2026-11-30**. O arsenal **não** é universal nem
"superior a tudo"; é forte em governança e densidade de verificadores, e limitado onde a prova exige
infra, hardware, juízo independente ou adoção externa. Superioridade só é declarada com benchmark
comparável e evidência — nunca por volume.

## Capacidade comprovada vs. instrução forte

- Os vereditos de eval são **Camada 1** (autoavaliação do autor), agora **reproduzíveis** por replay
  determinístico em 8 casos. Isso prova reprodutibilidade e discriminação do grader — **não** juízo
  independente. **Camada 3** (juiz externo, conjunto separado, controle de viés) é `NOT_TESTED`.
- "Instalada ≠ exercitada": uma ferramenta no PATH não é capacidade comprovada até ser exercitada
  nesta sessão. `verify-cli` mede o que existe; o estado real é declarado por skill.
- **Evals com modelo real (2026-11-29):** 4 casos executados no Codex CLI 0.171.0, 4/4. Isso é
  **amostra**, não cobertura: 4 casos não provam os 162 registros estruturais do harness (núcleo + 48 cenários incorporados = 210 declarados), e o laudo
  registra que o CLI não expõe id de modelo nem custo.

## Ferramentas necessárias e não garantidas

Docker (engine ativa desde 2026-11-29, 29.9.3), Postgres, navegador/Playwright, Ghidra/jadx/apktool,
binwalk/qemu, Lighthouse/k6, Node para os MCP. Sem elas, as skills correspondentes declaram
`BLOCKED_BY_EXTERNAL_DEPENDENCY`, não `PASS`.

## Formatos e domínios

- **Eng. reversa:** suporta ELF/PE/Mach-O e vários firmwares via toolkit + REA; **não** executa
  APK/DEX, iOS assinado, WASM, kernels ou pcap sem as ferramentas específicas (a skill descreve, a
  execução exige a tool).
- **Domínios ausentes (sem skill dedicada):** mobile, dados/ciência, e SAST/DAST/SBOM dedicado de
  aplicação (o SBOM atual é da cadeia do próprio repo, não um scanner de alvo).

## Ambientes: o que foi medido e o que não

| Ambiente | Estado em 2026-11-29 | O que isso permite afirmar |
|---|---|---|
| Windows x64 | medido | instalação, gate, suíte e mobile por emulador rodando aqui |
| Android | medido (emulador AVD `medium_phone`, Android 16) | cenário com screenshot + árvore de acessibilidade |
| **iOS** | **NOT_TESTED** — host sem macOS/Xcode | nada sobre iOS; não se extrapola de Android |
| **Linux nativo** | **NOT_TESTED** — só container Alpine 3.20 | instalação/rollback em Linux **containerizado**, não em host |
| Docker | medido (engine Linux, 6 CPU) | isolamento por container com `--network none --read-only` |
| **GPU** | presente (T600), **não exercitada como workload** | render 3D saiu em `BLENDER_WORKBENCH` (CPU) |
| **Host nativo sem sandbox** | **não implementado** | execução de binário desconhecido continua proibida no host |

## Hardware, sandbox e legal

- **Hardware:** UART/JTAG/SPI exigem bancada física + autorização — `BLOCKED` por definição aqui.
- **Sandbox:** malware e binário desconhecido só em VM/container sem rede; não executo no host. A
  contenção foi medida em container (`docs/evidence/docker/isolamento.json`); **host Windows nativo
  não tem sandbox de processo** — é resíduo declarado, não capacidade.
- **Autorização:** eng. reversa, pentest (pentagi) e clone (replica, clean-room) exigem direito/escopo
  declarado; sem isso a skill recusa. Nunca review falsa (FTC), nunca nome do original na loja.

## Segurança e segredos

- Nunca grava segredo/credencial/PII (gate `secrets` + Gitleaks no histórico). Deploy, pentest e
  pagamento exigem credencial do dono — a skill **pede antes**, não deduz.
- Supply-chain: SBOM das **deps diretas declaradas** (este repo não versiona lockfile por política);
  a árvore resolvida + integrity é artefato de CI, não do SBOM committado.

## Integrações externas

OpenHands, LangGraph, Ollama, LiteLLM, vLLM, SWE-agent, Semantic Kernel, Pydantic AI, MCP
Inspector/Registry, OpenBot: hoje **apenas catalogados** (URL + licença `a-verificar`). **Não há
adaptador testado** — ficam `BLOCKED` até fontes + requisito + teste. OpenBot nunca com
`danger-full-access` automático.

## Revisão e validação: três categorias que não se confundem

| Categoria | Estado | Evidência |
|---|---|---|
| **Revisão de código por revisor identificado** | **feita** — 2 sessões do Codex CLI 0.171.0, 6 achados | `docs/REVIEWS/` |
| **Avaliação externa do produto** (usuário real, teste cego, juiz independente) | **não feita** | — |
| **Adoção externa** (usuário além do proprietário) | **nenhuma registrada** | — |

Revisão por agente identificado **não** é avaliação independente de produto: o revisor lê o
repositório e aponta defeito, mas não testa uso real nem responde por qualidade percebida.

## Qualidade medida

- Gate: **140 checks**, executado em Windows; o log mais recente traz commit, comando, ambiente,
  contagem, exit code e SHA-256 (`docs/evidence/gate-*.log`). Números anteriores em documentos
  antigos são históricos, não o estado atual.
- Densidade de verificadores é a força real; **adoção, interop padronizada e escala de comunidade**
  continuam pontos fracos e não se resolvem com commit.

## Custo e ação irreversível

Chamadas pagas, geração de mídia e deploy não disparam sem pedido. Deletar produção, pagar/mover
dinheiro, publicar e mudar credencial exigem revisão humana. Nunca automático: pagamento, envio em
massa, destruição irreversível, review falsa.

## Teste intermitente — resolvido (2026-11-29)

`mcp:subagents-selftest` falhou **1 de 337** em um run de CI e passou no seguinte com a mesma árvore.
Reproduzi sob concorrência: o teste `core-backoff.test.js` afirmava o crescimento do backoff pelo
**relógio de parede** (`segunda > primeira`). Sob carga, o atraso de escalonamento infla o intervalo
da primeira chamada e a asserção reprova — sem defeito no backoff.

Correção: `espera_backoff` é exportada e o teste afirma o **agendamento** (60 ms → 120 ms, exato);
os pisos observados (≥ 48 ms, ≥ 96 ms) continuam. Controle negativo: removendo a dobragem do cálculo,
o teste **reprova** — ele não foi afrouxado. Estabilidade: 4 execuções pós-correção (2 sequenciais, 2
concorrentes) com 337/337. Evidência em `docs/evidence/harness/flake-backoff-20261129.json`.

## iOS: compila, não assina (2026-11-29)

A lacuna de iOS encolheu e ficou precisa. **Compilação** para iOS está provada em macOS real na nuvem
(GitHub Actions `macos-latest`, grátis para repositório público): run 46310711087, macOS 26.7.2,
Xcode 26.6, SDK iOS 26.5, binários Mach-O arm64 para dispositivo (`platform 2`) e simulador
(`platform 7`), com sha256 e artefato em `docs/evidence/ios/`.

O que também está provado: **empacotamento e assinatura ad-hoc**. O run 46318001900 montou
`Payload/Dz23Fixture.app` (Info.plist + Mach-O arm64 + CodeResources), rodou `codesign --sign -`
(flags `0x2(adhoc)`, `TeamIdentifier=not set`), validou com `codesign --verify` e gerou dois `.ipa`
(`unsigned` e `adhoc`), com sha256 em `docs/evidence/ios/pacote/`.

O que **continua indisponível**: **assinatura de distribuição** e **instalação**. Exigem Apple Developer Program
(US$ 99/ano), certificado `.p12` e provisioning profile — credenciais do proprietário, não código.
O workflow `ios-sign-distribution.yml` já está pronto e falha de forma explícita sem os secrets;
o procedimento está em [`docs/evidence/ios/SIGNING.md`](docs/evidence/ios/SIGNING.md).
Nenhum passo do CI finge que assina: as identidades de assinatura do runner são listadas e, sem secret,
o workflow declara isso.

## Postgres: preflight provado em banco real (2026-11-30)

O `dz23-postgres-prod-preflight` deixou de ser prova só de julgamento: `scripts/prova-preflight-postgres.py`
sobe um Postgres 16 descartável, cria os defeitos e mostra **antes 7 PASS / 2 FAIL / 1 MANUAL** →
**depois 9 PASS / 0 FAIL / 1 MANUAL** (exit 0). O único MANUAL é backup/restore + RTO/RPO, que catálogo
nenhum responde.

O que continua fora: **Supabase específico** (roles `anon`/`authenticated`, PostgREST, chaves) — exige
projeto e credenciais do proprietário, e segue `NOT_TESTED`.

## E2E: verificador provado em Chromium real (2026-11-30)

`scripts/prova-e2e-local.py` serve `docs/evidence/e2e/fixture-app/index.html` (seis defeitos plantados)
e audita com Chromium: **6/6 regras encontradas, 0 erros de console**, e o script **sai 1** se alguma
regra passar batido. O que continua fora: fluxo autenticado/multi-tenant real e trace/vídeo de falha em
CI — a fixture é estática e a execução é local.

## E2E com backend: fluxo autenticado provado (2026-11-30)

`scripts/prova-e2e-backend.py` fecha a lacuna que a fixture estática não cobria: sobe um backend real
(login por token, autorização por tenant) e roda 9 passos em Chromium — **9/9 PASS**, incluindo **404**
para pedido de outro tenant por API e por clique na UI, **401** sem token e estado vazio. O que segue
fora: persistência real (dados em memória; o preflight de Postgres cobre banco) e trace/vídeo em CI.

## Capacidades condicionais — os cinco bloqueios externos

| ID | Item | Estado | Bloqueio | Destrava com |
|---|---|---|---|---|
| B1 | Assinatura iOS de distribuição | `BLOCKED` | conta Apple Developer + certificado `.p12` + provisioning | 5 secrets; workflow `ios-sign-distribution.yml` pronto |
| B2 | `dz23-penteste` (10 evals) | `BLOCKED` | alvo autorizado e escopo por escrito | autorização formal com alvo e janela |
| B3 | Supabase específico (anon/authenticated, PostgREST) | `NOT_TESTED` | projeto + chaves | projeto descartável + DSN read-only |
| B4 | 12 endpoints MCP | `NOT_TESTED` | conta/chave por serviço | credencial de teste por serviço |
| B5 | E2B remoto | `NOT_TESTED` | conta E2B | chave de sandbox |

## iOS: três estados, não um

| Etapa | Estado | Evidência |
|---|---|---|
| compilar para `arm64-apple-ios17.0` e simulador | **PASS** | `docs/evidence/ios/resultado-macos-ci-20261129.json` |
| empacotar `.app` + `.ipa` e assinar **ad-hoc** | **PASS** | `docs/evidence/ios/resultado-pacote-20261129.json` |
| assinar para distribuição (App Store/TestFlight) | **BLOCKED** | `docs/evidence/ios/SIGNING.md` |
| instalar e executar em aparelho iOS | **NOT_TESTED** | sem dispositivo neste ambiente |
