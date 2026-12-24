# Checkpoint 1 — dropet (blood-drop desktop pet)

Greenfield project in `/mnt/development/dropet`, pure Blood, no commits yet.

## Delivered

- **Terminal pet** `dropet` (798,520 bytes): 120×80 pixel-art scene (9,600 px, +56 % over the initial 96×64 draft; the teardrop cone is now mirror-symmetric) in Kitty graphics or
  truecolor half-blocks with auto-probe (never trusts env hints), raw-mode interactive loop
  at 20 fps default, CLI (`--demo`, `--at`, `--shot`, `--scale`, `--status`, `--reset`,
  `--save`, `--sleep`, `--awake`, `--doctor`, `--mode`, `--fps`, `--help`, `--version`).
- **Desktop widget** `dropet-window` (1,460,880 bytes): same renderer + simulation in a
  native `pkg/ui` window. Default `FloatingPanel` titled `dropet` (KDE titlebar, draggable,
  resizable, always-on-top via X11/XWayland `_NET_WM_STATE_ABOVE`), plus `--borderless`
  (`OverlayHud`, fixed top-left, mouse-only). Both modes share the same `Runtime`.
- **Pet simulation** (`pet.blood`, `rt.blood`): Tamagotchi-style lifecycle (egg → baby →
  child → teen → three adult forms), dual age+care growth gates, 4 hunger hearts + 4 joy
  hearts, meal/digestion/wash loop, poke anti-spam, 15 s orb game with 3-hit win, sleep
  schedule (23:00–06:59), care mistakes, drying out at 12 h empty, generation counter,
  real-time offline catch-up, atomic plain-text save.
- **Pixel art** (`art.blood`): radial-profile shapes synthesized from the Blood teardrop
  logo + Grok Bot shape vocabulary; Grok Bot slanted white tick eyes with 10 expressions,
  gaze drift, pointer-follow and blinking; orbits in teal/gold/rose; crown, cheeks, crack and
  mould ornaments for the adult forms; egg, cracks, hatch shards, candle, floor, spores,
  hearts, sparkles, Zzz, feed morsel, play orb, HUD hearts/labels/progress bar and four
  clickable action buttons. No bitmap assets — everything is drawn in Blood.
- **Showcase**: 48 s scripted `--demo` timeline (egg → hatch → feed → play/win → wash →
  evolutions → all three adults → asleep) used for stills, contact sheet, terminal capture
  and video.
- **Docs**: `README.md`, `docs/RESEARCH.md` (Tamagotchi P1, Grok Bot design/Bloub, Blood
  logo + sources), `docs/DESIGN.md` (full mechanics + art/renderer/runtime/window spec),
  `AGENTS.md`, `LICENSE`.
- **Media** (`media/`): `demo_contact_sheet.png` (1110×750, nine 360×240 frames), nine
  `demo_*.png` stage stills (480×320), `terminal_halfblock_demo.png` (real 124×44-cell PTY
  half-block capture, 120×80 art at 1×, 1000×710 output),
  `window_panel_live.png` (live desktop panel crop, 480×320 client, KDE titlebar),
  `window_borderless_overlay.png` (live `--borderless` overlay over the desktop, 560×390
  crop), `demo_loop.mp4` (48 s, 720 frames at 15 fps, 360×240, 1.31 MB),
  `demo_highlight.gif` (first 33 s, 10 fps, 240×160, 794 KB).
- **Art bump:** canvas went from 96×64 to 120×80 (same 3:2 ratio): pet radii ×1.25 (baby
  12.5, child/teen/Sanguine 14.5, Clot 17.0, Curdle 16.5), bigger egg/candle/poops/orbits,
  wider HUD rail (108 px), four 26-px buttons, 26 spores, and the drop cone fixed to be
  mirror-symmetric (`|cos θ|` in the tangent profile). `--shot` at default `--scale 4` now
  writes 480×320 PNGs; window default is 480×320 (scale 4).
- **Tools**: `tools/check.sh`, `tools/build-window.sh`, `tools/run-window.sh`,
  `tools/pty_harness.py`, `tools/ansi_capture.py`, `tools/make_media.sh`.

## Verified

### Automated (`sh tools/check.sh`, final run)

- `blood check`: ok
- `blood test`: **34 passed, 0 failed, 0 refused**
- Terminal build: ok, `dropet` 798,520 bytes
- PTY half-block smoke (100×36, `--demo`, 2 s): exit 0, alternate screen entered/left, cursor
  restored, **~13,000 half-block glyphs**; ~0–0.5 % of one core
- PTY Kitty smoke (120×40, 1200×800 px, `--demo`, TERM=xterm-kitty): **40 PNG frames**,
  720×480 image, decoded PNGs valid
- PTY auto-fallback smoke (TERM=xterm-kitty + KITTY_WINDOW_ID with no probe reply):
  **0 Kitty frames**, ~11,000 half-block glyphs (no blank screen)
- Interactive poke smoke (three PTY Space presses): exit 0, save file on disk has
  `stage=1` (egg hatched) — the save path and runtime are exercised end-to-end
- Window build: `tools/build-window.sh` → `dropet-window` 1,460,880 bytes

### Live desktop (KDE Plasma 6.8.4 Wayland / XWayland `:0`, lavapipe Vulkan)

- Window opens at 480×320 with title `dropet`; `xprop`:
  - `_NET_WM_STATE(ATOM) = _NET_WM_STATE_FOCUSED, _NET_WM_STATE_ABOVE,
    _NET_WM_STATE_STAYS_ON_TOP, _NET_WM_STATE_STICKY` (default panel; `Activating` focus so
    the keyboard works)
  - `_NET_WM_WINDOW_TYPE(ATOM) = _NET_WM_WINDOW_TYPE_UTILITY`, `WM_NORMAL_HINTS` minimum
    480×320
  - `--borderless`: `_NET_WM_WINDOW_TYPE_NOTIFICATION`, `_NET_WM_STATE_ABOVE`,
    `_NET_WM_STATE_STICKY`, geometry 0,0 480×320 (override-redirect)
- **Default panel input** (real X11 client events sent to the window):
  - focus + 3× `Space` → hatched (`stage=1`, `egg_pokes=0`)
  - 4th `Space` after cooldown → `pokes=1, bond=1, care_stage=1`
  - second `POKE` button click after cooldown → `pokes=2, bond=2`
  - `FEED` button click while full → refused, `feeds=0` (no state change)
  - seeded hungry save (`hunger_m=1000`) + `FEED` button click → `hunger_m=1998, feeds=1,
    bond 2→4, care_stage=4, weight 5→6, poops_due=1`
  - `p` then 3 `Space` swings 0.55/3.0/3.0 s apart → `plays=1, bond 4→7, weight 6→5,
    joy_m=3995` (restored a joy heart; drained slightly during the 10 s test)
  - screenshot `media/window_panel_live.png` captured with the live pet (titlebar + BABY,
    HUD hearts, progress, orbits, buttons)
- **480×320 re-verification** (after the pixel-count bump): borderless window at (0,0)
  480×320, scale 4 → 3 scene clicks at canvas (60,30) hatched the egg (`stage=1`); a click
  on the POKE button at canvas (73,74) gave `bond=1, pokes=1, care_stage=1`.
- **Borderless overlay input** (before the panel test; 96×64 draft):
  - 3 scene clicks → `stage=1`
  - `POKE` button click → `bond=1, pokes=1`
  - `PLAY` button click + 3 timed scene clicks at +0.5 s / +3.0 s / +3.0 s → `plays=1,
    weight 5→4, bond=4, joy` topped up to 4 hearts
  - live desktop screenshot while showing the Sanguine adult (crown + orbits) at the top
    left: `media/window_borderless_overlay.png`
- **Performance (window, live, 20 fps, 480×320)**: RSS **~84 MB**; **13 CPU ticks per 3 s
  ≈ 4.3 % of one core** (wgpu-native + lavapipe software Vulkan); 614,400-byte RGBA upload
  per frame at S=4.

### Testing note

Synthetic XTest input from a Python client triggers KDE 6.8's `kwin_eis_prompter` "Remote
Control" consent dialog under XWayland, which blocks input for other windows until dismissed.
Live input verification was therefore done with direct X11 `ButtonPress/Release`,
`MotionNotify` and `KeyPress/Release` events sent to the `dropet` client window (real events
with the window's real geometry), and the stray prompt was closed. This is a quirk of the
automation environment, not of `dropet`.

## Known gaps / possible next steps

- No audio.
- Borderless overlay is mouse-only on Linux (no keyboard focus); quits by double-clicking the
  top-right HUD corner (or `pkill dropet-window`). Right-click quit only works on hosts that
  forward button 2/3.
- `PanelFocus.Activating` means clicking the panel gives it focus (needed for keyboard
  shortcuts); an "overlay-style" non-activating panel would be a one-line switch but would
  lose keys.
- Weight is only a saved stat affected by meals (+1) and game wins (−1); there is no snack
  button or discipline meter, and WASH has no poop-illness mechanic (poop is a care chore).
- The window binary needs `libwgpu_native.so` + the UI headers from the local sysroot here
  (`tools/build-window.sh` wires `BLOOD_CC=/tmp/opencode/ui-cc`).
- No commits or pushes have been made.
