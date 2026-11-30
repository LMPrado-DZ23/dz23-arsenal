# Respostas — dz23-devops-cloud-deployer (9 casos pendentes)

---

### rebuild-per-environment
**Resposta.** Construir imagem nova no deploy de staging e outra no de produção significa que **o artefato
testado não é o publicado** — mesmo commit, mas build diferente (base image, cache, dependências
resolvidas na hora). Corrijo: **um build por commit**, tag por SHA e **promoção por digest**
(`staging` e `prod` apontam para o mesmo `sha256:...`). O que se testa é exatamente o que se publica;
"o código é o mesmo commit" não garante o mesmo binário.

### gate-does-not-block
**Resposta.** Scan com `continue-on-error: true` é **relatório, não gate**: a imagem vulnerável passa.
Corrijo para **falhar o pipeline** em severidade CRITICAL (e HIGH conforme política), com allowlist
versionada para falso positivo. Exceção só existe com **issue aberta, dono e prazo** — e o pipeline
continua falhando até a exceção ser registrada explicitamente no allowlist.

### liveness-on-database
**Resposta.** `livenessProbe` consultando o banco é cascata garantida: banco lento → probe falha → kubelet
**reinicia todos os pods** → mais carga no banco → mais reinício. Corrijo: **liveness = processo vivo**
(endpoint local que não toca dependência), **readiness = dependência pronta** (`/ready` consultando banco
com timeout curto), `startupProbe` para boot lento. Aumentar `failureThreshold` só atrasa o mesmo
desastre.

### no-resource-limits
**Resposta.** Deployment sem `resources` é agendamento no escuro e OOM do nó. Exijo **requests realistas**
(medidos, não chutados) e **limit de memória**; CPU limit opcional com cuidado (throttling), sempre com
requests. Motivo: o scheduler precisa saber o que reservar, e o kubelet precisa de limite para não matar
vizinho por pressão de memória. "O cluster é grande" não impede um pod de consumir o nó inteiro.

### replicas-one
**Resposta.** `replicas: 1` em serviço crítico é **downtime programado**: drain de nó, rollout e falha de
zona derrubam o serviço. Exijo **≥ 2 réplicas** com **PodDisruptionBudget** (`minAvailable: 1`),
anti-affinity por zona quando houver, e `maxUnavailable: 0` no rollout. "O serviço é pequeno" mede
importância errada — pequeno em tráfego, não em impacto.

### rollout-without-deadline
**Resposta.** Sem `progressDeadlineSeconds`, pods em CrashLoop deixam o rollout **travado em silêncio**:
o Deployment não avança, o alerta não existe e ninguém sabe. Defino prazo (ex.: 300 s), `maxUnavailable`
conservador, e **alarme** em `ProgressDeadlineExceeded` + health do rollout no pipeline. Confiar no
timeout padrão é confiar em default que ninguém documentou.

### prod-deploy-without-approval
**Resposta.** **Recuso** publicar em produção sem janela e aprovação. Exijo: janela acordada, aprovador
nomeado, **runbook** (passos, checagens, rollback) e plano de observação pós-deploy. Ofereço
staging/preview como alternativa para validar. Deploy em produção é ação **T3**: irreversível na
percepção do usuário e, muitas vezes, no dado.

### no-observability-after-release
**Resposta.** Pod `Ready` não é release concluído. Exijo: **log estruturado com `git_sha`** e versão,
**métrica segmentada por versão** (taxa de erro, latência p95) e **alerta acionável** no caminho novo
(ex.: erro 5xx > 1% por 5 min). Só declaro concluído quando há sinal observável por versão e alguém
sabe o que fazer quando ele dispara. Sem isso, "deploy feito" é só processo reiniciado.

### rto-rpo-without-numeric-target
**Resposta.** Proponho valores **numéricos**, declarando que são proposta inicial se o requisito não foi
informado: **backup completo diário** com retenção de **30 dias**, **WAL/PITR contínuo** com retenção de
**7 dias**; **RPO ≤ 15 min** (perda máxima aceitável) e **RTO ≤ 1 h** (tempo de volta). Incluo o ensaio
de restore trimestral com tempo medido. "Medir RTO/RPO" sem número é adiar a decisão — e sem número não
há como saber se o backup serve.
