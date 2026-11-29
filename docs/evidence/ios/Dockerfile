# Dockerfile — toolchain iOS sem macOS (GOAL V3.1 §11)
#
# Constrói, uma vez, tudo o que o xtool precisa em Linux:
#   libplist -> libimobiledevice-glue -> libtatsu -> libusbmuxd -> libimobiledevice -> xtool
#
# Uso:
#   docker build -f docs/evidence/ios/Dockerfile -t dz23-xtool:1 .
#   docker run --rm dz23-xtool:1 xtool --help
#
# A imagem é grande e não é publicada: serve para provar viabilidade e evitar reconstruir a pilha
# a cada tentativa.
FROM swift:6.2-noble

ENV DEBIAN_FRONTEND=noninteractive \
    PKG_CONFIG_PATH=/usr/local/lib/pkgconfig

RUN apt-get -qq update && apt-get -qq install -y \
      git build-essential autoconf automake libtool pkg-config \
      libssl-dev libcurl4-openssl-dev zlib1g-dev liblzma-dev libbz2-dev \
    && rm -rf /var/lib/apt/lists/*

# Pilha de dependências na ordem que a prática mostrou necessária.
RUN set -eux; \
    for repo in libplist libimobiledevice-glue libtatsu libusbmuxd libimobiledevice; do \
      git clone --depth 1 "https://github.com/libimobiledevice/${repo}.git" "/tmp/${repo}"; \
      cd "/tmp/${repo}"; \
      if [ -x ./autogen.sh ]; then ./autogen.sh --without-cython || ./autogen.sh; fi; \
      make -j"$(nproc)"; make install; ldconfig; \
      cd /; rm -rf "/tmp/${repo}"; \
    done

# xtool com o patch de compatibilidade do Swift 6.2 (async em defer).
COPY docs/evidence/ios/xtool-swift62.patch /tmp/xtool-swift62.patch
RUN set -eux; \
    git clone --depth 1 https://github.com/xtool-org/xtool.git /opt/xtool; \
    cd /opt/xtool; \
    git apply -p1 /tmp/xtool-swift62.patch; \
    swift build -c release; \
    ln -sf /opt/xtool/.build/release/xtool /usr/local/bin/xtool; \
    xtool --help | head -5

WORKDIR /work
