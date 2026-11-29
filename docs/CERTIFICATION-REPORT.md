# Relatório de certificação — dz23-arsenal

> **MATRIX-v2.0** · gerado por `scripts/gera-relatorio-certificacao.py` a partir de
> `docs/certification.json`. **Não editar à mão.**
> Congelada em 2026-11-28 · commit base da matriz: `9555046`.

## Nota: **83/100**

39 de 47 itens aprovados. Item é binário: só o aprovado pontua.

| Dimensão | Peso | Pontos | Aprovados |
|---|---|---|---|
| A — Arquitetura | 10 | 10 | 4/4 |
| B — Orquestração | 15 | 15 | 7/7 |
| C — Capacidades | 15 | 14 | 7/8 |
| D — Segurança e isolamento | 15 | 12 | 5/6 |
| E — Testes e revisão | 15 | 9 | 3/5 |
| F — Qualidade | 10 | 10 | 5/5 |
| G — Performance | 5 | 4 | 2/3 |
| H — Memória | 5 | 3 | 2/3 |
| I — Compatibilidade | 5 | 1 | 1/3 |
| J — Documentação e instalação | 5 | 5 | 3/3 |

## Perfil homologado

O número vale **para este perfil**, e só para ele:

| Camada | Perfil |
|---|---|
| Sistema | Windows 10.0.26300 (x64), PowerShell 7.7, Python 3.12.10, Node 26.13.1 |
| Mobile | Android 16 / SDK 36 emulada (AVD `medium_phone`), x86_64 |
| GPU | NVIDIA T600 4 GB presente; render 3D em `BLENDER_WORKBENCH` (CPU), sem workload GPU |
| Contêiner | **ausente** — Docker CLI 29.9.3, engine inacessível (`npipe`) |
| Linux | **ausente** — sem host; WSL só com distro `docker-desktop` |
| Provedores | nenhum homologado por chamada real nesta sessão |

Declarar perfil não é reduzir escopo: os itens fora do perfil continuam no denominador, em zero.

## Itens abertos, com o que os fecharia

| ID | Item | Peso | Estado | Como provar |
|---|---|---|---|---|
| D2 | Isolamento de projetos e processos | 3 | NOT_TESTED | Isolamento de processo comprovado: duas missões de projetos distintos sem leitura cruzada **e** execução hostil contida em sandbox — depende de Docker engine ou sandbox equivalente. |
| E4 | Evals comportamentais reais obrigatórios | 3 | NOT_TESTED | Executar a suíte de evals com modelo real e registrar modelo, versão, commit e custo: `python scripts/run-evals.py --executar --modelo <modelo> --registrar` (alvo a implementar). |
| E5 | Revisão independente e resolução de achados | 3 | NOT_TESTED | Sessão de revisão com revisor identificado (Codex/Qwen/humano), achados classificados e resolução registrada em `docs/REVIEWS/`. Sem revisor executado, o item continua zero. |
| H3 | Feedback versionado com aprovação e rollback | 2 | NOT_TESTED | — |
| I1 | Harnesses declarados | 2 | NOT_TESTED | Matriz harness x capacidade com execução por harness (DSH, Claude Code, Codex, Qwen) no mesmo commit. |
| I2 | Plataformas e perfis | 2 | NOT_TESTED | Instalação limpa em Linux com estado final verificado: `python scripts/dz23-install.py install --dest <tmp>` em host Linux ou container — hoje sem ambiente. |
| C8 | Infraestrutura e integração de missões | 1 | NOT_TESTED | Missão de infraestrutura com ambiente e rollback: depende de Docker engine acessível (`docker version` hoje falha em npipe) ou host Linux. |
| G3 | Degradação e fallback | 1 | NOT_TESTED | Degradação comprovada: caminho com GPU preferencial que cai para CPU e registra a escolha. O arsenal não tem caminho GPU obrigatório, então o teste não existe por desenho, não por falta de execução. |

## Gates obrigatórios (§21)

| Gate | Situação | Evidência |
|---|---|---|
| Zero falhas críticas conhecidas | atende | nenhuma falha crítica aberta; bloqueios são de ambiente, declarados |
| Quality gate completo | atende | `python scripts/quality-gate.py` → 120/120, exit 0 |
| Regressão | atende | suíte do núcleo: 337 testes, 0 falhas |
| Isolamento e permissões | parcial | B7 e D1 aprovados; D2 (processo) bloqueado por Docker |
| Instalação e rollback | atende | ciclo install → force → rollback com 0 resto |
| Manifests e documentação | atende | manifesto, índice, números e links no gate |
| Revisão independente | **não atende** | E5 aberto: nenhum revisor externo executado |
| Nenhuma alegação sem evidência | atende | cada item aprovado cita artefato ou teste |

## O que este número não significa

- **Não significa 10/10.** Faltam 17 pontos, cada um com causa declarada acima.
- **Não significa superioridade externa.** Não houve benchmark contra outro arsenal; o §21 exige comparação medida e ela não foi feita.
- **Não significa que o que não foi testado funciona.** Os itens bloqueados e os `NOT_TESTED` continuam sem prova.
- **Não vale fora do perfil.** Em Linux, com Docker, ou com outro harness, o número é outro até a bateria correspondente rodar.

## Próximos passos, em ordem de dependência

1. **E4** — execução de evals por LLM real, com modelo e custo registrados.
2. **E5** — revisão independente com revisor identificado e achados resolvidos.
3. **D2/C8** — subir Docker engine e provar isolamento de processo e missão de infraestrutura.
4. **I2/I1** — instalação limpa em Linux e matriz de harnesses executada.
