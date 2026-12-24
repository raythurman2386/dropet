#!/bin/sh
# Dev check: build, unit tests, and a short PTY smoke test in both renderer modes.
set -eu
export PATH=/tmp/opencode/blood-toolchain:/tmp/opencode/clang-root/bin:$PATH
export LD_LIBRARY_PATH=/tmp/opencode/clang-root/usr/lib64
export BLOOD_CC=/tmp/opencode/clang-root/bin/clang
export HOME=/tmp/opencode/blood-home
export TMPDIR=/home/raymondthurman/.cache/sw-tmp
mkdir -p "$TMPDIR"
cd "$(dirname "$0")/.."
blood check
blood test
blood build dropet.main -o dropet
ls -l dropet
RUNHOME=/home/raymondthurman
SMOKE_DIR=/home/raymondthurman/.cache/dropet-smoke
rm -rf "$SMOKE_DIR"
export DROPET_SAVE="$SMOKE_DIR/save"
HOME=$RUNHOME python3 tools/pty_harness.py --bin "$PWD/dropet" --mode halfblock --size 100x36 --seconds 2 --args="--demo" \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); assert d["exit_code"]==0 and d["left_altscreen"] and d["showed_cursor"] and d["halfblock_glyphs"]>1000, d; print("halfblock smoke ok:", d["halfblock_glyphs"], "glyphs,", d["cpu_pct_one_core"], "% cpu")'
HOME=$RUNHOME python3 tools/pty_harness.py --bin "$PWD/dropet" --mode auto --size 120x40 --pix 1200x800 --seconds 2 --args="--demo" --env TERM=xterm-kitty \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); assert d["exit_code"]==0 and d["kitty_frames"]>10 and d["kitty_png_ok"] and d["left_altscreen"], d; print("kitty smoke ok:", d["kitty_frames"], "frames,", d["kitty_last"])'
# Auto mode must NOT pick Kitty from env hints when the probe goes unanswered (blank-screen regression).
HOME=$RUNHOME python3 tools/pty_harness.py --bin "$PWD/dropet" --mode auto --size 100x36 --seconds 2 --args="--demo" --env TERM=xterm-kitty --env KITTY_WINDOW_ID=1 --no-kitty-reply \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); assert d["exit_code"]==0 and d["kitty_frames"]==0 and d["halfblock_glyphs"]>1000 and d["left_altscreen"], d; print("auto fallback ok:", d["halfblock_glyphs"], "half-block glyphs, 0 kitty frames despite env hints")'
# Interaction smoke: three pokes hatch the egg; the save on exit must hold a BABY.
rm -rf "$SMOKE_DIR"
HOME=$RUNHOME python3 tools/pty_harness.py --bin "$PWD/dropet" --mode halfblock --size 100x36 --seconds 2 --keys "0.3:SPACE,0.6:SPACE,0.9:SPACE" \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); assert d["exit_code"]==0 and d["left_altscreen"], d; print("poke smoke ok:", d["halfblock_glyphs"], "glyphs,", d["cpu_pct_one_core"], "% cpu")'
grep -q "^stage=1$" "$SMOKE_DIR/save" && echo "save smoke ok: egg hatched into stage=1 ($SMOKE_DIR/save)" || { echo "save smoke failed:"; cat "$SMOKE_DIR/save"; exit 1; }
grep -Eq "^blood=([0-9]|10)$" "$SMOKE_DIR/save" && echo "blood smoke ok: hatch rolled a valid blood type ($(grep '^blood=' "$SMOKE_DIR/save"))" || { echo "blood smoke failed:"; grep '^blood=' "$SMOKE_DIR/save"; exit 1; }
# Forced rare blood type survives hatch, terminal --sound blips are accepted, --status reports RARE.
rm -rf "$SMOKE_DIR/forced.save"
./dropet --reset --save "$SMOKE_DIR/forced.save" --blood "Rh-null" >/dev/null 2>&1
grep -q "^blood=10$" "$SMOKE_DIR/forced.save" || { echo "forced blood save failed:"; cat "$SMOKE_DIR/forced.save"; exit 1; }
HOME=$RUNHOME python3 tools/pty_harness.py --bin "$PWD/dropet" --mode halfblock --size 100x36 --seconds 2 --args="--save $SMOKE_DIR/forced.save --sound" --keys "0.3:SPACE,0.6:SPACE,0.9:SPACE" \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); assert d["exit_code"]==0 and d["left_altscreen"], d; print("forced rare hatch + --sound smoke ok:", d["halfblock_glyphs"], "glyphs")'
./dropet --save "$SMOKE_DIR/forced.save" --status | grep -q "blood: RH-NULL (Rh0) - RARE" && echo "rare blood status smoke ok: forced Rh-null hatched and reports RARE" || { echo "rare blood status failed:"; ./dropet --save "$SMOKE_DIR/forced.save" --status; exit 1; }
