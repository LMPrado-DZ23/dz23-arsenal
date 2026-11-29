#!/usr/bin/env bash
# xtool-build.sh — tentativa reprodutível de toolchain iOS sem Mac (GOAL V3.1 §11).
#
# Roda em container Linux com Swift 6.2. Constrói do FONTE a pilha libimobiledevice (a de pacote do
# Ubuntu 24.04 não expõe a API de eventos que o xtool usa) e depois o próprio xtool.
#
# Não é instalação no host: é prova de viabilidade em ambiente descartável.
set -uo pipefail

echo "swift: $(swift --version 2>&1 | head -1)"
apt-get -qq update >/dev/null 2>&1
apt-get -qq install -y git build-essential autoconf automake libtool pkg-config \
  libssl-dev libcurl4-openssl-dev zlib1g-dev liblzma-dev libbz2-dev >/dev/null 2>&1

# Ordem de dependência descoberta na prática: libplist -> glue -> libusbmuxd -> imobiledevice.
for repo in libplist libimobiledevice-glue libusbmuxd libimobiledevice; do
  rm -rf "/tmp/$repo"
  if ! git clone --depth 1 "https://github.com/libimobiledevice/$repo.git" "/tmp/$repo" >/dev/null 2>&1; then
    echo "FALHA_CLONE $repo"
    continue
  fi
  (
    cd "/tmp/$repo" || exit 1
    ./autogen.sh --without-cython >/dev/null 2>&1 || ./autogen.sh >/dev/null 2>&1 || true
    make -j4 >/dev/null 2>&1 || { echo "FALHA_MAKE $repo"; exit 1; }
    make install >/dev/null 2>&1 || { echo "FALHA_INSTALL $repo"; exit 1; }
    ldconfig
    echo "BUILD_OK $repo"
  )
done

echo "libimobiledevice instalada: $(ldconfig -p | grep -c imobiledevice)"
echo "simbolo de eventos: $(nm -D "$(ldconfig -p | grep 'libimobiledevice-1.0.so' | awk '{print $NF}' | head -1)" 2>/dev/null | grep -c idevice_events || echo 0)"

rm -rf /tmp/xtool
if git clone --depth 1 https://github.com/xtool-org/xtool.git /tmp/xtool >/dev/null 2>&1; then
  cd /tmp/xtool || exit 1
  if swift build -c release 2>&1 | tail -3; then
    :
  fi
  if [ -x .build/release/xtool ]; then
    echo "BINARIO_OK"
    .build/release/xtool --help 2>&1 | head -12
  else
    echo "sem-binario"
  fi
else
  echo "FALHA_CLONE xtool"
fi
