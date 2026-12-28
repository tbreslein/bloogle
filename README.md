# Bloogle

Hoogle-style fuzzy search for Blood's standard library (`std/`) and first-party
packages (`pkg/`), with a CLI and an interactive TUI.

The checked-in index (`data/index.tsv`) is generated from Blood v0.0.25 and
covers public functions, methods, structs, enums, traits, services, layers,
constants, refined types and impls.

## Build

```sh
blood build bloogle.main -o bloogle
blood test
```

## CLI

```sh
bloogle trim                      # fuzzy search names, then signatures
bloogle 'option map'              # terms match across a qualified name or signature
bloogle --kind struct vec         # restrict to one kind
bloogle --limit 0 str             # show every match
bloogle --docs std.text.trim      # print the full documentation
bloogle -n 5 --kind fn parse_u64
```

Results are ranked by name before signature matches, and each result shows its
signature, summary and source file. Exit status is `0` when there are matches,
`1` when there are none and `2` for usage or index errors.

Options:

| Option | Meaning |
|---|---|
| `-i, --index PATH` | Index file to load |
| `-n, --limit N` | Maximum results, default `10` (`0` = all) |
| `-k, --kind KIND` | Only one kind: `fn`, `struct`, `enum`, `trait`, `impl`, `const`, `service`, `layer`, `refined`, `bundle` |
| `--docs` | Print full docs instead of the first line |
| `--tui` | Force the interactive picker |
| `-h, --help`, `-V, --version` | Usage / version |

Running `bloogle` with no query on a terminal opens the TUI. `bloogle --tui query`
opens it with the query prefilled.

## TUI

```sh
bloogle                           # or: bloogle --tui [QUERY]
```

- Type to fuzzy filter; type words to match a qualified name (e.g. `option map`).
- `Up`/`Down` (and `PgUp`/`PgDn`) move through results.
- `Enter` accepts the selected entry, exits, and prints it to stdout.
- `Esc` exits without printing.
- The left pane lists matches; the right pane shows the full signature, kind,
  source file and documentation.
- Colors use the terminal's standard ANSI 16-color palette (no truecolor), so
  the picker follows your terminal theme.

## Index location

`bloogle` looks for the index in this order:

1. `--index PATH`
2. `$BLOOGLE_INDEX`
3. `data/index.tsv` in the current directory
4. `$HOME/.cache/bloogle/index.tsv`

## Regenerating the index

Requires a Blood source checkout and `blood` on `PATH`:

```sh
python3 scripts/gen_index.py \
  --root /path/to/blood \
  --out ~/.cache/bloogle/index.tsv \
  --label "blood v0.0.25 (std + pkg)"
```

The script runs `blood map --sig --docs --json std pkg` in the checkout and
writes the TSV read by Bloogle. `--from-json FILE` can reuse saved output from
that command.
