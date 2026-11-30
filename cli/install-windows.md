# Instalação no Windows

> Comandos reais do repositório. Nada aqui instala sozinho: cada passo é seu.

## 1. Pré-requisitos mínimos

```powershell
winget install Python.Python.3.12
winget install Git.Git
```

Feche e reabra o terminal depois (PATH).

## 2. Diagnóstico

```powershell
git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git
cd dz23-arsenal
python scripts/dz23-install.py doctor
```

Classificações possíveis: `PRESENT_OK`, `MISSING`, `INCOMPATIBLE`, `NEEDS_AUTH`, `NEEDS_RESTART`,
`NOT_TESTED`, `UNSUPPORTED`, `BLOCKED`. `MISSING` só bloqueia a skill que depende daquele programa.

## 3. Plano do perfil

```powershell
python scripts/dz23-install.py plan --perfil developer
```

Saída JSON: o que copiaria, bytes, dependências faltando e o comando sugerido do gerenciador nativo.
**Nada é executado.**

## 4. Instalação

```powershell
python scripts/dz23-install.py install --dry-run     # veja o que faria
python scripts/dz23-install.py install               # instala em %USERPROFILE%\.agents\skills
```

Aprovação parcial: `install --only dz23-project-governance,dz23-backend-data-architect`.
Retomada após interrupção: `install --resume`.

## 5. Verificação

```powershell
python scripts/dz23-install.py verify                # hash do instalado contra o repo
python scripts/dz23-install.py doctor --deep         # ambiente + handshake do MCP
python scripts/quality-gate.py                        # 140 checks
```

## 6. Descoberta pelos harnesses

| Harness | Diretório lido |
|---|---|
| Claude Code | `%USERPROFILE%\.claude\skills` (diretório próprio, **não** junction, nesta máquina) |
| Codex | `%USERPROFILE%\.agents\skills` (alvo universal) |
| DeepSeek Harness | `%USERPROFILE%\.agents\skills` |
| Cursor | `%USERPROFILE%\.agents\skills` |

## 7. Desfazer

```powershell
python scripts/dz23-install.py rollback
```

Remove apenas o que o manifesto registrou. Não toca em skill que você instalou por fora.

## 8. Problemas comuns no Windows

| Sintoma | Causa | Correção |
|---|---|---|
| `python` não reconhecido | PATH da instalação nova | reabra o terminal; confira `where python` |
| Acento quebrado no console | code page cp1252 | `chcp 65001` ou Windows Terminal |
| Docker `NEEDS_RESTART` | Docker Desktop fechado | abra o Docker Desktop e espere o engine |
| `ExecutionPolicy` bloqueia script | política do PowerShell | rode `python ...` (não `.ps1`) ou ajuste a política **conscientemente** |
