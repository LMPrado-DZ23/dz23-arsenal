# Instalação — dz23-arsenal

Este documento descreve o que **existe de verdade** no repositório. Se um comando aqui não existir no
código, é bug de documentação — abra issue.

Contrato: **diagnóstico → plano → consentimento → instalação → verificação → rollback**.

## 1. Diagnóstico (somente leitura)

```bash
python scripts/dz23-install.py doctor          # relatório humano
python scripts/dz23-install.py doctor --json   # saída de máquina (schema 1)
python scripts/dz23-install.py doctor --deep   # + handshake do MCP (mais lento)
python scripts/dz23-install.py doctor --plan --perfil enterprise   # plano, sem executar
```

O doctor **não instala, não eleva, não abre rede por conta própria e não lê credencial**. Ele classifica
cada item:

| Classificação | Significado |
|---|---|
| `PRESENT_OK` | existe e responde |
| `MISSING` | não está no PATH nem em local conhecido |
| `INCOMPATIBLE` | existe, versão abaixo do mínimo |
| `NEEDS_AUTH` | CLI responde, login não detectado |
| `NEEDS_RESTART` | instalado, serviço/engine não responde (ex.: Docker CLI sem engine) |
| `NOT_TESTED` | presente, sem prova funcional (ex.: app sem CLI) |
| `UNSUPPORTED` | plataforma não suportada |
| `BLOCKED` | dependência externa impede a prova |

Exit codes: `0` sem pendência obrigatória · `1` há pendência · `2` erro de execução.


### Perfis

`--perfil` aceita `minimal`, `developer`, `enterprise`, `multiagent`, `design`, `mobile`,
`security-defensive`, `research`, `local-ai` e `full`. O doctor diz o que falta em cada um; o plano
mostra o comando nativo sugerido, o privilégio e o rollback — e **não executa nada**.

Recursos medidos desta máquina (RAM, VRAM, disco) ficam em [`docs/RESOURCE-PROFILE.md`](docs/RESOURCE-PROFILE.md).

## 2. Plano (sem efeito)

```bash
python scripts/dz23-install.py install --dry-run
```

Mostra exatamente quais skills seriam copiadas para o destino e o que seria pulado. Nada é escrito.


## 2.1 Plano, verificação, reparo e atualização

```bash
python scripts/dz23-install.py plan --perfil enterprise   # JSON: o que copiaria, bytes, gaps do perfil
python scripts/dz23-install.py verify                     # hash do instalado contra o repo (exit 1 se divergir)
python scripts/dz23-install.py verify --strict            # também falha se faltar skill
python scripts/dz23-install.py repair                     # recopia só o ausente/divergente
python scripts/dz23-install.py update                     # sinônimo de repair
```

**Aprovação parcial:** `install --only skill-a,skill-b` instala só o aprovado; o manifesto registra
apenas isso. **Retomada:** `install --resume` continua pelo journal se a execução foi interrompida
(e revalida o diretório — journal não é prova). **Concorrência:** um lock por destino impede duas
cópias simultâneas; lock órfão (mais de 15 min) é assumido com aviso.

## 3. Consentimento

Nenhuma instalação acontece sem aprovação explícita do dono da máquina. Ao usar um agente de IA, o
bloco de instalação assistida do [README](README.md) obriga o agente a apresentar o plano e esperar.

Sem consentimento: **só `--dry-run`**.

## 4. Instalação (apply)

```bash
python scripts/dz23-install.py install            # instala as 20 skills no destino padrão
python scripts/dz23-install.py install --dest ~/outro/lugar
python scripts/dz23-install.py install --force    # atualiza o que já existe
```

Destino padrão: `~/.agents/skills` (descoberta compartilhada por Claude Code, Codex, DeepSeek Harness
e Cursor — ver [COMPATIBILITY.md](COMPATIBILITY.md)).

O instalador grava um **manifesto** (`.dz23-install-manifest.json`) com o que instalou. É dele que o
rollback depende.

## 5. Verificação (verify)

```bash
python scripts/dz23-install.py doctor --deep      # ambiente + handshake MCP
python scripts/quality-gate.py                    # 125 checks offline
```

Smoke test por skill: cada `skills/<nome>/evals/evals.json` lista casos; `python scripts/run-evals.py
--list` mostra o que existe e `--report` mostra o que foi registrado como executado.

## 6. Atualização (update)

```bash
python scripts/dz23-install.py install --force
```

Idempotente: o que já está igual é pulado; o que mudou é substituído; o manifesto é atualizado.

## 7. Rollback

```bash
python scripts/dz23-install.py rollback --dry-run   # mostra o que sairia
python scripts/dz23-install.py rollback             # remove só o que o manifesto registrou
```

Rollback **não** remove skill que não instalou, nem arquivo do usuário, nem dependência compartilhada.

## 8. Desinstalação completa

Rollback de todas as instalações + remoção do diretório de destino, se você quiser:

```bash
python scripts/dz23-install.py rollback
rm -rf ~/.agents/skills        # opcional: só se o diretório for só do Arsenal
```

## 9. Plataformas

| Plataforma | Como | Estado |
|---|---|---|
| Windows | PowerShell ou `cmd`, Python no PATH | testado |
| Linux / WSL2 | `python3` | testado (host WSL2 e container) |
| macOS | `python3` | **não testado** — passo a passo em [`cli/install-macos.md`](cli/install-macos.md) |

## 10. Segurança

- Sem `curl | sh`, sem `irm | iex`, sem `sudo` automático.
- O instalador é offline: copia do checkout, não baixa nada.
- Doctor não expõe token; detecta autenticação por **presença de arquivo**.
- Ferramentas ofensivas (PentAGI e similares) **não** entram na instalação padrão.
