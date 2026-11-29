# Fase 3 — Qualidade e contrato

**Data:** 2026-11-29 · **Reconstruído em:** 2026-11-29 (auditoria AUD-004) · **Estado:** GO

> Este relatório **não existia**: a auditoria de 2026-11-29 apontou que `docs/PHASE-3-REPORT.md` era
> citado e ausente. Ele foi reconstruído a partir de commits, código e testes que já estavam no
> repositório — não é relato retroativo de memória, é leitura do que ficou.

## 1. O que o §26 pede de F3

Qualidade de código medida, não declarada: complexidade sob controle, código morto visível, revisão de
diff obrigatória e **contrato de ferramenta que não muda sem teste de compatibilidade**.

## 2. Entregas da fase, com o artefato que as sustenta

| Item | Entrega | Evidência |
|---|---|---|
| F2 | Medidor de complexidade com baseline de 554 funções | `scripts/mede-complexidade.py`, `docs/complexidade-baseline.json` |
| F4 | Revisor de diff com 6 regras sobre linhas adicionadas | `scripts/revisa-diff.py` + autoteste |
| F5 | Detector de código morto (dependência e export) | `scripts/checa-codigo-morto.py` + triagem em `docs/codigo-morto-triagem.json` |
| F3 | Contrato de ferramenta congelado em 28 schemas | `scripts/checa-contrato-ferramentas.py`, `docs/contrato-ferramentas.json` |

## 3. Contrato de ferramenta (o item F3 da matriz)

Pacote `dz23-subagents-universal-mcp`, versão 4.4.1, **28 ferramentas**. O snapshot é hash de
`nome + inputSchema + outputSchema`; título e descrição ficam fora porque mudá-los não quebra cliente.

Mudar schema exige subir a versão do pacote — verificado por controle negativo: hash forjado em
`delegate` reprova com `contrato de ferramenta mudou sem subir a versão do pacote`.

## 4. Complexidade e código morto

- Baseline de **554 funções**; pior caso histórico `previous` com complexidade **61** em `core.js`,
  justificado como dívida com teto, não como normalidade.
- Código morto: **25 exports sem referência** em teste, documentação ou pacote. Triados em
  `docs/codigo-morto-triagem.json`; **não removidos** porque o pacote publica `src/` inteiro e remoção
  é breaking change sem bump.

## 5. Defeitos encontrados e corrigidos nesta fase

1. `revisa-diff.py` perdia o padrão de *erro engolido* em `except`/`catch` de duas linhas — corrigido
   com lookback.
2. `checa-codigo-morto.py` acusava `undici` como dependência morta, mas ela é carregada por
   `import()` dinâmico. Ciclo vermelho → correção → verde, com efeito medido: **26 → 25 achados**.
3. O próprio medidor de complexidade quebrou em fixtures fora do repo (`relative_to` explodia) —
   corrigido com caminho relativo tolerante.

## 6. Verificação

| Checagem | Resultado |
|---|---|
| `python scripts/checa-contrato-ferramentas.py --check` | 28 contratos idênticos ao snapshot |
| `python scripts/checa-codigo-morto.py --autoteste` | verde (fixture limpa sem achado) |
| `python scripts/mede-complexidade.py` | baseline respeitado |
| `python scripts/revisa-diff.py` | 0 achados no diff da correção |

## 7. Decisão

**GO.** A fase fechou os três verificadores de qualidade e o contrato de ferramenta, e deixou o
código morto triado em vez de apagado às cegas. Placar da matriz na época: **58/100** (F completo).
