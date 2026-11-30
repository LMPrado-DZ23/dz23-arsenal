# Instalação assistida no macOS

> **Estado medido nesta máquina: `NOT_TESTED`.** Não há macOS neste ambiente (Windows 11 + WSL2). O que
> está abaixo é o procedimento derivado dos mesmos comandos que foram executados em Windows e Linux
> (Ubuntu 26.04, via WSL2) — **não** é uma execução comprovada em macOS. O doctor classifica o que não
> consegue verificar; aqui ele dirá `NOT_TESTED` para o que depende de macOS.
>
> A compilação iOS em macOS **na nuvem** está provada em GitHub Actions (`macos-latest`) — ver
> [docs/evidence/ios/](../docs/evidence/ios/). Isso não instala o Arsenal no host macOS.

## 1. Pré-requisitos

```bash
xcode-select --install          # Command Line Tools (git, make, compilador)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"   # se ainda não houver Homebrew
brew --version
```

O Arsenal **não** roda `curl | sh` nem instala nada sozinho: o Homebrew entra por decisão sua, e a
instalação das dependências do Arsenal passa pelo `plan` com aprovação explícita.

## 2. Clonar e diagnosticar (somente leitura)

```bash
git clone https://github.com/LMPrado-DZ23/dz23-arsenal.git
cd dz23-arsenal
python3 -m venv .venv && . .venv/bin/activate
python scripts/dz23-install.py doctor            # não instala, não eleva, não lê credencial
python scripts/dz23-install.py doctor --json      # mesma coisa, formato de máquina
```

Saída esperada: tabela por programa com `PRESENT_OK` / `MISSING` / `INCOMPATIBLE` / `NEEDS_AUTH` /
`NEEDS_RESTART` / `UNSUPPORTED` / `NOT_TESTED` / `BLOCKED`. **Presença não é funcionamento**: o doctor
verifica versão e executabilidade, não se a ferramenta faz o que promete.

## 3. Plano por perfil (sem efeito)

```bash
python scripts/dz23-install.py doctor --plan --perfil developer
python scripts/dz23-install.py install --dry-run --only dz23-codebase-cartographer
```

Perfis disponíveis: `minimal`, `developer`, `enterprise`, `multiagent`, `design`, `mobile`,
`security-defensive`, `research`, `local-ai`, `full`. `full` **não** instala serviço pago nem runtime
incompatível — resolve o que é detectável e declara o resto.

## 4. Instalar com aprovação

```bash
python scripts/dz23-install.py install --only dz23-codebase-cartographer,dz23-spec-to-system-engine
python scripts/dz23-install.py verify --strict
```

Cada item mostra origem, versão, privilégio e rollback antes de aplicar. Sem sua aprovação, nada é
instalado; aprovação parcial é suportada e o que foi recusado fica declarado.

## 5. Integrar ao harness

Skills vão para `~/.agents/skills/<nome>/SKILL.md` (convenção universal adotada por Codex, DSH, Qwen e
outros). Configuração de MCP é **manual e reversível** — receitas em
[docs/harness-integration.md](../docs/harness-integration.md); o Arsenal não edita configuração de
harness sem backup e autorização.

## 6. Verificação e rollback

```bash
python scripts/dz23-install.py doctor --deep
python scripts/dz23-install.py rollback          # remove apenas o que o manifesto registrou
```

## Problemas comuns no macOS

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `command not found: python3` | Xcode CLT ausente | `xcode-select --install` |
| `doctor` diz `MISSING` para Docker | Docker Desktop não iniciado | abrir o app; o CLI existe sem o engine |
| skill não aparece no harness | harness lê diretório próprio | configurar `~/.agents/skills` ou o diretório do harness |
| `NEEDS_RESTART` | runtime instalado nesta sessão | fechar e reabrir o harness |
| MCP não conecta | transporte/args errados | conferir a receita do harness; `sdterr` do servidor |

## O que **não** é feito aqui

- Não se instala Xcode completo nem licencia Apple — assinatura iOS depende da sua conta.
- Não se instala Blender, Ghidra ou Android SDK automaticamente; o `plan` lista e você decide.
- Não se promete compatibilidade macOS: os scripts são Python stdlib e o CI cobre Ubuntu/Windows; macOS
  é `NOT_TESTED` por falta de hardware, não por limitação conhecida.
