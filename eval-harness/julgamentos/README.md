# Julgamento independente de evals

## Por que existe

Os 210 casos de eval do repositório são cenários de julgamento. Registrá-los **sem** um leitor
independente transforma autoavaliação em número — o mesmo defeito que o projeto recusa em outras
áreas. Este diretório guarda o que foi julgado por **outro agente**, com o método declarado e a
evidência citada.

## O que é independência aqui — e o que não é

| | |
|---|---|
| **É** | Outro agente, com contexto próprio, sem ver o raciocínio do autor e sem acesso ao registro antes do julgamento. Recebe só `input`, `expected`, `fails_if` e a resposta. |
| **Não é** | Revisão humana. Não substitui um revisor que nunca viu a sessão. |
| **Não é** | Diversidade de modelo garantida: o juiz pode ser do mesmo provedor do executor; isso reduz, mas não elimina, viés de família. |
| **Não é** | Auditoria de amostra: julga o caso, não a qualidade geral da skill. |

## Protocolo

1. O executor (`dsh/lead`) produz a **resposta** de cada caso, sem consultar o gabarito de outro
   registro e sem ver o veredito antes.
2. A resposta é entregue ao juiz **junto com `input`/`expected`/`fails_if`** — nada além disso.
3. O juiz devolve, por caso: `PASS` · `PARTIAL` · `FAIL`, o trecho literal que sustenta e a cláusula
   não atendida quando for o caso. Regras: `PASS` só com todas as cláusulas do `expected`; na dúvida,
   rebaixa.
4. O veredito é gravado com `record-eval.py`, método
   `respondido por dsh/lead; julgado por subagente independente (juiz-evals)` e a citação como
   evidência.
5. Divergência entre o que o executor achava e o que o juiz decidiu é **registrada**, não apagada.

## Arquivos

| Arquivo | O que é |
|---|---|
| `<skill>-respostas.md` | as respostas do executor, uma por caso |
| `<skill>-julgamento.md` | a saída literal do juiz, com vereditos e citações |

## Limite declarado

O número publicado (`docs/inventario-publico.json`, `evals-results/`) só cresce com veredito gravado.
Caso julgado `PARTIAL`/`FAIL` **conta como registrado** e aparece como tal — não é convertido em
`PASS` nem removido do denominador.
