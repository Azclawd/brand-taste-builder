#!/usr/bin/env python3
"""Validate a token folder: DTCG structure, aliases, shadcn coverage and type-scale maths.

  validate_tokens.py brand/     folder holding tokens.json, tokens.css and tailwind-theme.css
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_system import EXT, MODES, SHADCN  # noqa: E402
from contrast_check import resolve  # noqa: E402

TYPES = {"color", "dimension", "fontFamily", "fontWeight", "duration", "cubicBezier", "number", "strokeStyle",
         "border", "transition", "shadow", "gradient", "typography"}
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)


def value_error(t, v):
    if t == "color":
        ok = isinstance(v, dict) and isinstance(v.get("colorSpace"), str) and len(v.get("components", [])) == 3 \
            and all(num(x) or x == "none" for x in v["components"])
        if ok and "hex" in v and not re.fullmatch(r"#[0-9a-fA-F]{6}", v["hex"]):
            return "hex fallback must be 6 digits"
        return None if ok else "needs colorSpace and three components"
    if t in ("dimension", "duration"):
        units = ("px", "rem") if t == "dimension" else ("ms", "s")
        return None if isinstance(v, dict) and num(v.get("value")) and v.get("unit") in units else f"needs value and unit {units}"
    if t == "cubicBezier":
        return None if isinstance(v, list) and len(v) == 4 and all(map(num, v)) and 0 <= v[0] <= 1 and 0 <= v[2] <= 1 else "needs 4 numbers, x in 0..1"
    if t == "fontFamily":
        return None if isinstance(v, str) or (isinstance(v, list) and v and all(isinstance(x, str) for x in v)) else "needs a name or list"
    if t == "fontWeight":
        return None if isinstance(v, str) or (num(v) and 1 <= v <= 1000) else "needs 1..1000 or a named weight"
    if t == "number":
        return None if num(v) else "needs a number"
    if t == "typography":
        miss = {"fontFamily", "fontSize", "fontWeight", "letterSpacing", "lineHeight"} - set(v if isinstance(v, dict) else [])
        return f"missing {sorted(miss)}" if miss else None
    return None


def walk(doc, node, path, typ, fails, count):
    typ = node.get("$type", typ)
    if typ and typ not in TYPES:
        fails.append(f"{path}: unknown $type {typ}")
    if "$value" in node:
        count[0] += 1
        if not typ:
            fails.append(f"{path}: no $type, own or inherited")
            return
        try:
            v = resolve(doc, node)
            if typ == "typography" and isinstance(v, dict):
                for k, x in v.items():
                    if isinstance(x, str) and x.startswith("{"):
                        resolve(doc, x)
            err = value_error(typ, v)
            if err:
                fails.append(f"{path}: {err}")
        except ValueError as e:
            fails.append(f"{path}: {e}")
        return
    for k, v in node.items():
        if k.startswith("$"):
            continue
        if re.search(r"[{}.]", k):
            fails.append(f"{path}.{k}: names cannot contain {{ }} or .")
        if isinstance(v, dict):
            walk(doc, v, f"{path}.{k}".lstrip("."), typ, fails, count)
        else:
            fails.append(f"{path}.{k}: expected a token or group")


def scale_errors(doc):
    out, size = [], doc.get("size", {})
    s = size.get("$extensions", {}).get(EXT)
    if not s:
        return ["size: no scale recorded in $extensions"]
    prev = (0, 0)
    for n, t in sorted(((n, t) for n, t in size.items() if not n.startswith("$")), key=lambda x: x[1]["$extensions"][EXT]["step"]):
        step, fluid = t["$extensions"][EXT]["step"], t["$extensions"][EXT]["fluid"]
        lo, hi = (t[k]["$value"]["value"] * 16 for k in ("min", "max"))
        floor = s.get("floor_px", 12)
        elo = max(s["base_min_px"] * s["ratio_min"] ** step, floor)
        ehi = max(s["base_max_px"] * s["ratio_max"] ** step, elo)
        if abs(lo - elo) > 0.05 or abs(hi - ehi) > 0.05:
            out.append(f"size.{n}: {lo:.1f}-{hi:.1f}px does not match base x ratio^{step} ({elo:.1f}-{ehi:.1f}px)")
        if lo < 12:
            out.append(f"size.{n}: below 12px")
        if hi > 2.5 * lo:
            out.append(f"size.{n}: grows more than 2.5x, which can defeat 200% zoom (WCAG 1.4.4)")
        if step > 0 and (lo <= prev[0] or hi <= prev[1]):
            out.append(f"size.{n}: not larger than the step below")
        prev = (lo, hi)
        m = re.fullmatch(r"clamp\(([\d.]+)rem, (-?[\d.]+)rem \+ ([\d.]+)vw, ([\d.]+)rem\)", fluid)
        if m:
            a, i, v, z = map(float, m.groups())
            for vp, want in ((s["viewport_min_px"], a), (s["viewport_max_px"], z)):
                if abs(i * 16 + v * vp / 100 - want * 16) > 0.1:
                    out.append(f"size.{n}: clamp() misses its target at {vp}px")
            if i <= 0:
                out.append(f"size.{n}: clamp() has no rem part, so zoom will not work")
    if s["base_min_px"] < 16:
        out.append("size: body text below 16px on small screens")
    return out


def check(folder):
    f, count = Path(folder), [0]
    fails = []
    try:
        doc = json.loads((f / "tokens.json").read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as e:
        return 0, [f"tokens.json: {e}"]
    walk(doc, doc, "", None, fails, count)
    fails += scale_errors(doc)
    for n, t in doc.get("typography", {}).items():
        if not n.startswith("$") and isinstance(t.get("$value"), dict):
            lh = t["$value"].get("lineHeight", 0)
            if "body" in n and not 1.4 <= lh <= 1.75:
                fails.append(f"typography.{n}: body line height {lh} is outside 1.4-1.75")
    for m in MODES:
        miss = [k for k in SHADCN if k not in doc.get("color", {}).get(m, {})]
        if miss:
            fails.append(f"color.{m}: missing shadcn roles {', '.join(miss)}")
    cssf, twf = f / "tokens.css", f / "tailwind-theme.css"
    css = cssf.read_text(encoding="utf-8-sig") if cssf.exists() else ""
    tw = twf.read_text(encoding="utf-8-sig") if twf.exists() else ""
    if not css:
        fails.append("tokens.css missing")
    else:
        root, dark = css.split(".dark {")[0], css.split(".dark {")[-1]
        for k in SHADCN + ["radius"]:
            if f"--{k}:" not in root:
                fails.append(f"tokens.css :root lacks --{k}")
            if k != "radius" and f"--{k}:" not in dark:
                fails.append(f"tokens.css .dark lacks --{k}")
        defined = set(re.findall(r"(--[\w-]+)\s*:", css))
        for ref in set(re.findall(r"var\((--[\w-]+)", css + tw)) - defined - set(re.findall(r"(--[\w-]+)\s*:", tw)):
            fails.append(f"var({ref}) is never defined")
        if "prefers-reduced-motion" not in css:
            fails.append("tokens.css has no reduced-motion block")
    for k in SHADCN:
        if f"--color-{k}:" not in tw:
            fails.append(f"tailwind-theme.css lacks --color-{k}")
    return count[0], fails


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    n, fails = check(ap.parse_args().folder)
    print("\n".join(f"FAIL {x}" for x in fails) or f"PASS {n} tokens valid; aliases, shadcn roles and type scale check out")
    return bool(fails)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
