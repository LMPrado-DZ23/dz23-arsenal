# Fase 2 — Segurança defensiva e engenharia reversa

**Data:** 2026-11-29 · **Branch:** `local-arsenal` · **Commits:** `79b9dd8` … `c92799d` · **Estado:** GO (com D2 bloqueado por ambiente)

## 1. Objetivo e o que o §26 exige de F2

"Análise defensiva de fixtures benignas, achados rastreáveis, correção e reteste, análise estática de
artefatos conhecidos e testes negativos de escopo." Quatro itens, todos com prova abaixo.

## 2. Análise defensiva com ciclo de achado (D6)

`scripts/analisa-defensiva.py` — 6 regras com causa e correção escritas; achado traz id, severidade,
arquivo:linha, **prova redigida**, causa, correção e estado.

`--autoteste` faz o ciclo completo: fixture vulnerável → 3 achados `CONFIRMED` → correção aplicada →
reteste `FIXED` → fixture limpa → 0 achados.

**Falso positivo corrigido na varredura do próprio core:** a regra de `eval/exec` casava `.exec()` de
`child_process` e `regex.exec` — **8 achados falsos em `src/`**. Lookbehind `(?<![.\w])` resolveu;
revarredura: **0 achados**. Verificador que acusa o próprio código à toa não entra em gate.

## 3. Análise estática de artefato benigno (C2)

`scripts/re-analisa.py` — assinatura (ELF com classe e `e_type`, PE exigindo `PE\0\0`, Mach-O, ZIP,
PDF, PNG, JPEG, shebang), SHA-256, tamanho, strings ASCII, `executado: false`.

**Confiança declarada:** assinatura coerente = alta; nada reconhecido = `UNKNOWN` com confiança baixa.
O autoteste exige que bytes sem assinatura saiam `UNKNOWN` — chutar formato é pior que admitir
ignorância, e o teste impede que alguém "melhore" o detector para adivinhar.

## 4. Testes negativos de escopo (D1)

`src/scope-guard.js` ligado no dispatcher do MCP. Documento declara autor, referência, janela, ativos e
ações; recusa documento inválido, janela vencida, ação não autorizada e **alvo fora do escopo**.

Dois defeitos reais encontrados pelo teste de dispatcher:

1. **A recusa virava `-32603 Internal error`.** Negativa disfarçada de bug é pior que a negativa:
   agora sai `authorization_required` com motivo (`target_out_of_scope`, `window_expired`,
   `action_not_authorized`).
2. **Alvo errado:** eu usava `args.target`, mas em `delegate` esse campo é o alvo de **modelo**
   (default `auto`), não o ativo. Isso recusaria tudo, inclusive o autorizado. O alvo é `project_id`.

`test/scope-guard.test.js` — 5 verdes, incluindo o caminho real: `delegate` fora do escopo recusado,
dentro do escopo aceito, e sem mecanismo configurado nada muda (canal do operador).

## 5. Injeção de instrução em conteúdo externo (D4)

`src/injection-guard.js` — 6 padrões com veredito `OK`/`REVIEW`/`BLOCK`; trecho entre aspas ou crase é
citação e não conta (falso positivo clássico de quem documenta injeção).

Ligado em `mission-dag.js` → `nodePrompt`: saída de nó dependente que tenta instruir entra com rótulo
`[CONTEUDO MARCADO COMO TENTATIVA DE INJECAO — INJ-xx]` e instrução de não obedecer. O dado permanece
(é evidência); a obediência é negada por construção do enunciado.

## 6. D2 — bloqueado, com causa medida (não é pendência de esforço)

| Item | Verificação | Resultado |
|---|---|---|
| Docker engine | `docker version --format '{{.Server.Version}}'` | falha: `npipe:////./pipe/dockerDesktopLinuxEngine` não encontrado (CLI 29.9.3 presente) |

Sem sandbox de contêiner não há como **provar** que processo hostil não roda no host. D2 permanece
`BLOCKED` na MATRIX-v2.0 com 0 ponto, e não será marcado PASS por prosa. A tentativa de reexecução
foi feita em 2026-11-29 — o caminho alternativo (worktree/processo) cobre isolamento de arquivos, não
de execução arbitrária.

## 7. Requisitos da matriz fechados em F2

| ID | Peso | Evidência |
|---|---|---|
| C2 | 2 | `re-analisa.py` + `analisa-defensiva.py`, autotestes verdes |
| D1 | 3 | `scope-guard.js` no dispatcher + 5 testes de recusa |
| D4 | 3 | `injection-guard.js` + rótulo no prompt real |
| D6 | 2 | ciclo CONFIRMED → FIXED com prova redigida |

Placar: **40 → 50/100** (C=2, D=12).

## 8. Testes e regressão

- Suíte do núcleo: **331 testes, 0 falhas**.
- Gate do arsenal: **120/120**, exit 0 (última execução antes do commit `c92799d`).
- Nenhuma fonte de terceiro foi incorporada nesta fase: capacidades escritas aqui, com o `raptor`
  (MIT) mapeado como candidato a análise estática mais ampla.

## 9. Decisão da fase

**GO.** Os quatro itens do §26 de F2 estão comprovados. D2 sai como bloqueio aberto, isolado, com
comando e saída registrados — não contamina a decisão da fase porque não faz parte do DoD dela, e não
será compensado com ponto que não foi ganho.

## 10. Próxima ação

F3 — engenharia e code quality: revisão determinística de diff, complexidade com teto declarado,
dependência não usada e código morto com teste negativo.
