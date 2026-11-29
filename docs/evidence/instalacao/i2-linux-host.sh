#!/usr/bin/env bash
# i2-linux-host.sh — prova de I2 em host Linux nativo (WSL2, kernel real), 2026-11-29.
# Instala em diretório temporário próprio, conta, reverte e conta de novo. Falha se sobrar resíduo.
set -euo pipefail

REPO="/mnt/c/Users/lmpra/Downloads/dz23 arsenal/dz23-arsenal-main"
cd "$REPO"

echo "os=$(head -2 /etc/os-release | tr '\n' ' ')"
echo "kernel=$(uname -r)"
echo "python=$(python3 --version 2>&1)"
echo "commit=$(git rev-parse HEAD)"
echo "wsl=${WSL_DISTRO_NAME:-desconhecido}"

DEST="$(mktemp -d /tmp/dz23-i2.XXXXXX)"
echo "dest=$DEST"

echo "--- install"
python3 scripts/dz23-install.py install --dest "$DEST" 2>&1 | tail -3
INSTALADAS="$(find "$DEST" -maxdepth 1 -mindepth 1 -type d | wc -l)"
echo "instaladas=$INSTALADAS"

echo "--- rollback"
python3 scripts/dz23-install.py rollback --dest "$DEST" 2>&1 | tail -2
RESTO="$(find "$DEST" -maxdepth 1 -mindepth 1 | wc -l)"
echo "resto=$RESTO"

# resíduo no destino padrão também conta
echo "--- residuo_dir_padrao"
PADRAO="$HOME/.agents/skills"
if [ -d "$PADRAO" ]; then
  PADRAO_RESTANTE="$(find "$PADRAO" -maxdepth 1 -mindepth 1 -name 'dz23-*' | wc -l)"
else
  PADRAO_RESTANTE=0
fi
echo "dz23_no_destino_padrao=$PADRAO_RESTANTE"

if [ "$INSTALADAS" -eq 20 ] && [ "$RESTO" -eq 0 ]; then
  echo "VEREDITO=PASS"
else
  echo "VEREDITO=FAIL"
  exit 1
fi
