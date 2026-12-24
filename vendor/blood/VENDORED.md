# Vendored Blood 0.0.19 UI subset

This directory carries the local workspace members from Blood `v0.0.19` (commit
`2d107f137191b2c89b36998034017627a48fbf34`) needed to build `dropet-window` offline:

- `pkg/abi` — layout/ABI derive support
- `pkg/ui` — retained UI toolkit and pure support kernels (`authority`, `doc`, `handoff`,
  `render_plan`, `tokens`, plus the internal modules the `ui` package compiles)
- `pkg/ui/linux`, `pkg/ui/win`, `pkg/ui/mac` — native hosts (only the Linux X11/wgpu path is
  used by this project)

Upstream is MIT licensed, Copyright (c) 2026 Anomaly; see `LICENSE` in this directory
(unchanged upstream text).

## Why vendored

In Blood 0.0.19, packages fetched with `source: .Blood` are mounted under
`.blood/pkgs/` and compiled as *external* FFI packages. Linux external compiles add
`-fno-gnu-inline-asm`, while `ui/linux/ui_linux.h` uses a small `__asm__` section
(`UI_LINUX_DEP_LIB`, `.deplibs`) to declare optional Wayland/X11/wgpu/HarfBuzz link
libraries. Keeping the UI subset as local workspace members lets the pinned compiler
build it unmodified and keeps the workspace self-contained.

The root `workspace.blood` lists the members needed by `dropet_window` (`abi`, `ui`,
`ui/authority`, `ui/doc`, `ui/handoff`, `ui/render_plan`, `ui/tokens`); the remaining
`pkg/ui/*` directories are part of the copied `ui` package tree.

## Modifications from upstream

- Test files (`*_tests.blood`), fixtures, examples and unneeded sibling packages were
  removed (for example `pkg/image`, `pkg/ui/web` and `pkg/ui/terminal`).
- Package manifests were reduced to the fields needed for building; the `ui` FFI link
  blocks are otherwise unchanged.
- This Markdown note is local to this repository.
