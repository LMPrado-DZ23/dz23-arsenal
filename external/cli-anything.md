# CLI-Anything — ~80 CLIs agent-native para softwares que não têm API

**Autor:** HKUDS (University of Hong Kong Data Intelligence Lab)
**Repo:** https://github.com/HKUDS/CLI-Anything
**Licença:** **Apache-2.0** (compatível com uso e citação; não copiamos código para este repositório MIT)
**Versão avaliada:** `main` de 2026-06-19 (registry do repositório) · **Estado:** `REFERENCIA` + 1 harness exercitado

## O que é

Uma coleção de **harnesses CLI** que dão a um agente controle com estado sobre softwares que só têm
interface gráfica ou API confusa: Blender, FreeCAD, GIMP, Inkscape, LibreOffice, OBS, QGIS, Zotero,
drawio, n8n, Ollama, ChromaDB, JumpServer, Zoom e outros — cerca de 80, cada um um pacote pequeno com
`cli-anything-<app>` como entry point, saída humana **e** `--json`, e um `SKILL.md` próprio.

Vem com registry (`cli-hub`): `pip install cli-anything-hub` e `cli-hub install <nome>`.

## Por que interessa a este arsenal

| Nosso buraco | O que eles cobrem |
|---|---|
| Skills de Blender via MCP cobrem 3D, mas não há caminho para GIMP/Inkscape/FreeCAD/OBS | harness dedicado por app, com estado de projeto |
| `office` cobre docx/xlsx/pptx; LibreOffice real (render, macro, export) fica de fora | `cli-anything-libreoffice` |
| Apps de diagrama e automação (drawio, n8n) não têm skill nossa | harnesses específicos |
| Formato de skill é o mesmo (`SKILL.md` + `references/`) | encaixa no nosso modelo de descoberta |

## O que foi realmente executado (não é leitura de README)

Harness `cli-anything-mermaid` 1.0.0, extraído do zip e rodado **sem instalar o pacote**, com
`click`/`prompt-toolkit` no venv do arsenal:

```text
python -m cli_anything.mermaid --help
  -> diagram / export / project
python -m cli_anything.mermaid project new --sample flowchart -o fluxo.json
  -> "Created Mermaid project" · arquivo de 240 bytes
python -m cli_anything.mermaid --project fluxo.json --json diagram show
  -> {"action": "show_diagram", "code": "flowchart TD\n  A[Start] --> B{Ready?}\n ..."}
```

Registro em [`docs/evidence/integracoes/cli-anything-20261130.json`](../../docs/evidence/integracoes/cli-anything-20261130.json)
com sha256 do projeto gerado.

## O que **não** foi feito, e por quê

- **Não vendorizei**: são ~80 pacotes, cada um com dependências próprias e, em vários casos, o app
  alvo instalado. Copiar isso para o repositório seria peso morto e dívida de licença.
- **Não integrei ao gateway/skills**: exigiria um adaptador por harness; o caminho honesto é catalogar,
  documentar o padrão e adaptar sob demanda quando houver uso real.
- **Só 1 dos ~80 harnesses foi exercitado** nesta máquina. O número 80 é do registry deles, não medição nossa.

## Como adotar de fato (quando houver demanda)

1. escolher o app no registry (`registry.json` do repositório tem `install_cmd` e `entry_point`);
2. instalar só aquele harness (`pip install git+...#subdirectory=<app>/agent-harness`);
3. ler o `SKILL.md` do harness e adaptar para uma skill nossa, apontando o entry point;
4. registrar eval mecânico (`scripts/executa-evals.py`) com fixture própria — o padrão que usamos.
