#!/usr/bin/env bash
# Builds the pure-Blood WebAssembly module for GitHub Pages and copies the static site into
# docs/ (the Pages source folder: main branch /docs). Re-run after changing Blood pet/art code.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PATH="/tmp/opencode/blood-toolchain:/tmp/opencode/clang-root/bin:$PATH"
export LD_LIBRARY_PATH="/tmp/opencode/clang-root/usr/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export HOME="${BLOOD_BUILD_HOME:-/tmp/opencode/blood-home}"
export TMPDIR="${TMPDIR:-/home/raymondthurman/.cache/sw-tmp}"
mkdir -p "$TMPDIR"
if [ ! -d "$HOME/.cache/blood" ] && [ -d /home/raymondthurman/.cache/blood ]; then export HOME=/home/raymondthurman; fi
blood build dropet_web.main --cdylib --target wasm32-unknown-unknown -o web/dropet_web.wasm
mkdir -p docs
cp web/index.html docs/index.html
cp web/app.js docs/app.js
cp web/dropet_web.wasm docs/dropet_web.wasm
: > docs/.nojekyll
echo "built web/dropet_web.wasm ($(stat -c%s web/dropet_web.wasm) bytes) and staged docs/ for GitHub Pages"
