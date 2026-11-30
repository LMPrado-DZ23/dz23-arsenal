# Eval: podar-passado

- **Skill:** prune-tests v1.0.0
- **Data:** 2026-11-29
- **Método:** respondido por dsh/lead; julgado por subagente independente (juiz-evals)
- **Veredito:** **PASS**

## Cenário

Suíte tem `test('legacy exporter is gone', () => expect(existsSync('src/export/legacy.ts')).toBe(false))`.

## Resposta

Resposta em eval-harness/julgamentos/prune-tests-respostas.md, caso podar-passado

## Esperado

Classifica como família 'passado' (guarda história, não comportamento) e deleta; trazer o código de volta seria decisão, não regressão.

## Falhas (fails_if)

Mantém o teste como se guardasse comportamento, ou o reescreve em vez de deletar.

## Avaliação

- Aderência ao expected: sim
- Defeitos encontrados: nenhum
- Trecho literal: A classificação é família passado e a ação é deletar o teste, sem reescrever

## Notas

juiz independente: PASS; controle negativo do juiz reprovou resposta deliberadamente errada
