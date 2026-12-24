# Notices, credits and disclaimers

`dropet` is an independent fan/community project. It is **not affiliated with, sponsored by,
or endorsed by** Bandai, xAI, Anomaly, or any of the projects and companies whose work is
referenced in its documentation. Names and marks are used only for identification, research
and attribution.

## Research references and inspiration

`docs/RESEARCH.md` lists public sources that were read before the project was built. Those
sources informed game rules, motion ideas and geometric proportions; no third-party assets
were copied into this repository.

- **Tamagotchi** is a trademark of Bandai Co., Ltd. The project references the classic
  P1/P2 *care-loop mechanics* (life stages, hearts, care mistakes, a guess-style mini-game)
  at a conceptual level. No Bandai characters, names, sprites, logos, icons or other assets
  are included, and the pet's name, art and code are original.
- **Grok / Grok Bot / Groklet** are marks of xAI. The project studied public descriptions of
  xAI's Grok Bot avatar system (flat saturated shapes, two slanted white tick eyes, status
  shown through motion and orbiting loops). No xAI artwork, logo files, fonts, code, vector
  paths or avatar exports are included: the tick eyes, faces, shapes and loops are drawn
  procedurally in original Blood code.
- **Bloub** ([jeremy-prt/bloub](https://github.com/jeremy-prt/bloub)) is an MIT-licensed
  open-source SVG recreation of the Grok Bot avatar. It was read for animation observations
  (radial-profile morphing, easing, state timing) only; no Bloub code, SVG paths or assets
  are included. Its own README notes its MIT license covers its code, not the design it
  imitates.
- **Blood** and its drop mark are by [Anomaly](https://anoma.ly) /
  [blood-lang.org](https://blood-lang.org). `dropet` is written in Blood; the pet's teardrop
  silhouette, crimson palette and ink background are an original pixel-art homage to the
  Blood mark. No official Blood logo files are redistributed (the docs describe the public
  mark's proportions as measurements and link to its source). "Blood" is used only to refer
  to the programming language and its community.
- Guides, wikis, articles and repositories linked in `docs/RESEARCH.md` are summarised with
  short attributed quotes and links; no long excerpts are reproduced.

## Third-party code or assets included in this repository

- **`vendor/blood/`** — a subset of the Blood 0.0.19 `pkg/abi` and `pkg/ui` sources,
  Copyright (c) 2026 Anomaly, licensed under the MIT License (full text in
  `vendor/blood/LICENSE`). It is vendored so `dropet-window` can build offline as workspace
  members. See `vendor/blood/VENDORED.md`. This is the only third-party code or asset set
  in this repository.
- **Everything else** — the Blood sources, web host HTML/CSS/JS, compiled WebAssembly
  module, generated images, GIF/MP4, fonts (the 3×5 pixel font is hand-drawn in code) and
  documentation — was created for `dropet` and is covered by this repository's MIT
  `LICENSE`. The web page uses only system fonts and loads no third-party scripts, images or
  analytics.

## Trademark and license scope

This repository's MIT `LICENSE` grants copyright permissions for this project's code and
documentation. It does **not** grant any rights to third-party names, logos, character
designs or trademarks. Such marks remain the property of their respective owners. If you
plan to use `dropet` commercially, rebrand it, or use any referenced mark in a product name
or logo, review the relevant trademark and design-right rules (or seek legal advice)
yourself.

This notice is provided for transparency and attribution; it is not legal advice.
