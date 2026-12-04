#!/usr/bin/env python3
"""scripts/lint_bare_decimals.py: the reviewer lint for decimals in Markdown result tables.

    python3 -m unittest tests.test_lint_bare_decimals

Two things are pinned. What the lint flags and what it leaves alone, through its command
line, each case a must-flag or must-pass table. And that it ships off: no git hook, no CI
workflow, no settings file and no hook script of this repository names it, so running it
stays a reviewer's decision (CLAUDE.md, "Hooks ship, they do not switch themselves on").
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINT = ROOT / "scripts" / "lint_bare_decimals.py"
NAME = LINT.stem


def table(header: str, *rows: str, before: str = "") -> str:
    sep = "|" + "|".join("---" for _ in header.strip("|").split("|")) + "|"
    return "\n".join(["# Note", "", *([before] if before else []), header, sep, *rows, ""])


class Flags(unittest.TestCase):

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        subprocess.run(["rm", "-rf", str(self.tmp)])

    def run_lint(self, *texts: str, args: tuple[str, ...] = ()) -> subprocess.CompletedProcess:
        paths = []
        for n, text in enumerate(texts):
            p = self.tmp / f"note{n}.md"
            p.write_text(text, encoding="utf-8")
            paths.append(str(p))
        return subprocess.run([sys.executable, str(LINT), *args, *paths], capture_output=True, text=True)

    def flagged(self, text: str) -> list[str]:
        r = self.run_lint(text)
        self.assertIn(r.returncode, (0, 1), r.stderr)
        self.assertEqual(r.returncode, 1 if r.stdout else 0)
        return [line.split("bare decimal ")[1].split(" ")[0].rstrip(":") for line in r.stdout.splitlines()]

    def test_a_bare_decimal_is_flagged_with_its_line_and_column(self):
        r = self.run_lint(table("| Quantity | Value |", "| g | 9.7976 |", "| n | 12 |"))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
        self.assertIn('note0.md:5: bare decimal 9.7976 in column "Value"', r.stdout)

    def test_integers_are_left_alone(self):
        self.assertEqual(self.flagged(table("| Item | Count |", "| lanes | 4 |", "| runs | 1200 |")), [])

    def test_negative_and_scientific_decimals_are_decimals(self):
        self.assertEqual(self.flagged(table("| Q | Value |", "| a | -0.5 |", "| b | 1.2e-3 |")),
                         ["-0.5", "1.2e-3"])

    def test_a_plus_minus_anywhere_in_the_row_covers_it(self):
        self.assertEqual(self.flagged(table("| Q | Value | Spread |", "| g | 9.798 | ± 0.019 |",
                                            "| h | 1.25 +/- 0.02 | |")), [])

    def test_an_uncertainty_column_covers_the_row_only_where_it_holds_a_figure(self):
        text = table("| QUANTITY | VALUE | UNIT | u_c | k |",
                     "| g | 9.7976 | m/s² | 0.0086 | 2.18 |",
                     "| h | 1.25 | m | — | 2.0 |")
        self.assertEqual(self.flagged(text), ["1.25", "2.0"])

    def test_the_headings_that_name_an_uncertainty(self):
        for heading in ("u", "U (k = 2)", "u_num", "$u_{model}$", "σ", "Std error", "95 % CI", "**Uncertainty**"):
            with self.subTest(heading=heading):
                self.assertEqual(self.flagged(table(f"| Q | Value | {heading} |", "| a | 3.20 | 0.05 |")), [])

    def test_a_heading_that_only_starts_with_u_is_not_one(self):
        self.assertEqual(self.flagged(table("| Q | Value | Unit |", "| a | 3.20 | 0.5 mm |")), ["3.20", "0.5"])

    def test_the_concise_form_and_an_estimate_label_cover_their_cell(self):
        text = table("| Q | Value |", "| a | 9.7976(86) |", "| b | ~0.5 |", "| c | ≈ 2.5 |",
                     "| d | 3.0 (order of magnitude) |", "| e | 0.75 |")
        self.assertEqual(self.flagged(text), ["0.75"])

    def test_what_is_not_a_result_is_not_read(self):
        text = table("| Key | Default |", "| version | 1.2.3 |", "| code | `0.25` |",
                     "| clause | §7.2 |", "| tag | v1.5 |", "| link | [doc](notes/2.5.md) |")
        self.assertEqual(self.flagged(text), [])

    def test_a_fenced_table_and_the_header_row_are_not_read(self):
        fenced = "```\n| a | b |\n|---|---|\n| 1.5 | 2.5 |\n```\n"
        self.assertEqual(self.flagged(fenced + table("| Scale 1.5 | Value |", "| a | 7 |")), [])

    def test_the_comment_above_a_table_switches_that_table_off_only(self):
        off = table("| Key | Default |", "| threshold | 1.0 |", before="<!-- bare-decimals: off -->")
        on = table("| Q | Value |", "| a | 0.75 |")
        self.assertEqual(self.flagged(off), [])
        self.assertEqual(self.flagged(off + "\n" + on), ["0.75"])

    def test_a_directory_is_walked_and_a_clean_run_exits_zero(self):
        (self.tmp / "sub").mkdir()
        (self.tmp / "sub" / "a.md").write_text(table("| Q | Value |", "| a | 0.75 |"), encoding="utf-8")
        (self.tmp / "sub" / "b.txt").write_text(table("| Q | Value |", "| a | 0.25 |"), encoding="utf-8")
        r = subprocess.run([sys.executable, str(LINT), str(self.tmp / "sub")], capture_output=True, text=True)
        self.assertEqual((r.returncode, len(r.stdout.splitlines())), (1, 1), r.stdout)
        clean = self.run_lint("# Note\n\nProse with 0.75 in it, and no table.\n")
        self.assertEqual((clean.returncode, clean.stdout), (0, ""))

    def test_no_argument_is_a_usage_error_and_a_missing_file_is_not_a_pass(self):
        self.assertEqual(subprocess.run([sys.executable, str(LINT)], capture_output=True).returncode, 2)
        r = subprocess.run([sys.executable, str(LINT), str(self.tmp / "absent.md")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stderr)


class ShipsOff(unittest.TestCase):
    """Nothing this repository executes on its own names the lint."""

    def wired(self) -> list[Path]:
        places = [ROOT / ".githooks", ROOT / ".github", ROOT / "hooks", ROOT / ".claude",
                  ROOT / "instance-template"]
        files = [p for place in places if place.exists() for p in place.rglob("*") if p.is_file()]
        self.assertTrue(any(p.parent == ROOT / ".githooks" for p in files), "the git hooks were not read")
        self.assertTrue(any(ROOT / ".github" in p.parents for p in files), "the workflows were not read")
        return [p for p in files if p.suffix != ".md" and NAME in p.read_text(encoding="utf-8", errors="ignore")]

    def test_no_hook_workflow_or_settings_file_runs_it(self):
        self.assertEqual([str(p.relative_to(ROOT)) for p in self.wired()], [])

    def test_no_other_script_calls_it(self):
        callers = [p.name for p in (ROOT / "scripts").iterdir()
                   if p.is_file() and p != LINT and p.suffix in (".py", ".sh")
                   and NAME in p.read_text(encoding="utf-8", errors="ignore")]
        self.assertEqual(callers, [])

    def test_the_opt_in_is_documented(self):
        index = (ROOT / "scripts" / "_index.md").read_text(encoding="utf-8")
        self.assertIn(f"`{LINT.name}`", index)
        self.assertIn("## The reviewer lint", index)
        self.assertIn(".githooks.d/pre-commit/", index.split("## The reviewer lint")[1])


if __name__ == "__main__":
    unittest.main()
