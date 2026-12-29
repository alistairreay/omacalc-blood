#!/usr/bin/env python3
"""Writes src/separators.blood: how each locale writes numbers, as Qt's QLocale has it.

It asks tools/locales.cpp, a small Qt program, about every language, script and territory code
there can be, and keeps what differs from the ordinary. Run it with the way to start that program:

    c++ -std=c++20 -fPIC tools/locales.cpp -o /tmp/locales \
        $(pkg-config --cflags --libs Qt6Core) -I<Qt's private headers>
    tools/separators.py /tmp/locales
"""
import collections, pathlib, string, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent


def ask(names):
    out = subprocess.run(sys.argv[1:], input="\n".join(names) + "\n", capture_output=True, text=True, check=True).stdout
    rows = [line.split("\t") for line in out.splitlines()]
    assert [r[0] for r in rows] == names
    return {r[0]: (r[1], tuple(r[2:])) for r in rows}


low, up = string.ascii_lowercase, string.ascii_uppercase
langs = {c: v for c, v in ask([a + b for a in low for b in low] + [a + b + c for a in low for b in low for c in low]).items() if v[0] != "C/"}
territories = ask([f"{c}_{a}{b}" for c in langs for a in up for b in up])
scripts = [line.strip() for line in open(HERE / "scripts.txt") if line.strip()]
written = ask([f"{c}_{s}" for c in langs for s in scripts])

# How the C locale and English write numbers, for the parser it is the same.
usual = {(".", ",", "-", "+", e, "0", "1,3,3", "0") for e in "eE"}
rows = collections.defaultdict(list)
for code, (_, how) in langs.items():
    if how not in usual:
        rows[how].append(code)
for source in (territories, written):
    for name, (_, how) in source.items():
        plain = langs[name.split("_")[0]][1]
        if how != plain and not (how in usual and plain in usual):
            rows[next(iter(sorted(usual))) if how in usual else how].append(name.replace("_", ""))


def text(s):
    return "".join(c if 32 <= ord(c) < 127 and c not in '"\\$' else "\\u{%x}" % ord(c) for c in s)


out = ["/// How the locales of the world write numbers. Written by tools/separators.py from Qt's data.", "namespace omacalc.locale", "",
       "/// A line for each way: decimal point, group separator, minus, plus, exponent, zero, the sizes of",
       "/// the groups, whether the script is Cyrillic, and the languages, with the script or territory",
       "/// where only that one differs. Who is not here writes like English.", "priv const WAYS: str = \""]
lines = []
for how, codes in sorted(rows.items(), key=lambda r: -len(r[1])):
    fields = [*how[:6], how[6].replace(",", ""), how[7], " " + " ".join(codes) + " "]
    lines.append("\\t".join(text(f) for f in fields))
print(len(lines), "ways,", sum(map(len, rows.values())), "codes", file=sys.stderr)
pathlib.Path(HERE.parent / "src/separators.blood").write_text("\n".join(out) + "\n" + "\n".join(lines) + "\n\"\n")
