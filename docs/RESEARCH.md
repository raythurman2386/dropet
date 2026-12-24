# Research notes: Tamagotchi, Grok Bot avatars, the Blood drop

Written before the first line of `dropet`. Sources are public pages read on 2026-12-23;
links are kept so future changes can re-check the taste, not copied assets (the art is
drawn procedurally in Blood).

## 1. Classic Tamagotchi (P1/P2, 1996–97)

Primary references: the [Tamagotchi P1/P2 instruction guide](https://buy-tamagotchis.com/tamagotchi-p1-p2-guide),
the [Tamagotchi wiki](https://tamagotchi.fandom.com/wiki/Adult_stage), and two open-source
P1-inspired implementations ([usik/tamagotchi](https://github.com/usik/tamagotchi),
[siegerts/tama96 plan](https://github.com/siegerts/tama96/blob/main/plan.md)) whose design
notes summarise the original timings and mistake rules.

What the original does:

- **Lifecycle:** egg → baby → child → teen → adult (plus a secret adult). Hatching takes "a
  few minutes"; the baby stage lasts about an hour; later stages last days. Age ticks one
  "year" per real day.
- **Stats:** hunger and happiness are 4 hearts each; discipline is a bar; weight climbs on
  snacks. One meal fills one hunger heart; a snack or a won game fills one happiness heart.
- **Buttons/menu:** button A cycles icons (food, light, game, medicine, toilet, meter,
  discipline), B confirms, C cancels. There is no text on a Japanese P1/P2 screen — only
  icons.
- **Mini-game P1:** guess left/right for 5 rounds; 3 correct wins a happiness heart. P2 uses
  higher/lower numbers.
- **Care mistakes:** a call left unanswered too long (0 hearts, or the light left on at
  bedtime). In the community P1 recreations this is often modelled as a 15-minute unanswered
  window. Care mistakes + discipline + heart levels decide evolution. The P1 tree splits into
  good care (Mametchi / Ginjirotchi / Mimitchi…) and poor care (Tarakotchi, Nyorotchi, …).
- **Poop and illness:** mess appears on the screen; leaving it causes illness; medicine may
  need more than one dose.
- **Sleep/light:** the pet sleeps on a schedule; the owner turns the light off. Time spent
  paused (clock set screen) does not count.
- **Death:** too many care mistakes, untreated illness, or old age. A fresh start follows.
- **Aesthetic:** a tiny low-resolution LCD with a few icons and a handful of frames per
  character; everything is readable at a glance.

### What dropet took

| P1 mechanic | dropet |
|---|---|
| egg → baby → child → teen → adult | kept, at 120×80 (9,600 pixels) with five hand-designed silhouettes |
| 4 hunger + 4 happiness hearts | kept (red and teal hearts in the HUD) |
| meals and mini-game | kept: FEED morsel, PLAY orb-bat game with a 15 s round and 3 hits to win |
| care mistakes decide adult form | kept, on one axis: lifetime mistakes 0–1 / 2–4 / 5+ → SANGUINE / CLOT / CURDLE |
| poop on screen | kept: scheduled by meals (38–65 s), cleaned with WASH, +1 care per poop |
| sleep schedule | kept: 23:00–06:59 local, 1/4 drain, Zzz |
| death | softened: only after 12 h with both meters at zero, then a husk; any interaction starts a new egg (generation +1) |
| discipline, medicine, snack vs. meal, light switch | dropped to keep the widget to four mouse buttons and two meters |
| real-time durations measured in hours/days | compressed + gated by care: baby→child 2 min + 8 care, child→teen 10 min + 24, teen→adult 30 min + 48; still ages offline |

The "grows as you poke it, play and feed it" brief is why every stage requires **both** time
and care earned in that stage: leaving it alone for a day never evolves it by itself (it
ages and hatches, but bond gates stay open), while a focused play session visibly moves the
progress bar and triggers two evolutions in about a quarter of an hour.

## 2. Grok Bot avatars (xAI, 2026)

Primary references: xAI's Grok Bot launch and design posts as summarised by the
[Mascot Atlas](https://atlas.mascotti.studio/m/grok-bot) and
[Mascotti's design write-up](https://mascotti.studio/blog/grok-bot-avatars-design/), the
[asvg Grok Bot logomark](https://asvg.app/icons/grok-bot) (path data and rendering), and the
open-source SVG recreation [jeremy-prt/bloub](https://github.com/jeremy-prt/bloub) plus its
docs/forks (14 measured animation states, radial-profile morphing).

Design facts:

- **The shape system:** eight flat, solid, saturated shapes — circle, blob, squircle, pill,
  triangle, hexagon, cloud and droplet. One shape + colour per bot; the system scales to a
  roster without new drawing.
- **The eyes:** exactly two small white marks, angled like opening quotation marks / leaning
  ticks (`\\`, about 26° off vertical in the Bloub measurements), sitting in the upper-right
  area of the shape (the logomark is a near-black circle with the two white ticks upper-right).
- **Status is motion, not chrome:** idle is calm and curious with blinking and small gaze
  drift; working/thinking adds eager movement; waiting or blocked is still and flat; finished
  bots toss coloured **orbiting loops** around themselves instead of a check-mark badge. xAI
  deliberately dropped status dots and three-dot ellipses.
- **Motion character:** Bloub's frame-by-frame study found exponential ease-outs, a body that
  never overshoots, and eyes that morph independently of the body; bodies morph through a
  radial profile rather than swapping sprites. The sign-in screen shows the shapes; the real
  page has waking and humming states and pointer-following eyes.
- **Colour:** one flat saturated colour per bot (the related Groklet mascot is teal), eyes
  always white.

### What dropet took

- **Silhouette language:** the drop/body is a radial profile `R(θ)` blended between shapes
  (droplet, blob, jagged cloud) with an eased morph during evolution — the same idea as
  Bloub's radial-profile morph.
- **The face:** two slanted white tick eyes, right eye slightly smaller/higher, shifted to
  the right of centre. Eye styles are drawn as short pixel strokes (ticks, flat dashes,
  blink, `^ ^` chevrons, `> <` squint, sleepy U arcs, crossed-out/dead Xs, annoyed flipped
  ticks), with gaze drift + pointer following and a generated blink schedule.
- **Status in motion:** orbiting comet-dash loops in teal/gold/rose appear when joy is full
  (child+), permanently on the Sanguine adult, in bursts after pokes/wins/evolutions, and
  during the play round. No status dot or labels beyond the tiny HUD text.
- **Palette contrast:** a saturated crimson flat body with a minimal two-tone highlight
  (the gloss is what makes it read as a blood drop rather than a plain blob); teal as the
  secondary accent (Groklet's colour, used for joy hearts, play orb and one orbit).

We did **not** copy xAI artwork or the Bloub code/vector paths; the pixel shapes are computed
in Blood from the described geometry.

## 3. The Blood language logo

Source: [blood-lang.org](https://blood-lang.org) (header lockup SVG) and its
[favicon.svg](https://blood-lang.org/favicon.svg) (read 2026-12-23).

- The mark is a **teardrop**: a small rounded tip (r≈20) whose straight tangents flare into a
  large bottom circle (r≈158), so height ≈ 1.42 × width. (The source is the public
  `favicon.svg` / header lockup linked above; the path geometry is described here only as
  measurements, not redistributed as an asset.)
- Brand colours: the favicon is `#dc1f3a` on `#0e0e0e`; the site uses near-black `#090909`,
  white ink, and red stamp accents with rough "ink" filters and flickering/debossing motion.
- The site's language is terse and all lower-case ("a stupidly fast language for building
  anything"), with stamp/ink textures and small monospace details.

### What dropet took

- **Geometry (inspired by, not the official mark):** a parametric radial profile with a
  tangent cone of "pointiness" `D` above a bottom circle: `r = 1` for angles at/below the
  tangent and `r = 1 / (a·|cosθ| − b·sinθ)` for the cone, with `b = 1/D`, `a = √(1−D²)` and
  `D=1` clamped at 1.04. Growing stages use `D = 1.12` (baby, chubby), blob (child),
  `D = 1.36` (teen) and `D = 1.58` for the Sanguine adult — close to the logo's proportions,
  drawn entirely in original pixel code.
- **Colour:** body base is `#dc1f3a` (Blood red) with derived highlight/shade/outline tones;
  the backdrop is near-black plum, the HUD is ink-on-dark.
- **A wink to the name:** the Sanguine adult (good care) gets a small gold crown on the drop's
  tip and the Blood-red brand silhouette; the pet's overall body *is* the logo growing up.

## 4. Blood types for the hatch roll (game weights, not medical data)

Background read for the rarity ordering and palette:
[Blood Groups in Infection and Host Susceptibility (Clin Microbiol Rev, 2015)](https://journals.asm.org/doi/10.1128/cmr.00109-14)
(ABO distributions vary by population; O and A are frequently the most common, AB the
least), the [American Red Cross blood types overview](https://www.redcrossblood.org/donate-blood/blood-types.html),
[Bombay phenotype (Oh)](https://en.wikipedia.org/wiki/Bombay_phenotype),
[Vel blood group](https://en.wikipedia.org/wiki/Vel_blood_group) and
[Rh-null phenotype](https://en.wikipedia.org/wiki/Rh_null_phenotype).

- Real-world **ABO/Rh** ordering: O+ and A+ common, B+ less so, AB+ rarer; Rh-negative is
  less common than Rh-positive in most populations. dropet uses rounded weights (O+ 38.5,
  A+ 35, B+ 8.4, AB+ 3.4, O- 5.2, A- 3.1, B- 0.9, AB- 0.5 out of 1000) as game probabilities,
  not a clinical table.
- Real-world **rare phenotypes**: Bombay (Oh), Vel-negative and Rh-null are genuinely very
  rare (Rh-null is famously ~1 in 6 million). A virtual pet would essentially never show
  them at real frequencies, so dropet boosts them to 2.8% / 1.4% / 0.8% (rare total 5%):
  rare enough to feel special, common enough to see in a long-lived pet or the rotating demo.
- **Palette idea:** let ABO/Rh types move across primary-ish hues — crimson, vermilion,
  blue, violet, with darker Rh-negative variants — and give the three rare phenotypes their
  own jewel tones: emerald for Bombay, magenta for Vel-negative and gold for "golden blood"
  (Rh-null). The tiny HUD codes `Oh`, `Vel`, `Rh0` are 3×5 pixel-font abbreviations.

No third-party medical text or imagery is included; the table is an original game design
informed by these public background sources.

## Sources

- Tamagotchi P1/P2 guide: https://buy-tamagotchis.com/tamagotchi-p1-p2-guide
- Tamagotchi wiki, Adult stage: https://tamagotchi.fandom.com/wiki/Adult_stage
- usik/tamagotchi (terminal pet, full P1-ish mechanics): https://github.com/usik/tamagotchi
- siegerts/tama96 plan (P1 timings/mistakes): https://github.com/siegerts/tama96/blob/main/plan.md
- Mascot Atlas — Grok Bot: https://atlas.mascotti.studio/m/grok-bot
- Mascotti — "What are the Grok Bot avatars?": https://mascotti.studio/blog/grok-bot-avatars-design/
- asvg — Grok Bot logomark: https://asvg.app/icons/grok-bot
- Bloub (SVG recreation of the Grok Bot avatar): https://github.com/jeremy-prt/bloub
- xAI Grok Bot launch/design posts (as linked from the Atlas): https://x.ai/news/introducing-grok-bot ,
  https://x.ai/news/designing-grok-bot
- Blood: https://blood-lang.org and https://blood-lang.org/favicon.svg
- Blood type background: https://journals.asm.org/doi/10.1128/cmr.00109-14 ,
  https://www.redcrossblood.org/donate-blood/blood-types.html ,
  https://en.wikipedia.org/wiki/Bombay_phenotype , https://en.wikipedia.org/wiki/Vel_blood_group ,
  https://en.wikipedia.org/wiki/Rh_null_phenotype

## Licensing note

These pages are cited for research, facts and inspiration; the names and marks belong to
their owners (Tamagotchi: Bandai; Grok / Grok Bot: xAI; Bloub: its authors, MIT; Blood and
its drop mark: Anomaly). dropet is an unaffiliated fan project: no third-party artwork, code
or logo files are included from any of them (see [../NOTICE.md](../NOTICE.md) for the full
disclaimer and the single vendored MIT component).
