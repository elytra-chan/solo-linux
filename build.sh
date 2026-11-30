#!/bin/bash
set -euo pipefail

echo "============================================================"
echo "Starting SoloLinux Live ISO Build Process"
echo "============================================================"

# Ensure running as root or under sudo
if [ "$(id -u)" -ne 0 ]; then
    echo "ERROR: build.sh must be executed with root privileges (sudo ./build.sh)." >&2
    exit 1
fi

echo "[1/3] Cleaning previous build artifacts..."
lb clean --purge

echo "[2/3] Configuring live-build for Debian Bookworm (amd64)..."
chmod +x config/hooks/live/*.hook.chroot 2>/dev/null || true
chmod +x config/includes.chroot/usr/local/bin/*.sh 2>/dev/null || true
chmod +x config/includes.chroot/home/live/.xinitrc 2>/dev/null || true

lb config \
    --distribution bookworm \
    --architectures amd64 \
    --binary-images iso-hybrid \
    --archive-areas "main contrib non-free non-free-firmware" \
    --iso-application "SoloLinux" \
    --iso-publisher "SoloLinux Project" \
    --iso-volume "SOLOLINUX_LIVE" \
    --debian-installer none \
    --memtest none \
    --apt-indices false \
    --apt-recommends false

echo "[3/3] Building live ISO image..."
lb build

ISO_FILE=$(ls -1 live-image-amd64.hybrid.iso 2>/dev/null || true)

if [ -n "${ISO_FILE}" ] && [ -f "${ISO_FILE}" ]; then
    echo "============================================================"
    echo "SUCCESS: ISO created successfully -> ${ISO_FILE}"
    echo "File size: $(du -h "${ISO_FILE}" | cut -f1)"
    echo "============================================================"
else
    echo "============================================================"
    echo "ERROR: live-build finished but live-image-amd64.hybrid.iso was not found." >&2
    echo "============================================================"
    exit 1
fi
