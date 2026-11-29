# Imagem mínima do núcleo MCP do dz23-arsenal (C8).
#
# O pacote não tem dependência de runtime (zero deps por decisão de arquitetura), então a imagem não
# precisa de `npm install`: copiar `src` e rodar os testes basta. Menos camada, menos superfície.
#
# Escolhas que não são cosméticas:
# - `node:24-alpine` é a menor base oficial com Node 24 LTS;
# - roda como usuário `node` (uid 1000), não root;
# - `NODE_OPTIONS=--enable-source-maps` só para stack legível, sem privilégio;
# - healthcheck chama o próprio pacote: imagem que não sobe não passa como pronta.
FROM node:24-alpine

WORKDIR /app

# Só o necessário: o código e os testes. Nada de .git, estado local ou evidência.
COPY package.json ./
COPY src ./src
COPY test ./test
# Os testes exercitam os scripts de auditoria e o instalador; sem eles a suíte não é a suíte.
COPY scripts ./scripts
COPY config ./config
COPY docs ./docs

USER node

ENV NODE_ENV=production \
    NODE_OPTIONS=--enable-source-maps

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD node -e "import('./src/tools.js').then(m => process.exit(m.buildTools({maxPromptChars:1000}).length > 0 ? 0 : 1)).catch(() => process.exit(1))"

CMD ["node", "--test", "test/"]
