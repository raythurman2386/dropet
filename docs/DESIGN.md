# dropet design & implementation

## Canvas and layout (120×80 logical pixels, 9,600 px)

| rows | contents |
|---|---|
| 0–12 | **HUD**: 4 hunger hearts (red, 5×5) at x=6,13,20,27, 4 joy hearts (teal) at x=40,47,54,61 (y=3..7), a separator pixel at (35,5), stage/form label right-aligned to x=116, 2-px progress rail at y=10..11 from x=6..113 (108 px wide). Row 12 is the divider. |
| 13–66 | **Scene**: plum/ink gradient, crimson halo behind the pet (centre 60,38 radius 34), 26 drifting spore pixels, a rare teal mote, a ledge/floor at y=61–66, a wax candle at x=103–105 (wax y=56–59, flame ~y=51–54) that dims and smokes while asleep, poop piles at x=15/25/92, and the pet centred at x=60 standing on y=60. |
| 67–79 | **Action bar**: FEED / PLAY / POKE / WASH buttons at x=4,32,60,88 (26×8 each, y=70–77, labels at y=72). Labels become dim while asleep/dead or during a play round; the active action (or the button that was just pressed) gets a rose/teal/gold outline. When dried out, the POKE button reads **NEW**. |

All coordinates in the renderer are floats in logical pixels; every primitive writes packed
`0xRRGGBB` pixels into `Canvas.px` (a `Vec<u32>` of 6144). Terminal output converts the
canvas to Kitty PNG frames or truecolor half-block cells; the window app nearest-neighbour
upscales to the integer window scale before upload.

## State and simulation (`pet.blood`)

`PetState` (all fields saved):

```
version gen stage(0..4) form(0=sanguine,1=clot,2=curdle or 0 none) dead
born_at stage_at hatched_at dead_at last_seen
hunger joy (hearts, float 0..4, saved as milli-hearts)
bond care_stage mistakes
hunger_zero_since joy_zero_since zero_since hunger_mistake joy_mistake
weight poops poops_due poop_due_at
egg_pokes feeds plays pokes cleans
```

Constants:

| name | value | meaning |
|---|---|---|
| `HATCH_AGE` / `HATCH_POKES` | 90 s / 3 | egg auto-hatch or three pokes |
| `BABY_MIN_AGE` / `BABY_CARE` | 120 s / 8 | baby→child gates |
| `CHILD_MIN_AGE` / `CHILD_CARE` | 600 s / 24 | child→teen gates |
| `TEEN_MIN_AGE` / `TEEN_CARE` | 1800 s / 48 | teen→adult gates |
| `HUNGER_DRAIN_SECS` | 1800 s | 1 hunger heart per 30 min awake |
| `JOY_DRAIN_SECS` | 2400 s | 1 joy heart per 40 min awake |
| `SLEEP_DRAIN_MULT` | 0.25 | while asleep (23:00–06:59 local) |
| `SLEEP_AVG_FACTOR` | 0.71875 | 24 h average (16 h awake + 8 h × 0.25) for offline catch-up |
| `MISTAKE_GRACE` | 480 s | a meter at 0 this long → one care mistake |
| `STARVE_DEATH` | 43200 s | both meters at 0 this long → `dead` (husk) |
| `POKE_BOND_COOLDOWN` | 1.0 s | bond from poking at most once per second |
| `FEED_COOLDOWN` | 1.8 s | feed animation busy time (`FEED_TOTAL`) |
| `PLAY_ROUND_SECS` / `PLAY_HITS_TO_WIN` | 15 s / 3 | orb game round length and win target |
| `PLAY_ORBIT_SECS` | 3.0 s | orb orbit period |
| `ANNOY_WINDOW` / `ANNOY_DURATION` | 0.5 s / 2.2 s | three pokes inside the window annoy it |

`pet_advance(pet, now, sleep_factor)` is the single time step. It is pure with respect to the
clock (times are arguments) and returns an `Advance { hatched, evolved, evolved_from,
new_form, died, pooped }` so the runtime can launch animations without diffing states.

- Heart drain is continuous (floats) and clamped to 0..4. The HUD rounds to the nearest
  heart (`hearts_shown`), so 3.5–4.0 shows 4 hearts. Feeding is refused when the display reads
  4 (nothing is wasted) and adds exactly +1.0.
- Care-mistake latches: when a meter reaches 0 it records the (analytically computed) time it
  crossed zero; once `now - zero_since >= 480` one mistake is added and the meter's latch is
  set; feeding / winning resets the latch and zero time. Offline steps compute the zero times
  analytically (`from + hearts / rate`) so a night away produces the same mistakes it would
  online.
- Drying out: when both meters are at 0, `zero_since` is set to the later of the two zero
  times; 12 h later `dead = true`. Dead pets ignore actions and time; the runtime starts a new
  egg (`gen + 1`) on any interaction.
- Digestion: an accepted meal adds one pending poop and sets `poop_due_at = now + 38..65 s` (hashed
  by feed count + time). Each due poop lands (max 3 on the ledge); pending poops reschedule
  every 45 s. Cleaning clears `poops` and grants +1 bond/care per removed pile.
- Evolution happens inside `pet_advance` only when both gates are met; `care_stage` and
  `stage_at` reset. On reaching `STAGE_ADULT`, `form = adult_form_for(mistakes)`:
  `<=1 → SANGUINE`, `<=4 → CLOT`, `>=5 → CURDLE`.
- Sleep schedule: local time is `now + Clock.zone_offset` (seconds); sleeping if local hour
  is ≥23 or <7. Eggs and husks don't sleep. `--sleep` / `--awake` override it.
- Save text: `key=value` lines with a `dropet=1` header; fields are integers (hearts in
  thousandths). `pet_parse` is lenient (unknown keys ignored, values clamped, missing header
  rejected). Written with `std.sys.Fs.write_atomic`, parent directories created.

## Runtime (`rt.blood`)

`Runtime` holds the `PetState`, a `PetFx` animation-anchor block, the animation clock `t`,
cooldown timestamps, and play-round state (`play_active/start/end/hits/win`). The terminal
and window front-ends both drive it identically:

- `rt_tick(rt, now, t, sleeping)` — calls `pet_advance` with the live sleep factor (1.0 or
  0.25), reacts to `Advance`:
  - hatched → `hatch_at = t`, `orbit_at = t`, toast `HATCHED!`
  - evolved → `evolve_at = t`, `evolve_from = old stage`, `evolve_to = new stage`,
    `evolve_from_form = NONE`, orbit burst, toast `GREW UP!` or `SANGUINE!` / `CLOT!` /
    `CURDLE!`
  - died → toast `DRIED OUT`, clear orbits/play
  - poop → marks state dirty
  - play timeout/sleep/death ends a round with `AWW...`; sleep/wake transitions toast
    `ZZZ...` / `GOOD MORNING`; `fx.progress = stage_progress(pet, now)`
  - returns `true` when persistent state changed (caller saves).
- `rt_act(rt, act, now)` — input actions. Returns `true` when persistent state changed.
  - `ACT_POKE` (also `ACT_SWING` outside a play round): dead → new egg; egg → `pet_egg_poke`
    (hatch at 3); sleeping → `MRMPH...` twitch, no bond; play round → swing; otherwise bounce,
    three quick pokes → `STOP IT!` sulk (`annoyed_until`); else if 1 s cooldown elapsed →
    `pet_poke_reward` (+1 bond/care), orbit burst, rotating toast `SQUEAK` / `HEE HEE` / `HUGS!`.
  - `ACT_FEED`: busy until `FEED_TOTAL`; accepted → `pet_feed` (+1 heart, +2 bond/care, +1
    weight, schedule poop), `feed_at = t`, toast `YUM!` timed to the chomp; refused → `feed_ok
    = false` morsel-bounce animation, `TOO FULL`. Dead/egg handled earlier.
  - `ACT_CLEAN`: 0.35 s coalesce; `pet_clean` returns count; sparkles and `SPARKLE!` if > 0,
    otherwise `ALL CLEAN`.
  - `ACT_PLAY`: starts a 15 s round (`play_start/end`, hits 0). During the round POKE, PLAY
    and SWING become `rt_swing`: the orb position is `play_orb_pos(t, start)` (ellipse centre
    60,41 radii 40,14.5, period 3 s, starting at the left). The orb is hittable only when
    `orb_in_strike(x, y)` (y < 39.5, the upper arc, where the renderer shows the bright pulsing
    target ring). A hit gives +1 bond/care; the third hit calls `pet_play_reward(0, true)` for
    the win bonus (+1 joy heart, −1 weight, `plays + 1`), finishes the round, fires `WHEE!`
    and sparkles. A miss only shows the lunge. Feed/clean during a round show `FINISH PLAY!`.
  - dead → any action starts a new egg (`NEW EGG!`, generation +1, fx reset).
- `rt_set_gaze(rt, gx, gy, live)` stores pointer-follow input (clamped −1..1) for the
  renderer; the window computes it from the pointer's canvas position relative to the pet.
- `sleeping_at(pet, now, force_sleep, force_awake)` and `local_offset_secs(now)` wrap the
  clock + TZ offset.

## Renderer (`art.blood`)

`render_frame(mut canvas, pet, fx, sleeping)` is a pure function of those four inputs
(`fx.t` is the animation clock).

### Backdrop & chrome

- Scene rows 13–66 lerp `#0c0714 → #1a0c17` (×0.72 when asleep); additive crimson halo
  `can_glow(60, 38, 34, 0x3a101d, 0.30)`; 26 hashed drifting spores + one teal mote; floor
  rows 61–66 with hashed lip glints and a dark puddle smear left of the pet; candle with
  flicker flame, warm glow and smoke when asleep; poop piles + rising green-grey wisps.
- HUD: 5×5 pixel hearts (bit patterns) filled from `hearts_shown(pet.hunger/joy)`; empty
  hearts are dim silhouettes; egg shows both groups empty; dead multiplies both by 0.55.
  Label uses `pet_label` (EGG/BABY/CHILD/TEEN/SANGUINE/CLOT/CURDLE/DRIED) with accent colours.
  Progress rail is 108 px; fill = `fx.progress` (crimson→gold gradient; gold shimmer for
  Sanguine; dimmed asleep; empty dead) with a bright leading pixel and faint 25/50/75 ticks.
- Action bar: rectangle + 1-px frame + top highlight per button; active accent rose (feed),
  teal (play/wash), gold (poke/new). Labels are the 3×5 font at 1× scale.

### Shapes (radial profiles)

The body is sampled per pixel in a bounding box. For pixel centre `(x+½, y+½)`:

```
tx = (x+½ − cx)/sx,  ty = (y+½ − cy)/sy,  r = hypot(tx, ty),  θ = atan2(ty, tx)
R(θ) = lerp(profile(old_shape, θ, D_old), profile(new_shape, θ, D_new), morph)
inside  ⇔  r ≤ R(θ) · rx · (1 + wobble(θ, t))      (wobble 0.010 alive, 0 dead/asleep)
```

- **DROP** (the Blood logo): with `b = 1/D`, `a = √(1−b²)`, for `sinθ ≥ −b` (sides/bottom)
  `R = 1`; above the tangent angle `R = 1 / (a·|cosθ| − b·sinθ)`, clamped to `D` (the absolute
  value keeps the teardrop mirror-symmetric). Tip is `D`
  radii above the big-circle centre; bottom is `1` radius below. `D` ≈ 1.12 baby, 1.36 teen,
  1.58 Sanguine (nearly the logo's 1.42 height/width ratio), dead husk 1.06 squashed.
- **BLOB** (child, Clot): `1 + 0.05·sin(3θ+0.7) + 0.028·cos(2θ−0.4)`.
- **JAG** (Curdle): `1 + 0.085·sin(5θ) + 0.06·sin(3θ+1) + 0.035·cos(7θ+0.3)`.

Per-stage specs (`shape, rx, D, sy`): baby (drop, 12.5, 1.12, 1.0), child (blob, 14.5, –, 1.05),
teen (drop, 14.5, 1.36, 1.0), adult Sanguine (drop, 14.5, 1.58, 1.0), Clot (blob, 17.0, –, 1.0),
Curdle (jag, 16.5, –, 1.02), dead husk (drop, 11.2, 1.06, 0.62).

The egg is a separate rotated, slightly top-tapered ellipse (rx 10.5, ry 12.9, centred at y≈47) with speckles,
a glossy highlight, a pulsing glow and one or two jagged cracks based on `egg_pokes`.

Evolution: `fx.evolve_at` + `evolve_from` + `evolve_from_form` drive a 1.5 s eased morph
(`smooth(u)`) of shape, radius, sy, palette, with a hop and additive flash; the crown only
appears past 82 % morph. Hatch: 0.55 s pop-in scale, shell-shard particles for 0.75 s, flash,
sparkles, 2 orbit rings.

### Body shading

Flat base fill (`#dc1f3a` for growing stages; slightly brighter Sanguine, rosier Clot, dusty
Curdle, grey husk), 1-px outline found by 4-neighbour inside tests, a lower rim shade where
`r/R > 0.80 && ty > 0.12·rx`, and a small two-tone gloss: a pale ellipse at
(−0.37rx, −0.46rx) (radii 0.085rx × 0.17rx) plus 1–2 hot glint pixels and a low-left dot.

### Face

Eyes are two short bars at `eye_ex = cx + 0.05·rx·sx + gdx`, `eye_ey = cy − 0.31·rx·sy + gdy`,
separated by `0.215·rx·sx` (×1.28 for curved styles), right eye 0.5 px higher and 10 %
shorter. `gdx/gdy` come from pointer gaze (`fx.gaze_live`) or an idle sine drift, clamped to
±0.12 rx / ±0.09 ry; tick thickness is 3 px at r ≥ 16 (Clot/Curdle), 2 px otherwise. Eye styles:

| style | drawing | used when |
|---|---|---|
| TICK | two slanted rounded bars (`\` lean 0.42, length 0.42r) | calm idle (with generated double-blink windows: `t % 3.3 > 3.16` or `t % 7.7 > 7.56`) |
| WIDE | same, 14 % longer | hatch/evolve start, play, looking at food |
| BLINK | horizontal dashes | periodic blink |
| FLAT | 1-px horizontal dashes + lid pixel | hungry or sad, refused feed |
| HAPPY | `^ ^` chevrons (thickness 1, 2 at very large sizes) | hatch, evolve, poke reaction, feed end, playing after a hit |
| SLEEP | U-shaped closed arcs | asleep |
| ANGRY | flipped `//` ticks + brow pixels | poke-spam sulk |
| SQUINT | `> <` | mid-chomp |
| DIZZY / DEAD | X marks | dead husk (dull colour) |
| (twitch) | right eye nudged 1 px | Curdle, when `sin(t·6.4) > 0.78` |

Mouth: tiny dark pixel motif under the eyes — neutral/smile, fang, open (with tongue and a
tooth), sad, sleep, chomp. A cyan tear pixel slides down when joy is ≤ 0.6 (or Curdle with
low needs); rosy cheek pixels appear on Clot / happy child+; Curdle gets a hairline crack down
its left flank plus mould pixels; the dead husk gets a crack and rising smoke wisp. Sanguine
wears a 3-row gold crown (tips, gold band with ruby, dark base) resting on its tip, bobbing
on a sine.

### Motion envelopes (`PetFx`)

All envelopes are functions of `age = t − anchor`:

- breathing `sy *= 1 ± 0.022·sin(2.15t)` (asleep 0.035·sin(1.15t)); bottom stays on the floor
  (`cy = 47 − rx·sy + hop`), so squashes read as squash-and-stretch.
- poke (0.62 s): parabolic hop up 5.2 px, spring squash/stretch (`exp(−24a)` etc.), tiny x
  jitter; annoyed: ±0.9 px 47 rad/s jitter + 0.95 squash.
- feed accepted: fly-in 0.5 s (no body change; eyes wide/open mouth), chomp 0.5–0.85 s
  (squash pulse), chew hops to 1.5 s; refused: head shake 0.75 s. Morsel path is a bezier
  arc from (76,14) to (48,38) with crumbs at the chomp; refused morsel bounces away left.
- play: eager `abs(sin(4.6t))` hops + 9 Hz shimmer; hit (0.45 s) hop 4.6 px + stretch; round
  win: sparkle burst + `WHEE!`.
- evolution (1.5 s): hop 4 px + 22 rad/s shimmer while morphing.
- cleaning (0.8 s): three sparkles per cleaned pile; hatch (0.9 s): shards + 10 sparkles.
- orbit rings (`orbit_count`): Sanguine base 1; full joy (child+) +1; burst (`orbit_at` <3 s)
  +2; playing +1; hatch forces 2; evolving forces 3; capped at 3. Each ring is an ellipse
  (rx = 30 + 0.55·r + k·3.5, ry = 10.5 + 1.6k, tilt +0.16/−0.13/+0.05, speeds 1.25/−0.95/0.72)
  drawn as three comet-dash arcs around the loop (120 steps), back half before the pet and
  front half after, colours teal (`#2ad4c8`), gold (`#ffcf5a`), rose (`#ff5b86`), with white
  glint pixels every 15 steps.
- toast: 2 s, centered at y=14 with 1-px shadow, colour by kind (paper/gold/teal/red),
  shimmering out in the last 0.5 s; hidden while the play HUD shows `HITS n/3`.
- sleeping: candle dim/smoke, Zzz sprites drifting up-right, dim HUD/bar, closed eyes.

### `--demo` timeline (`demo.blood`, 48 s loop)

| time | segment |
|---|---|
| 0.0–2.5 | egg; pokes at 0.9 / 1.7 (cracks), third poke hatches at 2.5 |
| 2.5–8.0 | BABY; poke 4.0, feed 5.0 (`YUM!`), poke 6.6; evolves at 8.0 |
| 8.0–16.0 | CHILD; feed 10.2, play round 12.0–15.3 (hits at 13.0/13.8/14.6), wash 15.7, evolves at 16.0 |
| 16.0–24.0 | TEEN; poke 18.2, feed 19.4, poke 21.6; evolves to adult at 24.0 |
| 24.0–32.0 | SANGUINE (crowned, 3 orbits); pokes at 26.0 / 28.0; morph toward Clot begins at 32.0 |
| 32.0–37.0 | CLOT; poke 33.6, feed 34.4; morph toward Curdle at 37.0 |
| 37.0–42.5 | CURDLE (hungry/sad); poke 39.8 |
| 42.5–48.0 | asleep (Sanguine, Zzz, candle smoking) |

`demo_view(at)` wraps at the period; every frame is pure from `at`.

## Terminal front end (`app.blood`)

CLI flags: `--mode auto|kitty|halfblock`, `--fps 10..30`, `--demo`, `--at SECS`, `--shot PATH`,
`--scale 1..12` (PNG scale; also window size scale 2..8 in the window app), `--status`,
`--reset`, `--save PATH`, `--sleep`, `--awake`, `--borderless`, `--doctor`, `--version`,
`--help`. Errors exit 2 and name the bad flag. `--mode auto` only trusts an answered Kitty
probe (350 ms window, reply accumulated across reads, APC/CSI skipped in key scanning) —
environment hints are never trusted (the blank-screen regression from skywatch). Kitty
images are capped at 6× (720×480) and centered; half-block mode fits the 120×80 canvas into
the terminal cell grid at an integer scale when possible. Raw mode enter/leave, alternate
screen, signal watcher and poller mirror skywatch. Input keys are decoded by `scan_keys` with
CSI/SS3/APC skipping. The loop runs at `fps`, ticks `rt_tick`, saves every 10 s and on exit,
and presents via `present_frame`. `--shot` renders either a demo frame at `--at` or the live
pet (with offline catch-up) to a PNG at `--scale`. `--status` prints the pet summary and gate
arithmetic.

## Window front end (`window/main.blood`)

- `ui.Window.open(120*S, 80*S, "dropet", Theme.Dark, surface)` with `FloatingPanel { focus:
  Activating, min_w_pt: 120S, min_h_pt: 80S }` by default, or `OverlayHud { ignores_mouse:
  false }` for `--borderless`. `set_window_level(Floating)` is called for panels (EWMH
  `_NET_WM_STATE_ABOVE` on X11; note if Wayland returns false). OverlayHud is
  override-redirect (`_NET_WM_WINDOW_TYPE_NOTIFICATION`, above + sticky).
- `WinApp` implements `ui.App<Msg>` with `Msg.Click { x, y, clicks }`, `Pointer { x, y }`,
  `Leave`, `Key { code }`. Key bindings: Esc/q quit; f/1 feed; p/2 play; Space/3 poke;
  c/4 wash; n new egg. Pointer `.Down` (left) produces a click with its click count; right
  button maps to quit on hosts that forward it; `.Move`/`.Leave` update gaze.
- Main loop waits for input or the next frame (`poll_inputs` with a host-event buffer of 32),
  maps raw window points to canvas coordinates through `canvas_xy(raw, vw, vh, s)` using the
  integer scale `min(vw/120, vh/80)` clamped 1..12 and centered offsets. Clicks: top-right HUD
  corner double-click quits (`cx >= 104 && cy <= 13`); otherwise a bottom-bar hit (`button_hit`) or scene click
  (poke, or swing while a play round is active) goes to `rt_act`. Dead → any action new egg.
- Gaze: pointer inside the scene rows (13..67) → `rt_set_gaze(rt, clamp((gx−60)/30),
  clamp((gy−39)/21), true)`; elsewhere/absent → `live = false` (idle drift).
- Sleeping is re-evaluated at 2 Hz via `sleeping_at`; `rt_tick` runs every frame; saves happen
  on dirty flags and at most every 10 s; the on-exit save always runs for live mode.
- Rendering: `render_frame` into the shared canvas → `render_rgba` nearest-neighbour at S
  (alpha 255) → `sh.upload_image`, releasing the previous texture id → `w.invalidate()` →
  `w.step_host(app, mut sh)` → `sh.present` when the frame kind isn't Idle. `--demo` uses
  `demo_view(anim)` and never touches the save. `--status` delegates to `app_status`.

## Tests (34)

- `pet.blood`: hearts/rounding, labels, adult branches, local hour & sleep hours, egg pokes &
  timeout, feed/fullness/digestion/cleaning, growth gates, adult branch mapping, drain/sleep
  factor/mistakes, death + new generation, offline analytic catch-up, save round-trip and
  lenient parsing.
- `art.blood`: shape geometry (drop tip/side values, blob/jag bounds, inside tests), button
  hit map, full render matrix (every stage & adult form distinct and non-empty, poke/feed/
  refuse/play/clean/evolve/hatch/sleep/dead frames, determinism), orb helper.
- `rt.blood`: feed cooldown & refusal, poke cooldown/streak/toasts, play round timing and
  win rewards, wash, sleep/death/new-egg, evolution anchors & labels.
- `demo.blood`: timeline stage/form anchors, loop wrap, 192 sampled frames all render with
  many distinct hashes.
- `app.blood`: config parsing/defaults/errors/clamps, key scanner (CSI/APC skipping), layout
  fit math (Kitty cap 6×, half-block), disk save round-trip + atomic write + corrupt file.
