# Troubleshooting — dz23-arsenal

Cada entrada segue o formato: **sintoma → causa provável → como confirmar → correção**. Comandos são
os que existem no repositório; nada aqui é inventado.

## Diagnóstico rápido

Sempre comece por aqui:

```bash
python scripts/dz23-install.py doctor --json
python scripts/dz23-install.py doctor --deep     # inclui handshake do MCP
```

O doctor classifica cada item e diz o que está `MISSING`, `NEEDS_RESTART`, `NEEDS_AUTH` ou `NOT_TESTED`.

## PATH e "comando não encontrado"

**Sintoma:** `doctor` mostra `MISSING` para algo que você acabou de instalar.
**Causa:** o binário entrou no PATH de outro shell/sessão; ou o instalador foi `--user` e o diretório
não está no PATH.
**Confirmar:** `where <programa>` (Windows) ou `command -v <programa>` (Linux/macOS).
**Correção:** feche e reabra o terminal; se persistir, adicione o diretório do binário ao PATH do seu
perfil. Reabra o doctor.

## Docker: "CLI presente, engine não responde"

**Sintoma:** `docker --version` funciona, `docker info` falha; doctor mostra `NEEDS_RESTART`.
**Causa:** engine não iniciada (Docker Desktop fechado, serviço parado, WSL sem engine).
**Confirmar:** `docker info` — erro de conexão com `npipe` (Windows) ou `/var/run/docker.sock` (Linux).
**Correção:** inicie o Docker Desktop/serviço e espere o engine subir; repita `docker info`.
**Se não houver permissão:** no Linux, o usuário precisa estar no grupo `docker` — isso exige relogar.

## MCP não inicia com `initialize`

**Sintoma:** o cliente MCP conecta e o servidor morre; `doctor --deep` mostra `BLOCKED`.
**Causa mais comum:** variável de ambiente `DZ23_*` herdada e inválida (provedor genérico sem
`BASE_URL`) — o servidor sai com `config_invalid` (exit 78). Também ocorre em diretório errado.
**Confirmar:** rode o servidor à mão e leia o erro:

```bash
cd mcp/dz23-subagents-universal-mcp
node src/index.js --stdio
```

**Correção:** limpe as variáveis `DZ23_*` da sessão ou configure-as corretamente; confirme o
`package.json` (`bin` aponta para `./src/index.js`).

## Skills não aparecem no harness

**Sintoma:** instalação diz 20 skills, mas o harness não lista nenhuma.
**Causa:** destino de descoberta diferente do que o harness lê.
**Confirmar:**

```bash
python scripts/dz23-install.py doctor --json   # campo "skills"
```

**Correção:** instale no destino do seu harness (`install --dest`) ou crie o link de
`~/.agents/skills` para o diretório que ele lê. Ver [COMPATIBILITY.md](COMPATIBILITY.md).

## Autenticação de harness (`NEEDS_AUTH`)

**Sintoma:** doctor mostra `NEEDS_AUTH` para Claude Code, Codex, Qwen ou Cursor.
**Causa:** CLI instalada, login não detectado (sem arquivo de credencial).
**Correção:** faça login pelo fluxo oficial do próprio CLI. **O Arsenal nunca pede, lê ou grava sua
credencial** — ele só verifica presença de arquivo.

## Playwright instalado, navegador ausente

**Sintoma:** skill E2E instala, mas não abre navegador.
**Causa:** pacote Playwright presente, binários de browser não baixados.
**Confirmar:** rode o comando de verificação do próprio Playwright.
**Correção:** instale os navegadores pelo comando oficial do Playwright. Sem isso a skill declara
`BLOCKED_BY_EXTERNAL_DEPENDENCY` — não `PASS`.

## Permissão negada ao instalar/rollback

**Sintoma:** erro de permissão no destino.
**Causa:** destino protegido (ex.: diretório do sistema).
**Correção:** use `--dest` para um diretório do usuário. **Não** rode o instalador com `sudo`.

## Rollback removeu pouco (ou nada)

**Sintoma:** `rollback` diz que reverteu 0.
**Causa:** o manifesto vive no destino; se você instalou com `--dest` diferente do que está usando
agora, ele não é encontrado.
**Confirmar:** procure `.dz23-install-manifest.json` no destino usado.
**Correção:** repita o rollback com o mesmo `--dest` da instalação.

## Quality gate falha em `links` ou `consistencia`

**Sintoma:** gate vermelho com mensagem de link quebrado ou dado contraditório.
**Causa:** documento citando arquivo inexistente, número divergente ou relatório fora de sincronia.
**Correção:** rode o verificador específico e leia a linha apontada:

```bash
python scripts/check-links.py
python scripts/valida-consistencia.py
python scripts/verifica-evidencias.py
```

Se você mudou números medidos, regenere quem depende deles:
`python scripts/gera-inventario-publico.py && python scripts/gera-readme.py && python scripts/gera-dependencias.py`.

## Windows: acentos corrompidos na saída

**Sintoma:** acento sai como sequência de dois caracteres estranhos (mojibake), por exemplo o cedilha aparece como `Ã` seguido de outro símbolo.
**Causa:** console em cp1252 e saída UTF-8.
**Correção:** `chcp 65001` ou use Windows Terminal. O gate tem um autoteste específico para isso
(`gate:autoteste-encoding-cp1252`).

## Onde procurar mais

- [DEPENDENCIES.md](DEPENDENCIES.md) — o que cada capacidade exige
- [COMPATIBILITY.md](COMPATIBILITY.md) — estado por plataforma e harness
- [LIMITATIONS.md](LIMITATIONS.md) — o que não está provado
- [INSTALL.md](INSTALL.md) — contrato de instalação e rollback
