#!/usr/bin/env bash
# Dev/media tooling (not part of the product): rebuilds the stills, contact sheet, terminal
# capture, demo mp4 and highlight gif from the built `dropet` binary. Needs ImageMagick,
# ffmpeg, python3. Window screenshots are captured live on the desktop and not made here.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [ ! -x "$ROOT/dropet" ]; then
  export PATH="/tmp/opencode/blood-toolchain:/tmp/opencode/clang-root/bin:$PATH"
  export LD_LIBRARY_PATH="/tmp/opencode/clang-root/usr/lib64"
  export BLOOD_CC="${BLOOD_CC:-/tmp/opencode/clang-root/bin/clang}"
  export TMPDIR="${TMPDIR:-/home/raymondthurman/.cache/sw-tmp}"
  mkdir -p "$TMPDIR"
  blood build dropet.main -o dropet
fi
mkdir -p media
TMP="$ROOT/.cache/media"
rm -rf "$TMP"
mkdir -p "$TMP/cs" "$TMP/vid"
export HOME="${HOME:-/home/raymondthurman}"

# 1. curated stills + 3x3 contact sheet (logical scale 4 for stills, 3 for the sheet)
i=0
for spec in "1.9:egg" "2.7:hatch" "5.7:baby_feed" "13.9:child_play" "17.7:teen" \
            "31.0:sanguine" "33.0:clot" "39.0:curdle" "45.5:sleep"; do
  t="${spec%%:*}"; name="${spec##*:}"
  ./dropet --demo --at "$t" --shot "media/demo_${name}.png" --scale 4 >/dev/null 2>&1
  ./dropet --demo --at "$t" --shot "$TMP/cs/$(printf '%02d' "$i")_${name}.png" --scale 3 >/dev/null 2>&1
  i=$((i + 1))
done
magick montage "$TMP/cs/"*.png -tile 3x3 -geometry 360x240+5+5 -background '#0b0710' \
  media/demo_contact_sheet.png

# 1b. blood type gallery (11 teen stills, labelled) + one rare hatch showcase
rm -rf "$TMP/blood"; mkdir -p "$TMP/blood"
labels=("O+" "A+" "B+" "AB+" "O−" "A−" "B−" "AB−" "Bombay" "Vel-negative" "Rh-null")
i=0
for b in "O+" "A+" "B+" "AB+" "O-" "A-" "B-" "AB-" "Bombay" "Vel" "Rh-null"; do
  ./dropet --demo --at 17.7 --blood "$b" --shot "$TMP/blood/b_$(printf '%02d' "$i").png" --scale 3 >/dev/null 2>&1
  i=$((i + 1))
done
args=()
for i in 0 1 2 3 4 5 6 7 8 9 10; do
  args+=(-label "${labels[$i]}" "$TMP/blood/b_$(printf '%02d' "$i").png")
done
magick montage -font /usr/share/fonts/google-noto/NotoSans-Regular.ttf -pointsize 17 -fill '#eedbe7' -background '#0b0710' \
  "${args[@]}" -tile 4x3 -geometry 300x200+8+8 -gravity center media/blood_types.png
./dropet --demo --at 2.9 --blood Rh-null --shot media/demo_rare_hatch.png --scale 4 >/dev/null 2>&1

# 2. terminal half-block screenshot from a real PTY capture
python3 tools/pty_harness.py --bin "$ROOT/dropet" --mode halfblock --size 124x44 \
  --seconds 1.2 --args="--demo --at 28.5" \
  --capture "$TMP/term.bin" --timeline "$TMP/term.json" >/dev/null 2>&1
python3 tools/ansi_capture.py "$TMP/term.bin" 124 44 "$TMP/term.png" \
  --timeline "$TMP/term.json" --at 0.65 --cell 8x16 >/dev/null
magick "$TMP/term.png" -resize 1000x media/terminal_halfblock_demo.png

# 3. 48 s demo loop video: 720 frames at 15 fps, scale 3 (360x240)
i=0
while [ "$i" -lt 720 ]; do
  t=$(python3 -c "print($i/15.0)")
  ./dropet --demo --at "$t" --shot "$TMP/vid/f_$(printf '%04d' "$i").png" --scale 3 >/dev/null 2>&1
  i=$((i + 1))
done
ffmpeg -y -loglevel error -framerate 15 -i "$TMP/vid/f_%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart media/demo_loop.mp4
# 4. 33 s highlight gif (egg -> adult Sanguine), 10 fps, 240 px wide
ffmpeg -y -loglevel error -framerate 15 -i "$TMP/vid/f_%04d.png" -frames:v 495 \
  -vf "fps=10,scale=240:-1:flags=neighbor,split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse=dither=none" \
  media/demo_highlight.gif

chmod 644 media/*
rm -rf "$TMP"
ls -la media/demo_contact_sheet.png media/blood_types.png media/demo_rare_hatch.png \
  media/terminal_halfblock_demo.png media/demo_loop.mp4 media/demo_highlight.gif
