# DECISIONS — índice de ADRs

Registro das decisões estruturais do dz23-arsenal (§27 do Goal Master v2.0). Cada ADR tem data,
contexto, alternativas consideradas, decisão, impacto e reversibilidade. Decisão de política
(permissões, licença excepcional, pesos de certificação) exige checkpoint humano; decisão técnica
rotineira dentro do escopo não.

| ID | Data | Decisão | Impacto | Reversibilidade |
|---|---|---|---|---|
| ADR-0001 | 2026-11-28 | Reutilizar `mcp/dz23-subagents-universal-mcp` como núcleo de orquestração | alto | média |
| ADR-0002 | 2026-11-28 | Matriz de certificação gerada de JSON, binária e congelada por hash | alto | alta |
| ADR-0003 | 2026-11-28 | Estado de execução gerado de JSON, com validador que recusa conclusão sem evidência | médio | alta |
| ADR-0004 | 2026-11-28 | Nenhuma das 28 fontes é incorporada ao repo nesta fase; `NOASSERTION` bloqueia incorporação | alto | alta |
| ADR-0005 | 2026-11-28 | Manter a prova cp1252 no gate, que reexecuta o gate inteiro | baixo | alta |

---

## ADR-0001 — `dz23-subagents` é o núcleo de orquestração

**Contexto.** O §7 exige DAG, scheduler, estados, retry, checkpoint, retomada e roteador de modelos,
e proíbe orquestrador concorrente. O pacote `mcp/dz23-subagents-universal-mcp` já implementa
`depends_on` com `max_attempts` (`src/mission-dag.js:26`), `resume_plan`
(`src/mission-manager.js:100`), persistência de `dag_state` (`src/insight-tools.js:76`) e roteamento
com cooldown, além de 296 testes próprios que rodam no gate.

**Alternativas descartadas.** (a) Escrever um `core/` novo em Python — duplicaria estados e criaria
dois donos da verdade; (b) adotar orquestrador de terceiro — criaria dependência sem teste e sem
licença verificada para incorporação.

**Decisão.** O núcleo é o pacote existente. O que faltar (estados do §7, allowlist de ferramentas por
agente, isolamento por worktree) entra como adaptação sobre ele, não como motor paralelo.

**Impacto.** F1 trabalha sobre um núcleo já testado; o risco migra de "construir DAG" para "mapear
estados e provar transições".

**Reversibilidade.** Média: se o pacote se mostrar inadequado, o contrato de missão fica isolado em
adapter e o resto do repositório não muda.

---

## ADR-0002 — Matriz de certificação é dado, não prosa

**Contexto.** O §25 fixa 47 itens binários e 100 pontos; o §21 exige que peso não mude entre
execuções. Documento mantido à mão apodrece — o `ARCHITECTURE.md` ainda dizia 109 checks quando o
disco tinha 118.

**Alternativas descartadas.** (a) Tabela Markdown escrita à mão; (b) planilha; (c) cálculo ad hoc no
relatório de fase.

**Decisão.** `docs/certification.json` é a fonte; `scripts/gera-certificacao.py` valida a
decomposição fixa, recusa peso diferente do §25 e grava `docs/matriz-congelada.json` com o sha256 do
JSON. `--check` no gerador reprova tabela que divirja.

**Impacto.** Nota recalculável e auditável; alteração de peso exige nova certificação, como o §21
determina.

**Reversibilidade.** Alta: o JSON é legível e o gerador é descartável.

---

## ADR-0003 — Estado de execução é dado, com validador

**Contexto.** O §3 exige estado por tarefa com aceite, evidência, último comando, resultado, bloqueio
e próxima ação, atualizado a cada lote. Texto livre permite "concluí" sem prova.

**Alternativas descartadas.** (a) `state.md` escrito à mão (o repositório já tem um, parado em
2026-11-18); (b) só o relatório de fase.

**Decisão.** `docs/execution-state.json` é a fonte; `scripts/gera-estado.py` gera
`docs/EXECUTION-STATE.md` e **recusa** tarefa concluída sem evidência, tarefa bloqueada sem causa,
fase inexistente e estado fora do contrato.

**Impacto.** O painel é vista derivada do plano, não narrativa paralela.

**Reversibilidade.** Alta.

---

## ADR-0004 — Nenhuma fonte incorporada nesta fase; `NOASSERTION` bloqueia

**Contexto.** O §5 manda escolher entre implementação nativa, componente incorporado, adaptação,
biblioteca, adaptador opcional ou referência. A medição de 2026-11-28 mostra 27 fontes ativas, 1
arquivada (UI-TARS) e 3 com licença `NOASSERTION` (raptor, raea, app-store-compliance).

**Alternativas descartadas.** (a) Incorporar RAPTOR/ARTEX por conveniência — AGPL e licença não
identificada impedem; (b) instalar todos os MCPs — anti-goal do §24.

**Decisão.** Fase F0 termina com 0 `VENDORED`: 4 `ADAPTED` (ideia/acervo já virou artefato próprio
com validador), 4 `OPTIONAL_ADAPTER` (ferramenta externa já conectada ou pronta para conectar), 19
`REFERENCE_ONLY`, 1 `BLOCKED` (RAEA, licença não legível).

**Impacto.** Nenhuma dívida de licença criada; a absorção real acontece por adaptação com teste.

**Reversibilidade.** Alta: incorporar depois exige licença lida e proveniência versionada.

---

## ADR-0005 — A prova cp1252 continua reexecutando o gate inteiro

**Contexto.** `scripts/prova-encoding-gate.py` roda o próprio gate sob `PYTHONIOENCODING=cp1252` para
provar que o gate sobrevive ao locale hostil. Custo medido: gate completo em ~6 min, sendo boa parte
da segunda passada.

**Alternativas descartadas.** (a) Remover a prova — foi ela que pegou o bug real de decodificação;
(b) reduzir a prova a um subconjunto de checks — enfraqueceria a garantia sem medir o risco.

**Decisão.** Manter como está. O custo é aceitável num gate de ~6 min e a alternativa é confiar em
argumento em vez de execução.

**Impacto.** CI e execução local pagam ~2x o tempo de uma passada.

**Reversibilidade.** Alta, com a ressalva de que reduzir a prova exige registrar o motivo.
