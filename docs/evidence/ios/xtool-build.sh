#!/usr/bin/env bash
# xtool-build.sh — tentativa reprodutível de toolchain iOS sem Mac (GOAL V3.1 §11).
#
# Roda em container Linux com Swift 6.2. Constrói do FONTE a pilha libimobiledevice (a de pacote do
# Ubuntu 24.04 não expõe a API de eventos que o xtool usa) e depois o próprio xtool.
#
# Ordem de dependência descoberta na prática:
#   libplist -> glue -> libtatsu -> libusbmuxd -> libimobiledevice -> xtool
#
# Não é instalação no host: é prova de viabilidade em ambiente descartável.
set -uo pipefail

export PKG_CONFIG_PATH="/usr/local/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
LOG=/tmp/xtool-build.log
: > "$LOG"

echo "swift: $(swift --version 2>&1 | head -1)"
apt-get -qq update >/dev/null 2>&1
apt-get -qq install -y git build-essential autoconf automake libtool pkg-config \
  libssl-dev libcurl4-openssl-dev zlib1g-dev liblzma-dev libbz2-dev >>"$LOG" 2>&1

falhou=0
for repo in libplist libimobiledevice-glue libtatsu libusbmuxd libimobiledevice; do
  rm -rf "/tmp/$repo"
  if ! git clone --depth 1 "https://github.com/libimobiledevice/$repo.git" "/tmp/$repo" >>"$LOG" 2>&1; then
    echo "FALHA_CLONE $repo"; falhou=1; continue
  fi
  (
    cd "/tmp/$repo" || exit 1
    if [ -x ./autogen.sh ]; then
      ./autogen.sh --without-cython >>"$LOG" 2>&1 || ./autogen.sh >>"$LOG" 2>&1
    fi
    make -j4 >>"$LOG" 2>&1 && make install >>"$LOG" 2>&1 && ldconfig
  ) || { echo "FALHA_BUILD $repo"; tail -8 "$LOG"; falhou=1; continue; }
  echo "BUILD_OK $repo"
done

echo "libimobiledevice em ldconfig: $(ldconfig -p | grep -c imobiledevice)"
if [ "$falhou" -ne 0 ]; then
  echo "VEREDITO=BLOCKED (dependencia C nao compilou)"
  exit 1
fi

rm -rf /tmp/xtool
if ! git clone --depth 1 https://github.com/xtool-org/xtool.git /tmp/xtool >>"$LOG" 2>&1; then
  echo "FALHA_CLONE xtool"; echo "VEREDITO=BLOCKED"; exit 1
fi
cd /tmp/xtool || exit 1
# Patch de compatibilidade Swift 6.2 (async em `defer`): aplicado só na cópia descartável.
if [ -f /repo/docs/evidence/ios/xtool-swift62.patch ]; then
  if git apply -p1 /repo/docs/evidence/ios/xtool-swift62.patch >>"$LOG" 2>&1; then
    echo "PATCH_OK swift62"
  else
    echo "PATCH_FALHOU (o upstream pode ter corrigido; ver log)"
  fi
fi
if swift build -c release >>"$LOG" 2>&1; then
  if [ -x .build/release/xtool ]; then
    echo "BINARIO_OK"
    .build/release/xtool --help 2>&1 | head -12
    echo "VEREDITO=PASS (toolchain compila e responde em Linux)"
    exit 0
  fi
fi
echo "FALHA_BUILD xtool"; tail -12 "$LOG"; echo "VEREDITO=BLOCKED"; exit 1
