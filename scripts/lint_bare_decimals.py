#!/usr/bin/env python3
"""Reviewer lint: a decimal in a Markdown result table that shows no uncertainty.

Opt-in. Nothing in this repository runs it: no git hook, no CI job, no settings entry.
A reviewer points it at the notes under review; see scripts/_index.md, "The reviewer lint".

    python3 scripts/lint_bare_decimals.py NOTE.md [DIR ...]   # exit 1 if anything is flagged

Why: a number in a table reads as exact to whoever cites it next. A quantitative result is
reported with its uncertainty (systems/memory-layer.md, "A number is promoted with its
uncertainty"), and a table is where the uncertainty is most often dropped.

What is flagged: a decimal (`9.7976`, `-0.5`, `1.2e-3`) in a body cell of a pipe table, when
the row does not show how far it can be trusted. A decimal is covered when

  * its row has a `±` or `+/-` in any cell;
  * its row has a figure in an uncertainty column: one headed `u`, `u_c`, `u_num`, `U`,
    `±`, `σ`, `sigma`, `sd`, `std`, `stderr`, `sem`, `uncertainty`, `error`, `CI`, `interval`;
  * its cell uses the concise form, `9.7976(86)`;
  * its cell labels it an estimate: `~`, `≈`, `∼`, `≲`, `≳`, "order of magnitude",
    "approx", "estimate".

Not read: fenced code, inline code, link targets, the header row, version-like tokens
(`1.2.3`), section numbers (`§7.2`), numbers glued to a word (`v1.2`). Integers are counts
and are left alone. A table that is not a result table (configuration defaults, versions)
is switched off by the comment `<!-- bare-decimals: off -->` on the line above it.

It is a lint, not a gate: it cannot tell a result from any other decimal, so it is wrong in
both directions and a person decides. That is why it ships off.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

FENCE = re.compile(r"^\s*(```|~~~)")
SEPARATOR = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
CELL_SPLIT = re.compile(r"(?<!\\)\|")
INLINE_CODE = re.compile(r"`[^`]*`")
LINK_TARGET = re.compile(r"\]\([^)]*\)")
DECIMAL = re.compile(r"(?<![\w.§])[-+−]?\d+\.\d+(?:[eE][-+−]?\d+)?(?!\d|\.\d)")
PLUS_MINUS = re.compile(r"±|\+/-")
CONCISE = re.compile(r"\d\s?\(\d+\)")
ESTIMATE = re.compile(r"[~≈∼≲≳]|order[- ]of[- ]magnitude|approx|estimate", re.I)
UNCERTAINTY_HEADER = re.compile(
    r"(?:^|[^a-z])(?:u(?:_\{?[a-z0-9]+\}?)?|σ|sigma|sd|std|stderr|sem|uncertainty|error|ci|interval"
    r"|±|\+/-)(?:$|[^a-z])")
SWITCH_OFF = re.compile(r"<!--.*bare-decimals:\s*off.*-->")


def cells(line: str) -> list[str]:
    parts = CELL_SPLIT.split(line.strip())
    if parts and not parts[0].strip():
        parts = parts[1:]
    if parts and not parts[-1].strip():
        parts = parts[:-1]
    return [LINK_TARGET.sub("]", INLINE_CODE.sub("", p)).strip() for p in parts]


def lint(text: str) -> list[tuple[int, str, str]]:
    """(line number, the decimal, its column heading) for every bare decimal in `text`."""
    lines = text.splitlines()
    found: list[tuple[int, str, str]] = []
    in_fence = False
    last_prose = ""          # the last non-blank line before a table
    i = 0
    while i < len(lines):
        line = lines[i]
        if FENCE.match(line):
            in_fence = not in_fence
        is_header = (not in_fence and "|" in line and i + 1 < len(lines)
                     and "|" in lines[i + 1] and SEPARATOR.match(lines[i + 1]))
        if not is_header:
            if line.strip():
                last_prose = line
            i += 1
            continue
        header = cells(line)
        unc_cols = {n for n, h in enumerate(header)
                    if UNCERTAINTY_HEADER.search(re.sub(r"[*$\\]", "", h).lower())}
        off = bool(SWITCH_OFF.search(last_prose))
        i += 2
        while i < len(lines) and lines[i].strip() and "|" in lines[i]:
            row = cells(lines[i])
            covered = (any(PLUS_MINUS.search(c) for c in row)
                       or any(re.search(r"\d", row[n]) for n in unc_cols if n < len(row)))
            for n, cell in enumerate(row):
                if off or covered or n in unc_cols or CONCISE.search(cell) or ESTIMATE.search(cell):
                    continue
                for m in DECIMAL.finditer(cell):
                    found.append((i + 1, m.group(0), header[n] if n < len(header) else ""))
            i += 1
        last_prose = ""
    return found


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip(), file=sys.stderr if not argv else sys.stdout)
        return 2 if not argv else 0
    files: list[Path] = []
    for arg in argv:
        p = Path(arg)
        files.extend(sorted(p.rglob("*.md")) if p.is_dir() else [p])
    total = 0
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"{path}: unreadable ({type(e).__name__})", file=sys.stderr)
            return 2
        for line, number, column in lint(text):
            total += 1
            where = f' in column "{column}"' if column else ""
            print(f"{path}:{line}: bare decimal {number}{where}: no uncertainty in the row")
    if total:
        print(f"{total} bare decimal(s) in {len(files)} file(s). Give each its uncertainty, label "
              "it an estimate, or switch the table off if it holds no results.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
