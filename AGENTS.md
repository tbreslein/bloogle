# Agents

## Versioning and tags

- The version of bloogle follows the pinned Blood compiler version in
  `flake.nix` (`version = "0.0.30"` at the time of writing). Do not invent a
  separate versioning scheme for tags.
- Do not create, move, or push version tags for ordinary changes. A version tag
  is only created when the Blood compiler version in `flake.nix` is bumped.
- When the compiler version is bumped, tag the commit that bumps it with a tag
  named exactly that compiler version string, with no prefix or suffix (for
  example `0.0.30`). Use an annotated tag:

  ```sh
  git tag -a 0.0.30 -m "bloogle 0.0.30"
  git push origin 0.0.30
  ```

  That commit updates `flake.nix` (version, source hash, release URLs),
  `flake.lock` if either input changes, and `data/index.tsv` regenerated from
  the matching Blood source.
