# Relatório de certificação — dz23-arsenal

> **MATRIX-v2.0** · gerado por `scripts/gera-relatorio-certificacao.py` a partir de
> `docs/certification.json`. **Não editar à mão.**
> Congelada em 2026-11-28 · commit base da matriz: `9555046`.

## Nota: **92/100**

43 de 47 itens aprovados. Item é binário: só o aprovado pontua.

| Dimensão | Peso | Pontos | Aprovados |
|---|---|---|---|
| A — Arquitetura | 10 | 10 | 4/4 |
| B — Orquestração | 15 | 15 | 7/7 |
| C — Capacidades | 15 | 15 | 8/8 |
| D — Segurança e isolamento | 15 | 15 | 6/6 |
| E — Testes e revisão | 15 | 12 | 4/5 |
| F — Qualidade | 10 | 10 | 5/5 |
| G — Performance | 5 | 4 | 2/3 |
| H — Memória | 5 | 3 | 2/3 |
| I — Compatibilidade | 5 | 3 | 2/3 |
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
| E4 | Evals comportamentais reais obrigatórios | 3 | NOT_TESTED | Executar a suíte de evals com modelo real e registrar modelo, versão, commit e custo: `python scripts/run-evals.py --executar --modelo <modelo> --registrar` (alvo a implementar). |
| H3 | Feedback versionado com aprovação e rollback | 2 | NOT_TESTED | — |
| I1 | Harnesses declarados | 2 | NOT_TESTED | Matriz harness x capacidade com execução por harness (DSH, Claude Code, Codex, Qwen) no mesmo commit. |
| G3 | Degradação e fallback | 1 | NOT_TESTED | Degradação comprovada: caminho com GPU preferencial que cai para CPU e registra a escolha. O arsenal não tem caminho GPU obrigatório, então o teste não existe por desenho, não por falta de execução. |

## Gates obrigatórios (§21)

| Gate | Situação | Evidência |
|---|---|---|
| Zero falhas críticas conhecidas | atende | nenhuma falha crítica aberta; bloqueios são de ambiente, declarados |
| Quality gate completo | atende | `python scripts/quality-gate.py` → 120/120, exit 0 |
| Regressão | atende | suíte do núcleo: 337 testes, 0 falhas (quantidade de pulados varia por plataforma) |
| Isolamento e permissões | atende | B7, D1 e D2 aprovados; D2 provado em container endurecido |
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
3. **I1/G3** — matriz de harnesses executada e caminho de degradação com fallback registrado.
4. **I2/I1** — instalação limpa em Linux e matriz de harnesses executada.
