#!/usr/bin/env python3
"""Generate data/index.tsv from a Blood source checkout using `blood map`.

Usage: scripts/gen_index.py [--root BLOOD_CHECKOUT] [--out data/index.tsv] [--from-json FILE]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def escape_doc(text: str) -> str:
    # The Blood reader decodes \\, \n and \t in the doc field.
    return (
        text.replace("\\", "\\\\")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "\\n")
        .replace("\t", "\\t")
    )


def single_line(text: str) -> str:
    return " ".join(text.replace("\t", " ").splitlines())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="Blood source checkout to index")
    ap.add_argument("--out", default="data/index.tsv")
    ap.add_argument("--from-json", help="Read saved `blood map --sig --docs --json` output")
    ap.add_argument("--label", default="", help="Optional source label written into the header")
    args = ap.parse_args()

    if args.from_json:
        raw = Path(args.from_json).read_bytes()
    else:
        proc = subprocess.run(
            ["blood", "map", "--sig", "--docs", "--json", "std", "pkg"],
            cwd=args.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if proc.returncode != 0:
            sys.stderr.write(proc.stderr.decode("utf-8", "replace"))
            return proc.returncode
        raw = proc.stdout

    data = json.loads(raw)
    if not data.get("ok", True):
        sys.stderr.write(f"blood map failed: {data}\n")
        return 1

    rows = []
    for item in data.get("sigs", []):
        kind = single_line(item["kind"])
        name = single_line(item["name"])
        file = single_line(item["file"])
        sig = single_line(item["sig"])
        doc = escape_doc(item.get("doc", ""))
        if not name or not kind or not sig:
            continue
        rows.append((name, kind, file, sig, doc))
    rows.sort(key=lambda r: (r[0], r[1]))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# bloogle index v1\tkind\tname\tfile\tsig\tdoc"]
    if args.label:
        lines.insert(0, f"# source: {args.label}")
    for name, kind, file, sig, doc in rows:
        lines.append("\t".join((kind, name, file, sig, doc)))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stderr.write(f"wrote {len(rows)} entries to {out}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
