# Perfil de recursos

Perfil medido da máquina de execução e limites operacionais que o arsenal aplica sobre ela
(§27 e §28 do Goal Master v2.0). Número não medido aqui não entra como fato.

## Máquina (medida em 2026-11-28)

| Item | Valor | Como foi medido |
|---|---|---|
| CPU | Intel Core i5-9500T @ 2,20 GHz · 6 núcleos · 6 threads | `Win32_Processor` |
| RAM | 63,8 GB | `Win32_ComputerSystem.TotalPhysicalMemory` |
| GPU 1 | Intel UHD Graphics 630 · 1 GB (vídeo) | `Win32_VideoController` |
| GPU 2 | NVIDIA T600 · 4 GB | `Win32_VideoController` |
| Disco C: | 527,2 GB livres de 952,8 GB | `Get-PSDrive C` |
| SO | Windows NT 10.0.26300.0 | `[System.Environment]::OSVersion` |
| Python | 3.12.10 (`.venv`, jsonschema 4.23.0) | `.venv\Scripts\python.exe --version` |
| Node | v26.13.1 | `node --version` |
| Git | 2.56.0.windows.4 | `git --version` |
| Docker | CLI 29.9.3, **engine inacessível** (npipe) | `docker version` |

## Limites operacionais aplicados (§28)

| Limite | Valor | Estado |
|---|---|---|
| Workers simultâneos | 2 | declarado, a medir em F1 |
| RAM por worker | 8 GiB | declarado |
| RAM reservada ao sistema | ≥ 8 GiB | declarado |
| Retries após a tentativa inicial | 3, só em falha transitória | declarado |
| Checkpoint por tarefa | a cada 45 min | declarado, a implementar em F1 |
| VRAM total do workload na T600 | 3,5 GiB | declarado; acima disso, CPU ou `BLOCKED` |
| Timeout por ferramenta | específico, nunca matar processo alheio | prática atual |

Nenhum limite acima foi ainda medido em execução — são o teto declarado, não resultado. Os primeiros
números reais entram no relatório de F1 (benchmark G1) e substituem esta tabela.

## Perfis

| Perfil | Requisitos | Disponível hoje |
|---|---|---|
| `minimal` | Python local, sem Docker, sem GPU | **sim** — é o perfil em uso |
| `standard` | dependências locais + Docker quando existir | **não** — engine Docker inacessível |
| `full` | GPU homologada e ferramentas locais | **parcial** — T600 presente, nenhum benchmark de workload |
| `cloud` | provedores remotos com credencial autorizada | **não verificado** — nenhuma chamada paga autorizada |

## Consequências declaradas

- Mobile iOS e robótica física são extensões dependentes de ambiente: sem macOS/Xcode e sem hardware,
  o estado é `NOT_TESTED`, nunca `PASS`.
- Sandbox de contêiner depende do Docker engine; enquanto indisponível, isolamento por processo/worktree
  é a alternativa, e o item D2 da matriz não pontua.
- Render 3D cabe no perfil `full` apenas dentro de 3,5 GiB de VRAM; acima disso, `BLOCKED` com registro,
  sem fallback inventado.

## Como reprovar este documento

`README` não substitui medição: se a máquina mudar (RAM, GPU, Docker), este arquivo fica desatualizado.
A revalidação é rodar os mesmos comandos da primeira tabela e comparar. Data da última medição:
2026-11-28.
