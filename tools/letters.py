#!/usr/bin/env python3
"""Writes src/letters.blood: the outlines of every letter Omacalc can show.

That is a small, closed set: digits, signs, separators, and two words in each language. So the
program needs no font files, and no library to shape or draw text. Characters come from iA Writer
Mono S; words with letters it lacks are shaped here, once, with a font for their script.

    pip install fonttools uharfbuzz
    python3 tools/letters.py [directory of Noto fonts]
"""
import glob, json, os, sys
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTO = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts"
# Numbers, what is on the keys, and what the locales put between digits.
CHARS = "0123456789.,'+-−×÷^e=%±AC…\u00a0"
OTHERS = "\u066b\u066c\u060c\u2e41\u12c8"
# The locale's narrow space: half a space, as Qt's shaper has it for a font without one.
NARROW = 300

def noto(name):
    found = sorted(glob.glob(f"{NOTO}/**/{name}", recursive=True))
    if not found:
        sys.exit(f"{name} is not in {NOTO}")
    return found[0]

class Font:
    def __init__(self, path, number=0):
        self.tt = TTFont(path, fontNumber=number)
        self.upem = self.tt["head"].unitsPerEm
        self.cmap = self.tt.getBestCmap()
        self.glyphs = self.tt.getGlyphSet()
        self.names = self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path), number))

    def has(self, text):
        return all(ord(c) in self.cmap for c in text)

    def outline(self, name):
        """Contours of (x, y, on the curve), in thousandths of the size."""
        pen = DecomposingRecordingPen(self.glyphs)
        if "glyf" in self.tt:
            self.glyphs[name].draw(pen)
        else:
            self.glyphs[name].draw(Cu2QuPen(pen, 1.0 * self.upem / 1000, reverse_direction=True))
        k = 1000 / self.upem
        out, contour = [], []
        for op, args in pen.value:
            if op == "moveTo":
                contour = [(*args[0], 1)]
            elif op == "lineTo":
                contour.append((*args[0], 1))
            elif op == "qCurveTo":
                if args[-1] is None:
                    contour = [(*p, 0) for p in args[:-1]]
                else:
                    contour += [(*p, 0) for p in args[:-1]] + [(*args[-1], 1)]
            elif op in ("closePath", "endPath"):
                if len(contour) > 1 and contour[0] == contour[-1]:
                    contour.pop()
                out.append([(round(x * k), round(y * k), on) for x, y, on in contour])
                contour = []
            else:
                sys.exit(f"{name}: {op}")
        return out

def number(v):
    """7 bits, or 14 with the highest one set."""
    assert 0 <= v < 1 << 14, v
    return [v] if v < 128 else [128 | v >> 8, v & 255]

def signed(v):
    return v * 2 if v >= 0 else -v * 2 - 1

def packed(contours):
    out = number(len(contours))
    x = y = 0
    for c in contours:
        # Points that lie halfway between two others are implied.
        n = len(c)
        c = [p for i, p in enumerate(c) if not (p[2] and not c[i - 1][2] and not c[(i + 1) % n][2]
             and 2 * p[0] == c[i - 1][0] + c[(i + 1) % n][0] and 2 * p[1] == c[i - 1][1] + c[(i + 1) % n][1])]
        out += number(len(c))
        for px, py, on in c:
            out += number(signed(px - x) * 2 + on) + number(signed(py - y))
            x, y = px, py
    return out

writer = Font(f"{HERE}/fonts/iAWriterMonoS-Regular.ttf")
sets = {}

def font(name, index=0):
    if (name, index) not in sets:
        sets[name, index] = Font(noto(name), index)
    return sets[name, index]

def family(text, code):
    """The font for a word, going by its first letter that is not plain."""
    for name in ["NotoSans-Regular.ttf", "NotoSansArabic-Regular.ttf", "NotoSansHebrew-Regular.ttf", "NotoSansDevanagari-Regular.ttf",
                 "NotoSansBengali-Regular.ttf", "NotoSansTamil-Regular.ttf", "NotoSansThai-Regular.ttf", "NotoSansSinhala-Regular.ttf"]:
        if font(name).has(text):
            return font(name)
    index = {"ja": 0, "ko": 1, "zh-CN": 2, "zh-TW": 3}[code]
    return font("NotoSansCJK-Regular.ttc", index)

glyphs, places = [], {}

def add(f, name):
    key = (id(f), name)
    if key not in places:
        places[key] = len(glyphs)
        glyphs.append(packed(f.outline(name)))
    return places[key]

words, letters = {}, set(CHARS)
for path in sorted(glob.glob(f"{HERE}/i18n/*.json")):
    code = os.path.basename(path)[:-5]
    catalog = json.load(open(path))
    for word in (catalog["Error"], catalog["Calculator"]):
        if writer.has(word):
            letters |= set(word)
        else:
            words[word] = code
letters |= set("ErrorCalculator")

chars = [(ord(c), add(writer, writer.cmap[ord(c)]), round(writer.tt["hmtx"][writer.cmap[ord(c)]][0] * 1000 / writer.upem)) for c in sorted(letters)]
chars.append((0x202f, chars[[c[0] for c in chars].index(0xa0)][1], NARROW))
for c in OTHERS:
    f = next(f for f in map(font, ["NotoSansArabic-Regular.ttf", "NotoSans-Regular.ttf", "NotoSansEthiopic-Regular.ttf"]) if f.has(c))
    name = f.cmap[ord(c)]
    chars.append((ord(c), add(f, name), round(f.tt["hmtx"][name][0] * 1000 / f.upem)))
chars.sort()

shaped = []
for word, code in sorted(words.items()):
    f = family(word, code)
    b = hb.Buffer()
    b.add_str(word)
    b.guess_segment_properties()
    b.language = code
    hb.shape(f.hb, b)
    run, x, k = [], 0, 1000 / f.upem
    for info, pos in zip(b.glyph_infos, b.glyph_positions):
        assert info.codepoint, word
        run.append((add(f, f.names[info.codepoint]), round((x + pos.x_offset) * k), round(pos.y_offset * k)))
        x += pos.x_advance
    shaped.append((word, round(x * k), run))

assert len(glyphs) < 256, len(glyphs)
outlines, starts = [], []
for g in glyphs:
    starts.append(len(outlines))
    outlines += g
starts.append(len(outlines))
table = []
for c, g, w in chars:
    table += [c & 255, c >> 8, g, w & 255, w >> 8]
runs = []
for word, width, run in shaped:
    b = word.encode()
    runs += [len(b), *b, *number(width), len(run)]
    for g, x, y in run:
        runs += [g, *number(signed(x)), *number(signed(y))]

def rows(name, note, kind, data):
    out = f"\n/// {note}\npub const {name}: [{kind}; {len(data)}] = [\n"
    for i in range(0, len(data), 40):
        out += "    " + ", ".join(map(str, data[i:i + 40])) + ",\n"
    return out + "]\n"

with open(f"{HERE}/src/letters.blood", "w") as f:
    f.write("/// The outlines of all letters Omacalc shows. Written by tools/letters.py: iA Writer Mono S, and\n"
            "/// Noto Sans for other scripts, both under the SIL Open Font License (fonts/OFL.txt).\nnamespace omacalc.letters\n")
    f.write(rows("CHARS", "For each character, in order: its number, its glyph, and how wide it is in thousandths.", "u8", table))
    f.write(rows("WORDS", "Words that need shaping: the text, its width, and each glyph with its place.", "u8", runs))
    f.write(rows("STARTS", "Where each glyph's outline begins.", "u16", starts))
    f.write(rows("OUTLINES", "Contours of points, each as the way from the one before; the lowest bit of x is for points on the curve.", "u8", outlines))
print(len(chars), "characters,", len(shaped), "words,", len(glyphs), "glyphs,", len(table) + len(runs) + 2 * len(starts) + len(outlines), "bytes")
