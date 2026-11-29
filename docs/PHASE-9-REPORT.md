# Fase 9 — Certificação

**Data:** 2026-11-29 · **Reconstruído em:** 2026-11-29 (auditoria AUD-004) · **Estado:** GO com recertificação em curso

> Este relatório **não existia**: a auditoria apontou ausência de relatório de F9. Reconstruído a partir
> de `docs/certification.json`, dos commits e dos laudos de revisão.

## 1. O que o §26 pede de F9

Certificação final: nota recalculável por requisito, evidências coerentes, revisão independente real,
decisão GO/NO-GO e próximo comando registrados. Sem 10/10 com item aberto.

## 2. Como a nota é produzida

| Etapa | Comando | Saída |
|---|---|---|
| Matriz canônica | `docs/certification.json` | 47 requisitos, pesos binários |
| Congelamento de estrutura | `scripts/gera-certificacao.py` | `docs/matriz-congelada.json` com sha256 da estrutura |
| Matriz legível | `scripts/gera-certificacao.py` | `docs/CERTIFICATION-MATRIX.md` |
| Relatório final | `scripts/gera-relatorio-certificacao.py` | `docs/CERTIFICATION-REPORT.md` **derivado** |
| Evidências citadas | `scripts/verifica-evidencias.py` | 46 caminhos conferidos no disco |
| Consistência entre arquivos | `scripts/valida-consistencia.py` | 10 regras com controle negativo |

Nenhum desses artefatos é escrito à mão: `--check` em cada gerador reprova divergência.

## 3. Revisão independente (E5)

Duas sessões reais do **Codex CLI 0.171.0** (`codex exec --sandbox read-only`), sobre commits
diferentes:

| Sessão | Escopo | Achados | Resolução |
|---|---|---|---|
| 1 | até `247353f` | 1 bloqueador, 2 obrigatórios, 2 observações | todos corrigidos |
| 2 | `247353f..b59ae3f` | 1 bloqueador, 2 obrigatórios | 2 corrigidos, 1 aceito com justificativa |

O achado mais grave das duas: `deleteProject` lia a existência do projeto **fora** do lock e só
removia depois — outro processo podia recriar o projeto e a exclusão levava o novo. Corrigido com
leitura e remoção na mesma seção crítica.

## 4. Auditoria externa (ADENDO 01)

A certificação 100/100 declarada em `6b0a891` foi tratada como **provisória**: o ADENDO 01 apontou seis
achados de consistência (relatório contraditório, estado com bloqueios abertos, log de gate defasado,
relatório de fase ausente, mandato divergente, limitações desatualizadas). O tratamento está em
`docs/INDEPENDENT-AUDIT-REPORT.md`.

## 5. Decisão

**GO condicionado à recertificação**: a nota volta a valer quando os seis achados estiverem fechados,
o gate reexecutado no candidato final e a revisão independente da correção concluída. Enquanto houver
achado aberto, a nota do perfil é declarada como provisória.
