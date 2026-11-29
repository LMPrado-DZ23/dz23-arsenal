# Fase 8 — Distribuição e compatibilidade

**Data:** 2026-11-29 · **Estado:** GO com I2 aberto · **Commit base:** `54c2875`

## 1. O que o §26 pede de F8

"Instalação limpa, atualização, desinstalação e rollback em ambiente temporário; SBOM, licenças,
compatibilidade e manifests verificados."

## 2. Ciclo completo executado

Diretório temporário próprio, fora do repositório:

| Passo | Medido |
|---|---|
| `install` | **20 instaladas · 0 puladas · 0 falhas** |
| alteração na `SKILL.md` instalada | 11.228 B |
| `install --force` (atualização) | 11.184 B — **arquivo alterado voltou ao original** |
| `rollback` | **20/20 revertidas** |
| estado final | **0 diretórios · 0 manifesto** |

Laudo em `docs/evidence/instalacao/ciclo-rollback.json`. O ponto que faltava desde a F0 era o
rollback: agora está exercitado com estado final verificado, não com a promessa do README.

## 3. O que já era verificado pelo gate

SBOM (`sbom:verifica`, `sbom:drift`, `sbom:autoteste` com 5 mutações), licenças (`licencas`), manifests
(`manifesto:check`, `indice-skills:check`) e catálogo (`catalogo:*`). Nada disso mudou nesta fase — foi
conferido, não refeito.

## 4. Compatibilidade — declarada, não maquiada

**Windows: provado** (o ciclo acima).
**Linux: `NOT_TESTED`.** O host é Windows e o WSL instalado tem apenas a distro `docker-desktop`, sem
ambiente Linux utilizável — e o engine Docker está inacessível desde a F0. O CI do projeto declara
Ubuntu, mas não há resultado de CI obtível daqui, então isso não conta como evidência.

I2 (2 pts) permanece **aberto** por essa razão: exigiria instalação limpa em Linux com estado
verificado, e não há ambiente para produzi-la.

## 5. Decisão

**GO** para o que a fase pede; **I2 aberto** com causa declarada. Placar **70/100** — J completo (5/5).

## 6. Próxima ação

F9 — certificação: recalcular a nota a partir da matriz, publicar `CERTIFICATION-REPORT.md` com nota
por requisito, lacunas explícitas, perfil homologado, e enfrentar os dois itens que não se simulam:
**E4** (evals por LLM real) e **E5** (revisão independente com revisor identificado).
