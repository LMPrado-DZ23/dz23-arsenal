# Fase 7 — Compliance, aprendizado e robótica

**Data:** 2026-11-29 · **Estado:** GO · **Commit base:** `e15779b`

## 1. Regra do mandato aplicada ao pé da letra

A regra 2 do pedido define: "compliance, aprendizado e robótica/simulação devem estar
**individualmente homologados** para receber os dois pontos integrais." Não há média entre os três —
um reprovado zera o item. Por isso foram três implementações separadas, cada uma com o próprio
autoteste e o próprio controle negativo.

## 2. Compliance mobile — `scripts/checklist-compliance.py`

Sete gates objetivos, com casos positivos e negativos:

| Regra | O que exige |
|---|---|
| CMP-01 | `targetSdkVersion` ≥ 35 |
| CMP-02 | privacy policy em **https** |
| CMP-03 | permissão perigosa com finalidade declarada e sem uso não declarado |
| CMP-04 | todo dado coletado presente no data safety |
| CMP-05 | assinatura v2 ou superior |
| CMP-06 | exclusão de conta quando há login |
| CMP-07 | rastreamento declarado quando há SDK de anúncio |

Autoteste: descritor bom → **PASS**; descritor ruim → **FAIL nas 7**; e regra condicional **não pune**
quando o gatilho não existe (sem login, CMP-06 não falha). O laudo diz explicitamente que **não
garante aprovação de loja**.

## 3. Aprendizado versionado — `scripts/proposta-aprendizado.py`

Proposta com id, versão, motivo, **nota antes e depois**, rollback, aprovador e referência. O validador
recusa: sem rollback, sem aprovação humana, ou proposta que **piora** o resultado (depois < antes).

Ciclo provado no autoteste: aplica → conteúdo muda → reverte → conteúdo volta ao hash original. E o
caso que mais importa: se o alvo foi alterado **depois** da aplicação, o rollback **recusa** — rollback
cego sobrescreve trabalho de outra pessoa.

## 4. Robótica por simulação — `scripts/simula-robo.py`

Cinemática diferencial com integração de Euler, teto de velocidade linear e angular, raio de segurança
e telemetria por passo. Limite não é sugestão: comando acima do teto é truncado **e marcado**;
obstáculo dentro do raio força `v=0` com `parada_de_emergencia`.

Autoteste cobre reta (x=0,5 em 10 passos), rotação com truncamento (π/2 pedido → 1,5 rad aplicado e
marcado), parada de emergência, obstáculo distante sem interferência e **hardware sempre
`NOT_TESTED`**.

Defeito meu: o teste de rotação esperava 90° quando eu pedia `omega = π/2 > 1,5` — o limitador estava
certo e o teste errado. Corrigi a expectativa para o valor truncado e passei a exigir a marcação.

## 5. Decisão

**GO.** C7 fechado com as três homologações. Placar **68/100**. F8 aberta.

## 6. O que ficou fora, declarado

- **Hardware robótico**: nenhum. `NOT_TESTED` no laudo, como o §17 manda.
- **Aprovação de loja**: não é prometida; o checklist é objetivo e aponta o que consultar.

## 7. Próxima ação

F8 — instalação limpa, atualização, desinstalação e rollback em ambiente temporário; SBOM, licenças e
manifests verificados; depois F9 com a certificação final.
