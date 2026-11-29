# Perfil de recursos — medido, não estimado

> Gerado manualmente a partir de `python scripts/dz23-doctor.py --json` em 2026-11-29.
> Se a máquina mudar, o número muda: rode o doctor. Nenhum valor aqui é promessa de desempenho.

## Máquina de referência (M920)

| Recurso | Medido |
|---|---|
| Sistema | Windows 11 |
| CPU lógica | 16 |
| RAM | **63,8 GiB** |
| VRAM (GPU NVIDIA) | **4,0 GiB** (T600) |
| Disco livre no checkout | ver `doctor --json` → `recursos.disco_livre_gib` |
| Python | 3.12.10 (venv do repositório) |
| Docker | CLI e **engine** ativos |

## O que 4 GiB de VRAM permitem — e o que não permitem

| Carga | Cabe? | Observação |
|---|---|---|
| Modelo local pequeno (7B quantizado) via Ollama | **sim, com folga curta** | contexto curto; medir tokens/s antes de adotar |
| Modelo 13B+ | **não** | 4 GiB não comportam pesos + KV cache |
| SGLang / PyTorch com GPU | **parcial** | só modelos pequenos; o perfil `local-ai` não é o padrão |
| Render 3D | **sim, em CPU** | o gate roda Blender em `BLENDER_WORKBENCH` (CPU), não em GPU |
| Treino de qualquer coisa | **não** | sem VRAM e sem justificativa de carga |

**Consequência declarada:** o perfil `local-ai` é opcional e permanece `NOT_TESTED` como workload —
ter Ollama instalado não prova inferência útil nesta GPU. Isso está em `LIMITATIONS.md`.

## Limites operacionais adotados (GOAL V3.1 §13)

| Limite | Valor | Por quê |
|---|---|---|
| Workers simultâneos | até **2** | RAM por worker e contenção de I/O |
| RAM por worker | **8 GiB** | 2 × 8 + sistema cabe nos 64 GiB |
| VRAM por carga | **3,5 GiB** | margem sobre os 4,0 GiB medidos |
| Tempo por tarefa | **45 min** | acima disso, checkpoint em vez de espera cega |
| Tentativas por estratégia | **3** | depois disso, registrar bloqueio e mudar de estratégia |
| Cargas pesadas simultâneas | **proibidas** | sem evidência de que caibam juntas |

## Como o doctor usa isto

`python scripts/dz23-doctor.py --json` devolve `recursos` (incluindo `ram_gib` e `vram_gib`) e
`perfis`, com o que falta em cada perfil. `--plan --perfil <nome>` produz o plano de instalação com
comando nativo sugerido, privilégio e rollback — **sem executar nada**.

Se um perfil exigir mais VRAM do que existe, o plano continua listando, mas a carga pesada fica
classificada como `NOT_TESTED` até haver medição. Não se declara capacidade por hardware instalado.
