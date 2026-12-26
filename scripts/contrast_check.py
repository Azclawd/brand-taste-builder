#!/usr/bin/env python3
"""Check contrast from a finished tokens.json, or one pair by hand.

  contrast_check.py tokens.json            every required pair, both modes, plus status colours under CVD
  contrast_check.py --pair '#123' '#fff'   one ratio (hex, rgb(), hsl() or oklch())

Recomputes from colour values. It never trusts ratios already recorded in the file.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import btb_color as C  # noqa: E402
from build_system import EXT, MODES, NEED, PAIRS, STATUS  # noqa: E402


def resolve(doc, node, seen=()):
    v = node["$value"] if isinstance(node, dict) else node
    if isinstance(v, str) and v.startswith("{") and v.endswith("}"):
        if v in seen:
            raise ValueError(f"circular alias {v}")
        t = doc
        for k in v[1:-1].split("."):
            if not isinstance(t, dict) or k not in t:
                raise ValueError(f"broken alias {v}")
            t = t[k]
        return resolve(doc, t, seen + (v,))
    return v


def rgb(doc, node):
    v = resolve(doc, node)
    if v["colorSpace"] == "oklch":
        return C.oklch_to_rgb8(v["components"])
    if v["colorSpace"] == "srgb":
        return tuple(round(255 * x) for x in v["components"])
    raise ValueError(f"unsupported colorSpace {v['colorSpace']}")


def check(doc, floor=8.0):
    fails, n = [], 0
    recorded = {(r["mode"], r["foreground"], r["background"], r["kind"]): r["ratio"]
                for r in doc["color"].get("$extensions", {}).get(EXT, {}).get("contrast", [])}
    extra = [(f, g, k) for (_, f, g, k) in recorded if (f, g, k) not in PAIRS]
    for m in MODES:
        roles = doc["color"].get(m)
        if not roles:
            fails.append(f"no color.{m} group")
            continue
        for f, g, k in PAIRS + sorted(set(extra)):
            if f not in roles or g not in roles:
                fails.append(f"{m}: missing role {f if f not in roles else g}")
                continue
            r = C.contrast(rgb(doc, roles[f]), rgb(doc, roles[g]))
            n += 1
            if r < NEED[k]:
                fails.append(f"{m}: {f} on {g} is {r:.2f}:1, needs {NEED[k]}:1")
            rec = recorded.get((m, f, g, k))
            if rec is None:
                fails.append(f"{m}: ratio not recorded for {f} on {g}")
            elif abs(rec - r) > 0.02:
                fails.append(f"{m}: {f} on {g} records {rec} but measures {r:.2f}")
        for i, s in enumerate(STATUS):
            for t in STATUS[i + 1:]:
                if s in roles and t in roles:
                    for kind in C.CVD:
                        d = C.distance(rgb(doc, roles[s]), rgb(doc, roles[t]), kind)
                        n += 1
                        if d < floor:
                            fails.append(f"{m}: {s}/{t} look alike under {kind} ({d:.1f}, needs {floor})")
    return n, fails


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tokens", nargs="?")
    ap.add_argument("--pair", nargs=2)
    a = ap.parse_args()
    if a.pair:
        cols = [C.parse_css_color(x) for x in a.pair]
        if None in cols:
            ap.error("could not read that colour")
        r = C.contrast(*cols)
        print(f"{int(r * 100) / 100:.2f}:1  text {'pass' if r >= 4.5 else 'FAIL'}  large text/ui {'pass' if r >= 3 else 'FAIL'}  AAA {'pass' if r >= 7 else 'no'}")
        return 0
    if not a.tokens:
        ap.error("give a tokens.json or --pair")
    n, fails = check(json.loads(Path(a.tokens).read_text(encoding="utf-8-sig")))
    print("\n".join(f"FAIL {f}" for f in fails) or f"PASS {n} contrast and colour-vision checks")
    return bool(fails)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
