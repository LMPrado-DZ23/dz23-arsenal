# Fase 5 — Web e dados

**Data:** 2026-11-29 · **Estado:** GO · **Commit base:** `d2fb478`

## 1. O que o §26 pede de F5

"Extração de fixture web local com schema, deduplicação e proveniência; conector autorizado e
reconstrução visual testados."

## 2. Extração (C5) — `scripts/extrai-web.py`

Servidor HTTP efêmero em `127.0.0.1` servindo `docs/fixtures/web`; parser próprio; dedup por id com
registro da repetição; proveniência (url + instante UTC) por linha; validação contra
`docs/schemas/extracao-item.json` **antes** de exportar; JSON + CSV.

Evidência: 2 páginas, 4 linhas, **3 itens únicos**, 1 duplicata (`skill-governanca`) registrada, em
`docs/evidence/web/`. Controle negativo no `--autoteste`: item com `id` vazio tem de ser recusado.

## 3. Conector autorizado — `scripts/conector-autorizado.py`

Allowlist explícita em `docs/conectores.json` (origem, finalidade, autor, referência, expiração).
Recusas provadas no `--autoteste`, cada uma por motivo próprio:

| Caso | Resultado |
|---|---|
| origem declarada | lê e devolve proveniência |
| origem não declarada (outra porta) | `origem não declarada` |
| **redirect para origem não declarada** | recusado antes de seguir |
| entrada expirada | `autorização expirada` |
| esquema `file://` | `esquema não permitido` |

O caso do redirect é o que separa allowlist de sugestão: seguir `Location` sem revalidar transforma a
lista em decoração.

## 4. Reconstrução visual — `imgdiff.py` (skill replica-diff)

Modo layout, que ignora cor de propósito. Par próprio com um bloco deslocado: **76,0**, diferença
localizada em `x=0 y=240 w=480 h=160`. Par de referência do skill: 88,5. O medidor discrimina mudança
real e aponta a região.

## 5. Defeitos meus durante a fase

1. `.venv` sem Pillow — usei o Pillow do runtime do harness para gerar o par de imagens, sem instalar
   nada no projeto.
2. `NameError` no conector: atribuía `c_esq` e comparava `c_esquema`. O autoteste pegou na primeira
   execução.

## 6. Decisão

**GO.** Os três itens do §26 de F5 estão provados com artefato versionado. C5 fechado (2 pts).
Placar segue **64/100**; F6 aberta.

## 7. Próxima ação

F6 — design, 3D e multimídia: tokens e componentes utilizáveis, auditoria de acessibilidade, artefato
3D/multimídia validado e benchmark de recursos.
