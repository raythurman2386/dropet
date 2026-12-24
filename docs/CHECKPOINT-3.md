# Checkpoint 3: blood types and sound blips (branch `feat/blood-types-sfx`)

Developed on feature branch `feat/blood-types-sfx` off `main` at `396f24f` (the
licensing/NOTICE docs commit), committed as `e9b4c5a`, pushed, merged into `main` with
`--no-ff` (merge commit `1ba2f46`) and deployed to GitHub Pages from `main` `/docs`.

## 1. Blood types — rolled once at hatch

An egg now hatches as one of **11 blood types**, chosen by a deterministic weighted roll
seeded from the hatch time, generation and egg pokes (`pet_blood_roll` / `blood_roll` in
`pet.blood`):

| # | value name | code | weight /1000 | base palette |
|---|---|---|---|---|
| 0 | `BLOOD_O_POS` | `O+` | 385 | `#dc1f3a` classic Blood crimson |
| 1 | `BLOOD_A_POS` | `A+` | 350 | `#e8442a` vermilion |
| 2 | `BLOOD_B_POS` | `B+` | 84 | `#2f6fe8` primary blue |
| 3 | `BLOOD_AB_POS` | `AB+` | 34 | `#8a45e0` violet |
| 4 | `BLOOD_O_NEG` | `O-` | 52 | `#a81733` deep ruby |
| 5 | `BLOOD_A_NEG` | `A-` | 31 | `#b8331f` burnt orange |
| 6 | `BLOOD_B_NEG` | `B-` | 9 | `#1f4cb3` navy blue |
| 7 | `BLOOD_AB_NEG` | `AB-` | 5 | `#6330b0` deep purple |
| 8 | `BLOOD_BOMBAY` | `Oh` | 28 (rare) | `#10a878` emerald |
| 9 | `BLOOD_VEL` | `Vel` | 14 (rare) | `#d93a8c` magenta |
| 10 | `BLOOD_RH_NULL` | `Rh0` | 8 (rare) | `#e8a51c` gold |

- Weights total 1000 and are loosely modelled on broad ABO/Rh distributions; the three
  ultra-rare phenotypes are deliberately boosted to **5% total** so a pet can hatch one.
- **Roll timing:** `pet_hatch` rolls only when `pet.blood` is unknown (255) or out of range;
  a type forced on the egg (CLI `--blood`) is kept. `pet_new_egg` resets to unknown.
- **Saves:** `blood=<0..10>` is written by `pet_serialize`; old saves without the key (or
  out-of-range values) parse to `BLOOD_UNKNOWN` and roll at their next hatch. Baby+ pets
  from old saves render as O+ default because `pal_blood(unknown)` falls back to crimson.
- **CLI:** `--blood TYPE` accepts codes/names (`O+`, `AB-`, `Bombay`/`Oh`, `Vel`,
  `Vel-negative`, `Rh-null`/`Rh0`, `golden blood`...). It applies to `--reset`, fresh saves,
  still-unhatched eggs (before offline ageing can hatch them), `--shot --demo` and the demo
  loop; `--status` prints `blood: BOMBAY (Oh) - RARE` or `not rolled yet`.
- **Art (`art.blood`):** `Pal` per type (base, highlight, glint, shade, outline);
  `pal_for(stage, form, blood)` derives Sanguine (brightest), Clot (rosier) and Curdle
  (ashen) adult variants from the type's palette. Rh-null Sanguine swaps the gold crown for
  pale platinum so it reads on a gold drop. Hatch shards and the rare confetti burst use the
  type's colours. HUD: type code (in the highlight colour) sits just left of the stage label,
  with a tiny sparkle for rare types. Rare hatch toast: `RARE BOMBAY!` / `RARE VEL-NEGATIVE!`
  / `RARE RH-NULL!` in gold; common hatches: `A+ HATCHED!` etc.
- **Demo (`demo.blood`):** each 48 s loop uses the next blood type in table order (cycle 0 =
  O+, cycle 8 = rare Bombay, cycle 10 = Rh-null, cycle 11 wraps). `--blood` overrides it for
  stills/media.

## 2. Sound-effect events and blips

- **Runtime (`rt.blood`):** `Runtime.sfx: u32` accumulates 16 `SFX_*` bits (`HATCH`, `RARE`,
  `FEED`, `REFUSE`, `POKE`, `ANNOY`, `WASH`, `PLAY`, `HIT`, `WIN`, `MISS`, `EVOLVE`,
  `NEW_EGG`, `SLEEP`, `WAKE`, `DEATH`). `rt_take_sfx(mut rt)` returns and clears them. The
  runtime stays headless/audio-agnostic: hosts choose whether/how to play.
- **Terminal (`app.blood`):** opt-in `--sound` (or `DROPET_SOUND=1/on/true/yes`), `--mute`
  cancels; `--sound --mute` is a parse error. `sfx_bell_count` maps bits to BEL count:
  3 for rare hatch/death, 2 for hatch/evolve/win/new egg, 1 for feed/refuse/annoy/wash/play/
  hit, 0 for pokes/misses/sleep/wake bookkeeping. Demo mode rings bells from
  `demo_sfx_between(anim_prev, anim)`.
- **Web (`web/main.blood`, `web/package.blood`, `web/app.js`, `web/index.html`):** new
  exported `pet_take_sfx(handle) -> u32` (listed in the manifest `ffi.symbols`). Live
  `pet_step`/`pet_click`/`pet_reset` raise bits; `pet_step` in demo mode converts
  `demo_sfx_between(demo_last_t, t)` into bits; toggling demo resets pending bits/time.
  `web/app.js` synthesises short, quiet (`master gain 0.085`) Web Audio tones with no audio
  assets: sine/triangle/square oscillators + gain envelopes. Memorable cues: hatch 3-note
  rising chime, rare hatch 4-note fanfare + sparkle, evolve sweep, win 4-note chime, play
  arpeggio, hit ping, feed two-note gulp, wash high blips, refuse low square, poke micro
  blip. Hatch/rare supersede poke; win supersedes hit; death masks smaller chirps.
- **Web sound UI:** `Sound: on / off` ghost button (`#btn-sound`, `aria-pressed`) and `M` key
  toggle, persisted in `localStorage['dropet.sound.v1']` (default on). Audio context is
  created/resumed only from a user gesture (`pointerdown`, button click, keydown). Live
  controls remain disabled in demo; sound stays enabled in both modes.
- **Window:** no audio yet; uses the same runtime bits if audio is added later. Demo honours
  `--blood` for colour overrides. `dropet-window` rebuilt and `--status` checked.

## 3. Verification (local, branch)

- `blood test`: **39/39 passed** (new tests: blood weights/rolls/aliases/rarity/save
  compatibility, terminal bell counts, demo blood rotation + `demo_sfx_between`, all 11
  palettes distinct and rendered, runtime SFX bits per action family).
- `tools/check.sh`: passes — terminal build (`dropet`, 811,960 bytes in this build), half-block
  and Kitty smokes, auto-fallback, 3-poke hatch save (`stage=1`), random rolled `blood=`,
  forced `--blood Rh-null` hatch with `--sound` and `--status` showing `RH-NULL (Rh0) - RARE`.
- Native window: rebuilt (`dropet-window`, 1,473,168 bytes); `--version` and `--status` work
  and show the rare blood line.
- Web build: `tools/build-web.sh` -> `web/dropet_web.wasm` **178,125 bytes**, 0 imports,
  staged to `docs/`; footer says `178 KB`.
- Headless Chrome CDP smoke against the local `docs/` server and then against the live
  Pages build `1ba2f46` (script in `/tmp/opencode`, not committed): zero console/page
  errors; 3 canvas clicks hatched a baby with rolled `blood=1`
  in `localStorage`; AudioContext created on first pointerdown, 5 oscillator starts for two
  pokes + 3-note hatch; mute button set `dropet.sound.v1=0` and POKE produced no new notes;
  unmute produced a confirmation blip and `dropet.sound.v1=1`; `M` key toggled mute; demo
  toggle showed badge/disabled live controls and added 3 oscillator starts after its 2.5 s
  hatch; returning to live kept `stage=1 blood=4` and the sound pref. Screenshot checked for
  layout (blood code + new Sound button + BLOOD TYPES help panel). The live check also
  confirmed the footer says `178 KB wasm`, `app.js?v=2`, `#btn-sound` and the BLOOD TYPES
  card are present, and the same click/sound/demo assertions pass against
  https://raythurman2386.github.io/dropet/.

## 4. Media/docs

- `tools/make_media.sh` now also emits `media/blood_types.png` (11 labelled teen stills) and
  `media/demo_rare_hatch.png` (`--demo --at 2.9 --blood Rh-null`), and regenerates the
  contact sheet/video/GIF/terminal capture against the new code.
- `README.md` gained a blood-types table, sound notes, updated ABI/wasm size/test count and
  flags; `docs/RESEARCH.md` gained the blood-type rarity/palette research note; `web/` page
  gained the blood-type help card and sound button.

## 5. Deployment status

- Branch `feat/blood-types-sfx` is pushed to `origin` (feature commit `e9b4c5a`) and merged
  into `main` with merge commit `1ba2f46`; `main` is pushed.
- GitHub Pages build for `1ba2f46` finished with status `built` (source `main` `/docs`,
  https://raythurman2386.github.io/dropet/). The live page was verified end to end in
  headless Chrome: new wasm (`178 KB`), `app.js?v=2`, Sound toggle/mute persistence,
  blood-typed hatch save (`blood=4`), oscillator blips and demo blips, zero console errors.
- Still open by design: no audio in the native window yet; terminal audio is BEL-only.
