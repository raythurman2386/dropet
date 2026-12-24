#!/usr/bin/env bash
# Build the native desktop-widget version of dropet (`dropet-window`) from the repo-root
# workspace. On this workstation the UI dev headers + wgpu-native live in a local sysroot
# (ui-cc); on a machine with the packages installed system-wide, plain
# `blood build dropet_window.main -o dropet-window` works instead.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if ! command -v blood >/dev/null 2>&1 && [ -x /tmp/opencode/blood-toolchain/blood ]; then
  export PATH="/tmp/opencode/blood-toolchain:$PATH"
fi
if [ -x /tmp/opencode/ui-cc ]; then
  export BLOOD_CC=/tmp/opencode/ui-cc
  export LD_LIBRARY_PATH="/tmp/opencode/clang-root/usr/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
export TMPDIR="${TMPDIR:-/home/raymondthurman/.cache/sw-tmp}"
mkdir -p "$TMPDIR"
if [ -z "${HOME:-}" ] || [ ! -d "${HOME:-}" ]; then export HOME=/home/raymondthurman; fi
# The pinned compiler cache lives under /tmp/opencode/blood-home on this machine.
if [ -d /tmp/opencode/blood-home/.cache/blood ] && [ ! -d "${HOME:-}/.cache/blood" ]; then
  export HOME=/tmp/opencode/blood-home
fi
blood build dropet_window.main -o dropet-window "$@"
echo "built: $ROOT/dropet-window ($(stat -c%s "$ROOT/dropet-window") bytes)"
