#!/usr/bin/env python3
"""Writes src/catalogs.blood from the catalogs in i18n/, which are Omacalc's own."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEYS = ["Error", "Calculator", "Backspace", "All clear", "Toggle sign", "Percent", "Divide", "Multiply", "Subtract", "Add", "Equals"]

lines = []
for path in sorted((ROOT / "i18n").glob("*.json")):
    catalog = json.loads(path.read_text())
    if sorted(catalog) != sorted(KEYS) or not all(isinstance(v, str) and v and not set(v) & set('\t\n"\\$') for v in catalog.values()):
        sys.exit(f"{path.name} is not a whole catalog")
    lines.append("\\t".join([path.stem, *(catalog[k] for k in KEYS)]))
head = """/// What Omacalc says, in every language Omarchy offers. Written by tools/words.py from i18n/.
namespace omacalc.words

/// A line for each language: its code, and the words in the order of `Word`.
priv const CATALOGS: str = "
"""
(ROOT / "src/catalogs.blood").write_text(head + "\n".join(lines) + "\n\"\n")
