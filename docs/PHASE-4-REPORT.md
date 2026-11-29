# Fase 4 — Computer use e mobile

**Data:** 2026-11-29 · **Commit base:** `88e809f` · **Estado:** GO no perfil declarado (Android emulado); iOS NOT_TESTED

## 1. O que o §26 exige de F4

"Operações locais controladas, E2E mobile nas plataformas declaradas, evidências de permissões, logs
e recuperação."

## 2. Mobile Android — executado de verdade, não simulado

O ambiente tinha o que o histórico dizia não existir: **`adb` e `emulator.exe` instalados** em
`%LOCALAPPDATA%\Android\Sdk`, com duas AVDs (`Pixel6_API36_root`, `medium_phone`) e imagem android-36.
A primeira rodada de F0/F2 declarou "sem device" — correto naquele momento (nenhum device conectado),
incompleto na conclusão (o emulador existia).

Emulador iniciado headless com aceleração WHPX, e o cenário executado por
`scripts/cenario-mobile.py`:

| Campo (§12) | Valor medido |
|---|---|
| Dispositivo | `sdk_gphone64_x86_64` (`emulator-5554`) |
| SO | Android **16** · SDK **36** · x86_64 |
| Build | `google/sdk_gphone64_x86_64/emu64xa:16/BE2A.250530.026.D1/13818094:user/release-keys` |
| Cenário | diagnóstico de dispositivo e captura de tela |
| Esperado | tela capturada e árvore de acessibilidade legível |
| Obtido | tela capturada e árvore de acessibilidade lida |
| Duração | 8,94 s |
| Veredito | **PASS** com validação vazia |

Artefatos versionados em `docs/evidence/mobile/`:

| Arquivo | Tamanho |
|---|---|
| `20261129T040551Z-tela.png` | 1.379.315 B |
| `20261129T040551Z-acessibilidade.xml` | 13.593 B |
| `20261129T040551Z-logcat.txt` | 13.032 B |

A árvore de acessibilidade é o ponto: sem ela, "screenshot bonito" não prova que a UI é navegável.
O script exige as duas coisas para dar PASS, e o autoteste reprova `PASS` sem screenshot.

## 3. iOS — NOT_TESTED, com causa

Host é Windows (`Win32NT`). Sem macOS/Xcode não há simulador iOS. O item permanece **NOT_TESTED** no
inventário universal — não foi convertido em PASS nem removido do denominador. Regra do §12 aplicada
literalmente: "sem ambiente iOS, declarar NOT_TESTED, não PASS".

## 4. Contrato do cenário mobile

`scripts/cenario-mobile.py` implementa o contrato do §12 com 11 campos obrigatórios e quatro
vereditos (`PASS`, `FAIL`, `NOT_TESTED`, `BLOCKED`). Sem device em estado `device`, ele **declara
NOT_TESTED** em vez de inventar sucesso — e o `--autoteste` prova as três reprovações (campo ausente,
PASS sem evidência, veredito inválido).

Defeito meu durante a construção: duas asserções do autoteste estavam invertidas (tratavam lista de
erros vazia como falha). O autoteste acusou na primeira execução.

## 5. Requisito fechado

| ID | Peso | Evidência |
|---|---|---|
| C4 | 2 | emulador Android 16 + 3 artefatos + veredito PASS; iOS NOT_TESTED declarado |

Placar: **58 → 60/100** (C=4).

## 6. O que falta para fechar F4

**C3** (computer use e ferramentas profissionais): operação local controlada com log redigido e
limite de diretório. O harness tem Desktop Commander e o núcleo tem `workspace_*` com
`workspaceRoots`/limites por arquivo, mas falta teste nosso de recusa fora da raiz — é o próximo item.

## 7. Decisão

**GO no perfil declarado.** Android provado com evidência completa; iOS declarado fora, com causa. O
perfil certificado de F4 é "mobile Android emulado", e isso será repetido no relatório final — não
como "mobile 10/10".
