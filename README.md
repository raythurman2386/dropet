# dropet

**A tiny blood-drop desktop pet, written in pure Blood.** It is a 120×80 pixel-art creature
with two white tick eyes that hatches from an egg, grows as you poke it, feed it and play with
it, and remembers how well you cared for it while the app was closed. Every egg hatches as
one of **eleven blood types** — eight common ABO/Rh shades plus rare Bombay, Vel-negative and
golden Rh-null — each with its own colour and a little fanfare. The same renderer and
simulation run in the terminal, in a native always-on-top desktop widget, and — compiled from
the same Blood code to WebAssembly — right in your browser, with tiny synthesised sound blips.

### ▶ [Play live in your browser →](https://raythurman2386.github.io/dropet/)

![dropet web page](media/web_page.png)

*The GitHub Pages build: pure-Blood WebAssembly (0 imports, 178 KB), 11 blood types, Web Audio blips, pet saved in `localStorage`.*

![dropet stage contact sheet](media/demo_contact_sheet.png)

*Egg → hatch → baby → child (orb game) → teen → the three adult forms (SANGUINE / CLOT /
CURDLE) → asleep. Captured from `dropet --demo`.*

![dropet demo loop](media/demo_highlight.gif)

*Animated loop (33 s, GIF): the egg hatches, grows and becomes the crowned Sanguine drop.
Full 48 s loop: [media/demo_loop.mp4](media/demo_loop.mp4).*

| Live desktop panel (`dropet-window`, always-on-top, KDE titlebar) | Borderless overlay (`--borderless`) | Terminal (Kitty / truecolor half-blocks) |
|---|---|---|
| ![window](media/window_panel_live.png) | ![overlay](media/window_borderless_overlay.png) | ![terminal](media/terminal_halfblock_demo.png) |

## Three references, one little guy

`dropet` is a deliberate mash-up of three things, researched before any code was written
(details, sources and what was kept/dropped: [docs/RESEARCH.md](docs/RESEARCH.md)):

1. **Original Tamagotchi P1 (1996)** — the care loop: egg → baby → child → teen → adult, four
   hunger hearts and four happiness hearts, meals vs. play, care mistakes, and adult forms
   determined by how good your care was. We kept the lifecycle, hearts, care mistakes, mess,
   play mini-game and night schedule; we dropped the clock-set screen, discipline scolding and
   snack/weight micromanagement (weight only moves with meals and wins), and compressed time
   so you can see two evolutions in one sitting.
2. **Grok Bot avatars (xAI, 2026)** — the look and animation grammar: flat saturated shapes
   from a small vocabulary (blob, squircle, cloud, droplet…), each with **two slanted white
   tick eyes**, and **status expressed as motion** rather than text or badges — blinking and
   gaze drift at rest, wide eyes when working, flat eyes when needy, and **orbiting loops**
   when done or delighted. The eyes follow your pointer in the window.
3. **The Blood language logo** — the teardrop (narrow rounded tip, tangent cone into a big
   round base) in Blood red `#dc1f3a`. It is the baby, teen and Sanguine adult silhouette, and
   the source of the palette and the overall "ink on near-black" mood. The renderer itself is
   pure Blood, of course.

## Quick start

Build with the pinned Blood 0.0.19 toolchain (this workstation uses `/tmp/opencode` toolchain
+ a local UI sysroot; see [Building](#building) below).

```sh
cd ~/Development/dropet

# Terminal pet (Kitty graphics, or truecolor half-blocks when Kitty isn't answering)
./dropet                       # live pet, saved at ~/.local/share/dropet/pet.save
./dropet --sound               # same, with short terminal bell blips (--mute silences; DROPET_SOUND=1 also enables)
./dropet --demo                # 48 s scripted showcase loop (does not touch the save)
./dropet --status              # hearts, bond, blood type, care gates, mistakes, age, next stage
./dropet --reset               # start a fresh egg (generation +1)
./dropet --reset --blood Bombay  # force a blood type for the new egg (or seeds an unhatched save)
./dropet --shot /tmp/rare.png --demo --at 2.9 --blood Rh-null   # rare hatch frame

# Native desktop widget (FloatingPanel: KDE titlebar, draggable/resizable, always-on-top)
./tools/build-window.sh        # -> ./dropet-window
./tools/run-window.sh          # live pet in a 480x320 floating panel
./tools/run-window.sh --demo   # showcase loop in the window
./tools/run-window.sh --borderless          # no titlebar, fixed at top-left, mouse only
./tools/run-window.sh --scale 3             # 360x240; scale is 2..8 (default 4 = 120*S x 80*S)
./tools/run-window.sh --save /tmp/test.save # use a separate pet
```

`tools/run-window.sh` unsets `WAYLAND_DISPLAY` so Blood's `pkg/ui` takes the X11/XWayland path,
where always-on-top works (`_NET_WM_STATE_ABOVE`). Without X11 the window still opens but
prints a note that keep-above is unavailable.

### Controls

| | terminal (`dropet`) | window (`dropet-window`) | `--borderless` |
|---|---|---|---|
| Feed | `f` / `1` | `F` / `1` / click **FEED** | click **FEED** |
| Play / swing | `p` / `2` (swing: `Space`) | `P` / `2` / click **PLAY**; swing: `Space`, `P` or click the scene | click **PLAY**; swing: click the scene |
| Poke / hatch | `Space` / `x` / `3` | `Space` / `3` / click the pet or scene | click the pet or scene |
| Wash poop | `c` / `w` / `4` | `C` / `4` / click **WASH** | click **WASH** |
| New egg when dried | `n` (or any action on the husk) | `N` / the **NEW** button / any scene click | the **NEW** button / any scene click |
| Quit | `q` / `Esc` / `Ctrl-C` | `Q` / `Esc` / titlebar close | double-click the top-right HUD corner |

The drop's eyes follow your pointer inside the window (tick eyes shift toward the cursor;
away from the scene they drift and blink on their own).

**Sound:** the browser build synthesises short, quiet Web Audio blips from the runtime's
sound-event bits — pokes click, meals gulp, the orb pings, hatches chime, evolutions sweep,
and rare blood hatches get a four-note fanfare. Use the **Sound: on/off** button or press
`M`; the preference persists in `localStorage` (`dropet.sound.v1`). Audio starts only after
your first click/key. The terminal build has opt-in `--sound` BEL blips (`--mute`, or
`DROPET_SOUND=1` in your shell profile): one bell for actions, two for hatches/evolutions/wins,
three for a rare hatch or death. The native window is silent for now (the runtime already
raises the same bits if sound is added later). The demo reel carries its own scripted blips.

## Play in your browser (GitHub Pages)

The live page at **https://raythurman2386.github.io/dropet/** is served by GitHub Pages from
`docs/` in this repo. It is not a reimplementation: `web/main.blood` imports the same
`dropet` package (`pet.blood`, `rt.blood`, `art.blood`, `demo.blood`) and exports a tiny
WebAssembly ABI — `pet_open`, `pet_step`, `pet_render`, `pet_click`, `pet_gaze`,
`pet_save_text`, `pet_reset`, `pet_set_demo`, `pet_take_sfx` — while `web/index.html` +
`web/app.js` are only the browser host (canvas `putImageData` of the 120×80 RGBA frame,
pointer/keyboard wiring, `localStorage` save, live/demo toggle, HTML buttons for
accessibility, and Web Audio blips played from `pet_take_sfx` bits). The `.wasm` has
**zero imports** and is 178,125 bytes.

- The page starts with your live pet from `localStorage` (or a fresh egg), runs at 20 fps,
  follows your pointer with its eyes, and saves whenever state changes / every 5 s / on unload.
  Offline time is caught up by the Blood code on load, exactly like the native apps.
- **Watch demo** plays the same 48 s scripted loop (egg → hatch → feed → play → evolutions →
  Sanguine / Clot / Curdle → sleep), with scripted sound cues; each loop hatches the next
  blood type in table order (O+, A+, B+, AB+, O−, A−, B−, AB−, then rare Bombay,
  Vel-negative, Rh-null), so watching for a few loops is a colour tour. **New egg** resets
  with a confirm and bumps the generation.
- Controls: click/tap the canvas buttons (FEED/PLAY/POKE/WASH), the HTML buttons below, or
  use `F`, `P`, `Space`/`X`, `C` (`1`–`4` also work). During PLAY, click the scene or press
  `Space` while the orb glows in the upper arc. `M` or the **Sound** button toggles blips;
  `Esc` leaves the demo reel.
- Rebuild locally with `./tools/build-web.sh` (requires the pinned Blood toolchain +
  `wasm-ld`); it compiles `web/dropet_web.wasm` and stages `docs/index.html`, `docs/app.js`,
  `docs/dropet_web.wasm` (plus `.nojekyll`) for Pages. Serve `docs/` with
  `python3 -m http.server -d docs` to try it locally.
- Verified in headless Chrome (local build, branch `feat/blood-types-sfx`): no console/page
  errors, 0-import module, 3 canvas clicks hatched the egg with a valid rolled blood type
  saved to `localStorage` (`stage=1`, `blood=0..10`), sound unlocked on the first click and
  synthesised real `OscillatorNode` blips (5 note starts for two pokes + a 3-note hatch
  chime), **Sound: off** stopped synthesis and persisted `dropet.sound.v1=0`, unmuting gave
  a confirmation blip, `M` toggled mute, the demo toggle disabled live controls and its
  scripted hatch added a 3-note chime after 2.5 s, and returning to the live pet preserved
  the save and sound preference. Earlier v1 checks covered the in-art POKE bar, New egg and
  demo loop.

## How it grows

Every stage needs **both real elapsed time and care earned during that stage**. Care comes
from feeding (+2), poking (+1, once per second), washing (+1 per poop) and the orb game
(+1 per hit, 3 hits win a joy heart and trim a little weight). A focused session reaches
CHILD in about two minutes and an adult in roughly half an hour; the pet keeps ageing while
the app is closed.

| Stage | How you get there | Silhouette |
|---|---|---|
| **EGG** | start / `--reset` | crimson speckled egg; 3 pokes or 90 s hatches it (cracks show after each poke) |
| **BABY** | hatch | small chubby droplet |
| **CHILD** | 2 min in stage **and** 8 care | round blob |
| **TEEN** | 10 min **and** 24 care | taller pointed drop |
| **SANGUINE** (adult) | 30 min **and** 48 care, lifetime care mistakes **0–1** | the Blood-logo drop with a gold crown, permanent orbiting loops |
| **CLOT** (adult) | same gates, **2–4** mistakes | chubby rosy blob, rosy cheeks |
| **CURDLE** (adult) | same gates, **5+** mistakes | jagged, dull, cracked, twitching eye, leak/mould pixel |

### Blood types — rolled once, when the egg hatches

Every hatched drop gets one of **11 blood types**, chosen by a weighted roll from a hash of the
hatch moment, generation and egg pokes (so a save keeps its type across restarts; saves made
before blood types existed roll at next hatch). The type is saved as `blood=0..10`, shown as a
tiny HUD code beside the stage label, and drives the entire body palette (base, highlight,
glint, shade, outline). O+ is the original Blood crimson that earlier versions always used.

| # | Type | Code | Roll chance | Shade |
|---|---|---|---|---|
| 0 | O positive | `O+` | 38.5% | classic Blood crimson `#dc1f3a` |
| 1 | A positive | `A+` | 35.0% | warm vermilion-orange `#e8442a` |
| 2 | B positive | `B+` | 8.4% | saturated blue `#2f6fe8` |
| 3 | AB positive | `AB+` | 3.4% | violet `#8a45e0` |
| 4 | O negative | `O-` | 5.2% | deep ruby `#a81733` |
| 5 | A negative | `A-` | 3.1% | dark burnt orange `#b8331f` |
| 6 | B negative | `B-` | 0.9% | navy blue `#1f4cb3` |
| 7 | AB negative | `AB-` | 0.5% | deep purple `#6330b0` |
| 8 | Bombay (Oh phenotype) | `Oh` | 2.8% **rare** | emerald `#10a878` |
| 9 | Vel-negative | `Vel` | 1.4% **rare** | magenta `#d93a8c` |
| 10 | Rh-null ("golden blood") | `Rh0` | 0.8% **rare** | gold `#e8a51c` |

The eight ABO/Rh weights are loosely modelled on broad human distributions (O+ and A+ most
common, B+ then AB+ rarer, Rh-negative rarer than Rh-positive) but **boosted and rounded for
the game**: the three ultra-rare phenotypes total **5%** (instead of one-in-thousands or
one-in-millions) so a pet can plausibly hatch one in a long-lived game. Real-world blood-type
frequencies vary widely by population; these are game weights, not clinical numbers. Rare
hatches get a `RARE <NAME>!` gold toast, extra two-colour confetti in their own palette and a
longer chime/fanfare; evolution to a rare type keeps its colour (the Sanguine adult gets a
pale platinum crown on a golden Rh-null drop). `--blood TYPE` forces a type on a fresh or
unhatched egg (codes or names: `O+`, `AB-`, `Bombay`/`Oh`, `Vel`, `Rh-null`/`Rh0`), and the
demo reel rotates through all eleven types across loops.

![blood type shades](media/blood_types.png)

*The eleven blood types at the teen stage, in table order (O+, A+, B+, AB+, O−, A−, B−, AB−,
Bombay, Vel-negative, Rh-null). Captured with `dropet --demo --at 17.7 --blood TYPE`.*

![rare Rh-null hatch](media/demo_rare_hatch.png)

*A rare Rh-null (`Rh0`) hatch: gold shards/confetti and the `RARE RH-NULL!` toast.*

Daily life:

- **Hunger** (red hearts) drains 1 heart per 30 min awake; **joy** (teal hearts) 1 heart per
  40 min awake. While asleep (23:00–06:59 local) both drain at 1/4 speed.
- **Feed** adds one hunger heart; refused with a head-shake and `TOO FULL` when the belly
  already reads 4. Every accepted meal schedules a poop 38–65 s later (max 3 on the ledge);
  **WASH** clears them. Poop doesn't hurt stats directly, it is just care (+1 bond each) and
  housekeeping.
- **Poke** bounces the drop and earns bond; three pokes within half a second make it cross
  (`STOP IT!`, 2.2 s sulk, no bond). Poking an egg advances hatching.
- **Play**: press PLAY (or `p`) to start a 15 s round. A teal orb loops around the pet; while
  it glows and pulses in the upper arc, swing (Space / click / P) to bat it. Three hits win:
  joy +1 heart, weight −1, bond +3 total. Time out with partial hits still keeps the bond
  earned per hit, minus the win bonus.
- **Care mistakes**: a meter left at 0 for 8 minutes counts one mistake (each empty meter
  counts once per incident; eating/playing resets the latch). Mistakes decide the adult form.
- **Drying out**: both meters at 0 for 12 hours turns the drop into a grey husk. Any
  interaction then starts a new egg one generation on (`gen` is saved).
- **Sleep**: 23:00–06:59 local, no actions except a grumbling `MRMPH...` poke. `--sleep` /
  `--awake` override the schedule for screenshots or night owls.

Blood type is part of the same save (see the table above), so `--status` always prints it once
hatched (`blood: BOMBAY (Oh) - RARE`). Everything persists in a plain-text save at `${XDG_DATA_HOME:-~/.local/share}/dropet/pet.save`
(or `--save PATH`, or `$DROPET_SAVE`). On load, the elapsed time is replayed analytically:
drain, auto-hatch, mistakes, digestion and drying out are simulated at the 24 h average
sleep factor, so the pet keeps living while the app is closed. `--status` prints the current
state, blood type and exact remaining gates. `--reset` starts a fresh egg (generation +1);
add `--blood TYPE` to choose what it will hatch as.

## Usage notes and caveats

- **Want it to look like the Grok Bot mascot?** The eye pair is the signature: two slanted
  white ticks on a flat saturated shape, upper-right-ish, that blink, flatten when hungry or
  sad and turn into little `^ ^` chevrons when happy. The "done" orbiting loops are drawn
  whenever joy is full (child+), on Sanguine adults permanently, and as a burst after a win,
  poke or evolution.
- **Window focus:** the titled panel is a `FloatingPanel` with `PanelFocus.Activating`, so
  clicking it gives it keyboard focus (that is what makes `F`/`P`/`C` shortcuts work).
  The `--borderless` overlay is an override-redirect X11 window with no keyboard focus and
  no titlebar; it is mouse-only and quits on a double-click in the top-right HUD corner
  (`pkill dropet-window` always works too). Right-click-quit is wired for hosts that forward
  button 2/3, but Blood 0.0.19's X11 host forwards only button 1.
- **Always-on-top on Linux** needs X11/XWayland; use `tools/run-window.sh`. Verified under
  KDE Plasma 6.8 with `xprop`: `_NET_WM_STATE_ABOVE, _NET_WM_STATE_STAYS_ON_TOP,
  _NET_WM_STATE_STICKY`, type `_NET_WM_WINDOW_TYPE_UTILITY`, title `dropet`. Native Wayland
  cannot keep ordinary toplevels above others; the panel still opens and prints a note.
- **The window is rendered on the CPU** with `pkg/ui`'s wgpu-native host; on this machine
  Vulkan falls back to lavapipe (software). Measured ~84 MB RSS and ~4–4.5 % of one core at
  20 fps live (480×320), ~0 CPU when idle in the terminal. A frame is 120×80 pixels
  (9,600 px) pre-scaled in Blood (nearest-neighbour) to 120·S × 80·S and uploaded as RGBA
  (614 KB per frame at the default S=4) — crisp pixels, no linear filtering.
- **Other than optional blips, nothing external:** no internet requests, no accounts, no
  telemetry, no audio assets. Terminal sound is opt-in (`--sound`), the window is silent, and
  the browser synthesises tones only after a click/key and can be muted with **Sound** / `M`.
  Everything lives in one local save file (plus the sound preference in the browser).
- `--demo` never reads or writes the save.
- Demo video: [media/demo_loop.mp4](media/demo_loop.mp4) (48 s loop, 360×240, 15 fps) and
  [media/demo_highlight.gif](media/demo_highlight.gif) (33 s, egg → Sanguine).

## Research, art and design notes

- [docs/RESEARCH.md](docs/RESEARCH.md) — the pre-build research: classic Tamagotchi P1/P2
  mechanics and timelines, Grok Bot avatar design/animation system (plus the Bloub
  recreation), the Blood language's mark and palette, and exactly what was kept, adapted or
  dropped.
- [docs/DESIGN.md](docs/DESIGN.md) — the full mechanics spec, animation/eye/mouth/orbit
  grammar, renderer pipeline, save format, input mapping and test list.
- [docs/CHECKPOINT-1.md](docs/CHECKPOINT-1.md) — what this delivery includes, what was
  verified live, and measured numbers.
- [docs/CHECKPOINT-2.md](docs/CHECKPOINT-2.md) — the GitHub launch and the pure-Blood
  WebAssembly web build behind https://raythurman2386.github.io/dropet/ (exports, browser
  host, headless-Chrome verification, Pages settings).
- [docs/CHECKPOINT-3.md](docs/CHECKPOINT-3.md) — the blood-types + sound branch: weights and
  palettes, runtime SFX bitmask, terminal/web audio, demo color rotation, tests and browser
  verification.

## Project layout

```
dropet/
  package.blood  workspace.blood  main.blood       root package + entry
  pet.blood       simulation, blood types + weights/roll/parse, care mistakes, growth gates,
                  adult forms, save text
  rt.blood        shared runtime (actions, cooldowns, toasts, play round, sleep, SFX bits)
  art.blood       120x80 pixel renderer (shapes, eyes, mouth, crown, HUD, bar, FX, orbits,
                  11 blood palettes)
  demo.blood      48 s scripted showcase timeline (--demo / --shot / media) + demo_sfx_between
  app.blood       CLI/config (--blood/--sound/--mute), --shot/--status/--doctor, raw
                  terminal loop (Kitty/halfblock), terminal BEL blips
  color.blood canvas.blood font.blood png.blood output.blood util.blood
                 3x5 pixel font, packing and PNG writer, Kitty + half-block output (shared
                 with our earlier skywatch project)
  window/         dropet_window package: FloatingPanel / OverlayHud host, input mapping,
                  pointer-follow eyes, save-on-change
  web/            dropet_web package: pure-Blood WASM export ABI (main.blood, incl.
                  pet_take_sfx) + static browser host (index.html, app.js with Web Audio
                  synth blips) for GitHub Pages
  docs/           markdown docs + the GitHub Pages site root (index.html, app.js,
                  dropet_web.wasm, .nojekyll)
  vendor/blood/   vendored Blood 0.0.19 UI subset (MIT) so the C host builds offline
  tools/          check.sh, build-window.sh, run-window.sh, build-web.sh, pty_harness.py,
                  ansi_capture.py, make_media.sh
  media/          screenshots, contact sheet, demo mp4/gif
  docs/           RESEARCH.md, DESIGN.md, CHECKPOINT-1.md, CHECKPOINT-2.md, CHECKPOINT-3.md
```

Tests: **39** unit tests (`blood test`) cover life-stage gates, hatch-by-pokes/timeout,
eating and fullness, digestion and washing, care mistakes, sleep drain, drying out and new
generations, offline catch-up, save round-trips and clamps, blood-type weights/rolls/aliases/
save compatibility, all 11 palettes and rare flags, demo blood rotation and scripted sound
windows, SFX bits on every action family, terminal bell counts, every renderer stage/form/
action/dead path, the button hit map, the orb helper, runtime action/cooldown/play logic,
config parsing, key decoding and the Kitty fit layout. `tools/check.sh` also runs PTY smoke
tests in half-block mode, Kitty mode, auto-fallback (no blank screen when the Kitty probe
goes unanswered), a real interactive poke test that hatches the egg through the PTY and
checks the save file has a valid `blood=` roll, plus a forced rare Rh-null hatch with
`--sound` and a `--status` RARE check. A headless-Chrome CDP run verifies the web build's
sound synth, mute persistence and demo blips (above).

## Credits, references & disclaimers

`dropet` is an independent fan project, **not affiliated with or endorsed by** Bandai, xAI or
Anomaly. The references listed in [docs/RESEARCH.md](docs/RESEARCH.md) — classic Tamagotchi
P1/P2 mechanics, xAI's Grok Bot avatar language (and the MIT-licensed Bloub recreation), and
the Blood language's drop mark — were cited for research and inspiration only. No third-party artwork, logos, fonts or code are bundled except the vendored Blood
0.0.19 `pkg/ui` subset (MIT, Copyright © 2026 Anomaly, `vendor/blood/LICENSE`). The names
Tamagotchi, Grok, Grok Bot and Blood, and their marks, belong to their respective owners;
this repo's MIT license does not grant third-party trademark rights. Full attribution and
scope: [NOTICE.md](NOTICE.md).

## Building

This repo is a Blood workspace (`workspace.blood`): the root `dropet` package, the `window/`
package `dropet_window`, and the vendored `pkg/ui` subset as local members. On a machine with
the pinned `blood` (0.0.19) and the `pkg/ui` C host dependencies:

```sh
blood check
blood test
blood build dropet.main -o dropet
blood build dropet_window.main -o dropet-window
# browser build (WebAssembly module exported by web/main.blood):
blood build dropet_web.main --cdylib --target wasm32-unknown-unknown -o web/dropet_web.wasm
```

On this workstation the UI headers + `libwgpu_native.so` live in `/tmp/opencode/ui-sysroot`,
so `tools/build-window.sh` sets `BLOOD_CC=/tmp/opencode/ui-cc`; `tools/check.sh` does the
plain terminal build and smoke tests; `tools/build-web.sh` builds the WebAssembly module and
stages the Pages site in `docs/`.

The public repo is live at https://github.com/raythurman2386/dropet with GitHub Pages from
`main` `/docs`, and it is listed in awesome-blood (PR #29). The blood-types + sound feature
was developed locally on branch `feat/blood-types-sfx` (see
[docs/CHECKPOINT-3.md](docs/CHECKPOINT-3.md)); as of that checkpoint it is a local branch,
not yet pushed or merged to `main` (so the live Pages build is still the previous 34-test
version until merged and rebuilt).
