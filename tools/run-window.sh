#!/usr/bin/env bash
# Launch the dropet desktop widget.
# Always-on-top on Linux needs the X11/XWayland path, so WAYLAND_DISPLAY is unset here
# (Blood's pkg/ui otherwise prefers Wayland, where xdg-shell has no keep-above state).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [ ! -x "$ROOT/dropet-window" ]; then "$ROOT/tools/build-window.sh"; fi
if [ -z "${DISPLAY:-}" ]; then
  echo "dropet-window: no DISPLAY (needs X11 or XWayland; on KDE/GNOME Wayland sessions XWayland provides :0)" >&2
  exit 1
fi
exec env -u WAYLAND_DISPLAY "$ROOT/dropet-window" "$@"
