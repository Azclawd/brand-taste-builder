#!/usr/bin/env python3
"""Attack a brand for sounding or looking like any startup.

  genericness.py brand/                 brand.json, copy.json and territories.json
  genericness.py --text "Your copy"     lint a line of copy

FAIL blocks the gate. WARN needs a written reason in brand.json under "defended".
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import btb_color as C  # noqa: E402

STOCK = ["seamless", "seamlessly", "effortless", "effortlessly", "empower", "empowering", "unlock", "unleash", "supercharge", "elevate",
         "revolutionise", "revolutionize", "revolutionary", "game-changing", "game changer", "cutting-edge", "next-level", "next-gen",
         "next generation", "world-class", "best-in-class", "all-in-one", "one-stop", "streamline", "streamlined", "leverage", "robust",
         "innovative", "transform your", "reimagine", "reimagined", "the future of", "take control of", "say goodbye to",
         "in today's", "fast-paced", "solution", "solutions", "ecosystem", "holistic", "synergy", "frictionless", "delight",
         "turbocharge", "harness the power", "built for the modern", "with ease", "peace of mind", "journey", "tapestry", "ai-powered"]
SHAPES = [(r"\bnot just\b.{3,50}\b(it'?s|but)\b", "'not just X, it's Y' construction"),
          (r"\b(simple|fast|easy|smart|clear)\.\s+\w+\.\s+\w+\.", "three one-word sentences"),
          (r"\bwhere \w+ meets \w+", "'where X meets Y'"), (r"\b\w+, simplified\b", "'X, simplified'"),
          (r"\b\w+ made (easy|simple)\b", "'X made easy'")]
OVERUSED = {"inter", "roboto", "open sans", "poppins", "montserrat", "lato", "space grotesk", "playfair display",
            "dm sans", "geist", "satoshi", "plus jakarta sans", "manrope", "instrument serif", "fraunces"}


def text_hits(text):
    low = text.lower().replace("’", "'")
    out = [f"stock phrase '{w}'" for w in STOCK if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", low)]
    return out + [f"stock shape: {n}" for rx, n in SHAPES if re.search(rx, low)]


def palette_hits(b):
    r, p = b["roles"]["light"], b["palette"]
    pl, pc, ph = p[r["primary"]]["oklch"]
    bl, bc, bh = p[r["background"]]["oklch"]
    al, ac, ah = p[r["accent"]]["oklch"]
    out = []
    if 262 <= ph <= 310 and pc > .13:
        out.append("default indigo/violet primary")
    if bl > .93 and .005 < bc and 60 <= bh <= 105 and any(25 <= h <= 60 and c > .09 for _, c, h in ((pl, pc, ph), (al, ac, ah))):
        out.append("cream ground with a terracotta accent")
    if bl < .2 and ((110 <= ah <= 150 and ac > .18) or (110 <= ph <= 150 and pc > .18)):
        out.append("near-black ground with acid green")
    return out


def words(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from words(v)
    elif isinstance(x, list):
        for v in x:
            yield from words(v)


def check(folder):
    f, fails, warns = Path(folder), [], []
    try:
        b, copy, terr = (json.loads((f / n).read_text(encoding="utf-8-sig")) for n in ("brand.json", "copy.json", "territories.json"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"cannot read: {e}"], []
    defended = b.get("defended", {})
    for app, c in copy["applications"].items():
        t = " ".join(words(c))
        fails += [f"copy.{app}: {h}" for h in text_hits(t)]
        low = t.lower()
        if not any(re.search(rf"\b{re.escape(o.lower())}", low) for o in b["ownable"]["words"]):
            fails.append(f"copy.{app}: no word that belongs to this market; swap the name and any company could use it")
    if len(b["ownable"].get("device", "")) < 30:
        fails.append("ownable.device: describe one graphic idea that only this brand can justify")
    fams = [x["family"] for x in b["type"]["families"].values()]
    if all(x.lower() in OVERUSED for x in fams):
        fails.append(f"type: every family is on the over-used list ({', '.join(fams)})")
    issues = [("font:" + x, f"{x} is on the over-used list") for x in fams if x.lower() in OVERUSED]
    issues += [("palette", h) for h in palette_hits(b)]
    if len(set(b["radius"].values())) < 2:
        issues.append(("radius", "one radius on everything"))
    for key, msg in issues:
        why = defended.get(key, "")
        if len(why) < 30:
            fails.append(f"{msg}: change it or defend it under defended['{key}']")
        else:
            warns.append(f"{msg}, defended: {why}")
    # Territories must disagree, and the recommendation must not be the first idea anyone would have.
    axes = ("concept", "type", "colour", "imagery", "voice")
    ts = terr["territories"]
    if len(ts) != 3:
        fails.append(f"territories: expected 3, found {len(ts)}")
    for t in ts:
        for k in ("references", "trade_off", "voice_sample", "tags"):
            if not t.get(k):
                fails.append(f"territory {t.get('id')}: no {k}")
    pool = [("obvious answer", terr.get("obvious_answer", {}))] + [(t["id"], t) for t in ts]
    for i, (na, a) in enumerate(pool):
        for nb, bb in pool[i + 1:]:
            same = [x for x in axes if a.get("tags", {}).get(x) == bb.get("tags", {}).get(x)]
            if len(same) > 2:
                fails.append(f"territories {na} and {nb} share {', '.join(same)}: one idea in two outfits")
    if not terr.get("obvious_answer", {}).get("description"):
        fails.append("territories: the obvious answer was never named")
    if terr.get("recommended") not in {t["id"] for t in ts}:
        fails.append("territories: no recommendation")
    return fails, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--text")
    a = ap.parse_args()
    if a.text:
        fails, warns = text_hits(a.text), []
    elif a.folder:
        fails, warns = check(a.folder)
    else:
        ap.error("give a brand folder or --text")
    print("\n".join([f"FAIL {x}" for x in fails] + [f"WARN {x}" for x in warns]))
    print(f"{'FAIL' if fails else 'PASS'} genericness: {len(fails)} blocking, {len(warns)} defended")
    return bool(fails)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
