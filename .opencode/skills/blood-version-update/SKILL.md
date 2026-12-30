---
name: bloogle blood version update
description: Update bloogle's pinned Blood toolchain — bump flake pins, refresh locks and the generated std index, migrate TUI/color APIs, tag the compiler version, and report std-lib opportunities. Use for Blood version bumps in this repo or when /update-blood delegates to it.
---

# bloogle Blood version update

Inputs: TARGET is the Blood version to move to (if absent, read the latest release tag from https://api.github.com/repos/anomalyco/blood/releases/latest and strip the leading `v`). If /update-blood delegated to you, it supplies TARGET, the extracted Blood source path (with `releases/` notes), the old-skill path, and the updated skill path. Otherwise load the `blood` skill at `~/gearflake/dotfiles/opencode/skills/blood/SKILL.md` and fetch the vTARGET release archive for its release notes. When present, the cache directory `~/Projects/.blood-versions/vTARGET/` holds `source/` release notes, `old-skill/`, `signatures.txt` and `api-diff.txt` for analysis.

Before changing anything, compare the old skill (or the previously pinned version's docs) with the updated skill and read the release notes. Work only in this repository. Check `git status` first and never commit pre-existing unrelated changes.

Read `AGENTS.md`: its versioning and tag rules are mandatory for this repo.

If the orchestrator supplied cached hashes (`$HOME/Projects/.blood-versions/vTARGET/pins.env`), run `~/gearflake/scripts/bump-blood-flake.sh <TARGET> .` from this repo root instead of editing `flake.nix` by hand. Otherwise bump the Blood pin in `flake.nix` directly:
- set `version = "TARGET"`
- refresh `sourceHash` with `nix store prefetch-file --unpack --json https://github.com/anomalyco/blood/archive/refs/tags/vTARGET.tar.gz`
- refresh each release asset hash (`macos-arm64`, `linux-x86_64`, `linux-arm64`) with `nix store prefetch-file --json <url>`
- keep SRI `sha256-...` format; leave unrelated dependencies unchanged
- update `flake.lock` only if an input changed

## Verify and fix

Root package plus `package.lock` (`tui`, `terminal`, `fuzzy`, `ui.tokens`, `ui.doc`, etc.). Verify:

```sh
nix develop --command env BLOOD_TOOLCHAIN=local blood check
nix develop --command env BLOOD_TOOLCHAIN=local blood test
```

Expected breakage type: removed/changed BRUI APIs (e.g. 0.0.26 replaced `terminal.ColorDepth` with `std.sys.ColorDepth` and `tui.Color` with `ui.tokens.PackedColor`). Fix in `tui.blood` and `tui_tests.blood` as needed; refresh `package.lock` with `blood pkg update` (or `blood pkg lock --offline` when dependencies are local).

## Bump bookkeeping required by AGENTS.md

The compiler-bump commit must also:
- update factual version references in `README.md` (and `AGENTS.md` example if needed)
- regenerate `data/index.tsv` from the matching Blood source with `python3 scripts/gen_index.py --root <extracted-bloods-source> --out data/index.tsv --label "blood v<TARGET> (std + pkg)"` (or `--from-json` from a saved `blood map --sig --docs --json std pkg` run); do not hand-edit the TSV
- create an annotated tag on the bump commit and push it:

```sh
git tag -a <TARGET> -m "bloogle <TARGET>"
git push origin <TARGET>
```

Commit the bump and breakage fixes only, staging explicit paths (never `git add -A` over unrelated dirty files). Use a clear message naming the Blood version.

Push only when the commit contains nothing beyond the version bump, repo-required bump bookkeeping, and breakage fixes. Use plain `git push` (git rejects non-fast-forward pushes by default; there is no `--ff-only` push option). If you changed scope, applied refactors, or left required repo bump work undone, do not push; report exactly what remains.

Repo-mandated bump bookkeeping (lock refresh, version refs, regenerated index, tag) counts as the version bump here. Push branch and tag only when no other work was added.

Read-only analysis (do not apply): compare the previously pinned Blood version with TARGET using the release notes and old-vs-new skill diff, then inspect this repo for concrete useful standard-library or language changes — a new std function replacing hand-written code, a new feature simplifying code or removing a workaround, or changed/removed API behavior the project uses. Cite file paths and line numbers, explain the change and benefit, and state explicitly when there are none.

Specific focus: inspect the regenerated index diff and release notes for new std/pkg symbols that could replace hand-rolled code in `tui.blood`/`main.blood`/`model.blood`; report, do not apply.

Report back: check/test commands and results, breakage fixes made, commit hash and push status (or why not pushed and what remains), and the read-only std-lib/language findings.
