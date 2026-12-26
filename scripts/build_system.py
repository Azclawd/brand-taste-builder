#!/usr/bin/env python3
"""Build every token file from one brand.json, so the files cannot disagree.

  build_system.py brand/brand.json [--out DIR]   write the files
  build_system.py brand/brand.json --check       exit 1 if files on disk have drifted

Writes tokens.json (DTCG 2025.10), tokens.css, tailwind-theme.css, components.css,
contrast-report.md and DESIGN.md, plus critique-rubric.md
when rules.json sits beside brand.json. Schema: references/file-formats.md
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import btb_color as C  # noqa: E402

EXT = "io.github.brand-taste-builder"
SHADCN = ["background", "foreground", "card", "card-foreground", "popover", "popover-foreground", "primary",
          "primary-foreground", "secondary", "secondary-foreground", "muted", "muted-foreground", "accent",
          "accent-foreground", "destructive", "border", "input", "ring", "chart-1", "chart-2", "chart-3", "chart-4",
          "chart-5", "sidebar", "sidebar-foreground", "sidebar-primary", "sidebar-primary-foreground",
          "sidebar-accent", "sidebar-accent-foreground", "sidebar-border", "sidebar-ring"]
STATUS = ["success", "warning", "danger", "info"]
# (foreground, background, kind). "text" needs 4.5:1, "ui" needs 3:1. A brand can add pairs, never remove these.
PAIRS = [("foreground", "background", "text"), ("card-foreground", "card", "text"),
         ("popover-foreground", "popover", "text"), ("primary-foreground", "primary", "text"),
         ("secondary-foreground", "secondary", "text"), ("accent-foreground", "accent", "text"),
         ("muted-foreground", "muted", "text"), ("muted-foreground", "background", "text"),
         ("muted-foreground", "card", "text"), ("destructive-foreground", "destructive", "text"),
         ("sidebar-foreground", "sidebar", "text"), ("sidebar-primary-foreground", "sidebar-primary", "text"),
         ("sidebar-accent-foreground", "sidebar-accent", "text"), ("link", "background", "text"), ("link", "card", "text"),
         ("input", "background", "ui"), ("input", "card", "ui"), ("ring", "background", "ui"), ("ring", "card", "ui"),
         ("primary", "background", "ui"), ("sidebar-ring", "sidebar", "ui")] + \
        [(f"{s}-foreground", s, "text") for s in STATUS]
NEED = {"text": 4.5, "ui": 3.0, "large": 3.0, "text-aaa": 7.0}
MODES = ("light", "dark")


def fail(msg):
    raise SystemExit(f"brand.json: {msg}")


def load(path):
    b = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    for k in ("name", "palette", "roles", "type", "space", "radius", "motion"):
        if k not in b:
            fail(f"missing '{k}'")
    for n, c in b["palette"].items():
        if len(c.get("oklch", [])) != 3:
            fail(f"palette.{n} needs oklch [L, C, H]")
        if not C.in_gamut(c["oklch"], 2e-3):
            fail(f"palette.{n} is outside sRGB; try C={C.fit_gamut(c['oklch'])[1]:.3f}")
    need = SHADCN + ["destructive-foreground", "link"] + STATUS + [f"{s}-foreground" for s in STATUS]
    for m in MODES:
        r = b["roles"].get(m) or fail(f"missing roles.{m}")
        miss = [k for k in need if k not in r]
        if miss:
            fail(f"roles.{m} is missing {', '.join(miss)}")
        for k, v in r.items():
            if v not in b["palette"]:
                fail(f"roles.{m}.{k} points at unknown colour '{v}'")
    rules = Path(path).parent / "rules.json"
    b["_rules"] = json.loads(rules.read_text(encoding="utf-8-sig"))["rules"] if rules.exists() else []
    return b


def pairs(b):
    return PAIRS + [tuple(p) for p in b.get("extra_pairs", [])]


def contrast_rows(b):
    rgb = {n: C.oklch_to_rgb8(c["oklch"]) for n, c in b["palette"].items()}
    for m in MODES:
        r = b["roles"][m]
        for fg, bg, kind in pairs(b):
            if fg not in r or bg not in r:
                fail(f"extra_pairs uses unknown role {fg} or {bg}")
            ratio = C.contrast(rgb[r[fg]], rgb[r[bg]])
            yield m, fg, bg, kind, ratio, NEED[kind]


def cvd_rows(b, floor=8.0):
    rgb = {n: C.oklch_to_rgb8(c["oklch"]) for n, c in b["palette"].items()}
    for m in MODES:
        r = b["roles"][m]
        for i, s in enumerate(STATUS):
            for t in STATUS[i + 1:]:
                for k in C.CVD:
                    yield m, s, t, k, C.distance(rgb[r[s]], rgb[r[t]], k), floor


def scale(b):
    """Fluid type: each step is base * ratio^step at both ends, joined by clamp()."""
    s = b["type"]["scale"]
    out = {}
    for name, step in s["steps"].items():
        lo, hi = s["base_min_px"] * s["ratio_min"] ** step, s["base_max_px"] * s["ratio_max"] ** step
        lo = max(lo, s.get("floor_px", 12))
        hi = max(hi, lo)
        slope = (hi - lo) / (s["viewport_max_px"] - s["viewport_min_px"])
        icpt = lo - slope * s["viewport_min_px"]
        css = f"clamp({lo / 16:.4f}rem, {icpt / 16:.4f}rem + {slope * 100:.4f}vw, {hi / 16:.4f}rem)"
        if abs(hi - lo) < 0.01:
            css = f"{lo / 16:.4f}rem"
        out[name] = {"min_px": round(lo, 3), "max_px": round(hi, 3), "css": css, "step": step}
    return out


def css_col(c):
    l, ch, h = c["oklch"]
    return f"oklch({l:g} {ch:g} {h:g})"


def dim(px):
    return {"value": round(px / 16, 4), "unit": "rem"}


def tokens(b):
    sc, t = scale(b), b["type"]
    doc = {"$schema": "https://www.designtokens.org/schemas/2025.10/format.json",
           "$description": f"{b['name']} design tokens. Generated from brand.json; edit that file instead.",
           "color": {"$type": "color", "palette": {}}}
    for n, c in b["palette"].items():
        doc["color"]["palette"][n] = {"$value": {"colorSpace": "oklch", "components": c["oklch"], "alpha": 1,
                                                 "hex": C.rgb8_to_hex(C.oklch_to_rgb8(c["oklch"]))},
                                      "$description": f"{c['name']}. {c['use']}"}
    for m in MODES:
        doc["color"][m] = {k: {"$value": "{color.palette.%s}" % v} for k, v in b["roles"][m].items()}
    doc["color"]["$extensions"] = {EXT: {"contrast": [
        {"mode": m, "foreground": f, "background": g, "kind": k, "ratio": int(r * 100) / 100, "required": n}
        for m, f, g, k, r, n in contrast_rows(b)]}}
    doc["font"] = {"family": {"$type": "fontFamily"}, "weight": {"$type": "fontWeight"}}
    for k, f in t["families"].items():
        doc["font"]["family"][k] = {"$value": [f["family"]] + f["fallback"],
                                    "$description": f"{f['licence']}. {f['why']}"}
    doc["font"]["weight"] = {"$type": "fontWeight", **{k: {"$value": v} for k, v in t["weights"].items()}}
    doc["size"] = {"$type": "dimension"}
    for n, s in sc.items():
        doc["size"][n] = {"min": {"$value": dim(s["min_px"])}, "max": {"$value": dim(s["max_px"])},
                          "$extensions": {EXT: {"fluid": s["css"], "step": s["step"]}}}
    doc["size"]["$extensions"] = {EXT: {k: v for k, v in t["scale"].items() if k != "steps"}}
    doc["typography"] = {"$type": "typography"}
    for n, r in t["roles"].items():
        doc["typography"][n] = {"$value": {
            "fontFamily": "{font.family.%s}" % r["family"], "fontSize": "{size.%s.max}" % r["size"],
            "fontWeight": "{font.weight.%s}" % r["weight"], "letterSpacing": dim(r["tracking_em"] * sc[r["size"]]["max_px"]),
            "lineHeight": r["line_height"]},
            "$extensions": {EXT: {"trackingEm": r["tracking_em"], "measureCh": r.get("measure_ch")}}}
    doc["space"] = {"$type": "dimension", **{k: {"$value": dim(v)} for k, v in b["space"].items()}}
    doc["radius"] = {"$type": "dimension", **{k: {"$value": dim(v)} for k, v in b["radius"].items()}}
    doc["duration"] = {"$type": "duration", **{k: {"$value": {"value": v, "unit": "ms"}} for k, v in b["motion"]["duration_ms"].items()}}
    doc["easing"] = {"$type": "cubicBezier", **{k: {"$value": v} for k, v in b["motion"]["easing"].items()}}
    return doc


def css(b):
    sc, t = scale(b), b["type"]
    q = lambda f: ", ".join([f'"{f["family"]}"'] + [x if x in ("serif", "sans-serif", "monospace", "system-ui") else f'"{x}"' for x in f["fallback"]])
    L = [f"/* {b['name']} tokens. Generated by build_system.py from brand.json. Edit brand.json, then rebuild. */", ":root {",
         "  color-scheme: light;"]
    L += [f"  --brand-{n}: {css_col(c)}; /* {C.rgb8_to_hex(C.oklch_to_rgb8(c['oklch']))} {c['name']} */" for n, c in b["palette"].items()]
    L += [""] + [f"  --{k}: var(--brand-{v});" for k, v in b["roles"]["light"].items()]
    L += ["", f"  --radius: {b['radius']['control'] / 16:g}rem;"]
    L += [f"  --radius-{k}: {v / 16:g}rem;" for k, v in b["radius"].items()]
    L += [""] + [f"  --font-{k}: {q(f)};" for k, f in t["families"].items()]
    L += [f"  --size-{n}: {s['css']};" for n, s in sc.items()]
    L += [f"  --leading-{n}: {r['line_height']:g};\n  --tracking-{n}: {r['tracking_em']:g}em;" for n, r in t["roles"].items()]
    L += [""] + [f"  --space-{k}: {v / 16:g}rem;" for k, v in b["space"].items()]
    L += [""] + [f"  --duration-{k}: {v}ms;" for k, v in b["motion"]["duration_ms"].items()]
    L += [f"  --ease-{k}: cubic-bezier({', '.join(f'{x:g}' for x in v)});" for k, v in b["motion"]["easing"].items()]
    L += ["}", "", ".dark {", "  color-scheme: dark;"]
    L += [f"  --{k}: var(--brand-{v});" for k, v in b["roles"]["dark"].items()]
    L += ["}", "", "@media (prefers-reduced-motion: reduce) {", "  :root {"]
    L += [f"    --duration-{k}: 0.01ms;" for k in b["motion"]["duration_ms"]] + ["  }", "}", ""]
    return "\n".join(L)


def tailwind(b):
    extra = [k for k in b["roles"]["light"] if k not in SHADCN]
    L = [f"/* {b['name']}: Tailwind v4 + shadcn/ui mapping. Paste after your tailwind import, and import tokens.css first. */",
         "@custom-variant dark (&:is(.dark *));", "", "@theme inline {"]
    L += [f"  --color-{k}: var(--{k});" for k in SHADCN + extra]
    # A brand radius scale is explicit; shadcn's own multipliers would flatten its hierarchy.
    L += ["", "  --radius-sm: var(--radius-control);", "  --radius-md: var(--radius-control);",
          "  --radius-lg: var(--radius-surface);", "  --radius-xl: var(--radius-surface);"]
    L += [""] + [f"  --font-{'sans' if k == 'body' else k}: var(--font-{k});" for k in b["type"]["families"]]
    L += [f"  --text-{n}: var(--size-{n});" for n in b["type"]["scale"]["steps"]]
    L += [f"  --ease-{k}: var(--ease-{k});" for k in b["motion"]["easing"] if k not in ("in", "out", "in-out")]
    L += ["}", "", "@layer base {", "  * { @apply border-border outline-ring/50; }",
          "  body { @apply bg-background text-foreground font-sans; }", "}", ""]
    return "\n".join(L)


COMPONENTS = """/* {name}: button, link and input states from tokens.css. Works with or without Tailwind. */
.btn {{
  display: inline-flex; align-items: center; justify-content: center; gap: var(--space-2);
  min-height: 2.75rem; /* 44px: above the 24px WCAG 2.2 AA target minimum */
  padding: 0 var(--space-4); border: 2px solid transparent; border-radius: var(--radius-control);
  background: var(--primary); color: var(--primary-foreground);
  font: 600 var(--size-body)/1 var(--font-body); text-decoration: none; cursor: pointer;
  transition: transform var(--duration-fast) var(--ease-standard), box-shadow var(--duration-fast) var(--ease-standard);
}}
.btn:hover {{ box-shadow: inset 0 0 0 2px var(--primary-foreground); }}
.btn:active {{ transform: translateY(1px); }}
.btn:focus-visible, .link:focus-visible, .input:focus-visible {{ outline: 3px solid var(--ring); outline-offset: 2px; }}
.btn[aria-disabled="true"], .btn:disabled {{ background: var(--muted); color: var(--muted-foreground); box-shadow: none; cursor: not-allowed; }}
.btn[aria-busy="true"] {{ cursor: progress; }}
.btn-secondary {{ background: transparent; color: var(--foreground); border-color: var(--input); }}
.btn-secondary:hover {{ box-shadow: none; background: var(--secondary); }}
.btn-destructive {{ background: var(--destructive); color: var(--destructive-foreground); }}
.btn-destructive:hover {{ box-shadow: inset 0 0 0 2px var(--destructive-foreground); }}
.link {{ color: var(--link); text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: .2em; }}
.link:hover {{ text-decoration-thickness: 3px; }}
.input {{
  min-height: 2.75rem; padding: 0 var(--space-3); border: 1.5px solid var(--input); border-radius: var(--radius-control);
  background: var(--card); color: var(--card-foreground); font: 400 var(--size-body)/1.4 var(--font-body);
}}
.input::placeholder {{ color: var(--muted-foreground); opacity: 1; }}
.input[aria-invalid="true"] {{ border-color: var(--danger); border-width: 2px; }}
.input:disabled {{ background: var(--muted); color: var(--muted-foreground); }}
.field-error {{ color: var(--foreground); font-weight: 600; }} /* pair with an icon and words; colour never carries it alone */
"""


def report(b):
    L = [f"# Contrast report: {b['name']}", "", "WCAG 2.2 AA. Ratios are rounded down. `text` needs 4.5:1; `ui` (controls, focus, boundaries) needs 3:1.",
         "", "| Mode | Foreground | Background | Kind | Ratio | Needs | Result |", "|---|---|---|---|---|---|---|"]
    for m, f, g, k, r, n in contrast_rows(b):
        L.append(f"| {m} | {f} | {g} | {k} | {int(r * 100) / 100:.2f} | {n} | {'pass' if r >= n else 'FAIL'} |")
    L += ["", "## Status colours under colour-vision deficiency", "",
          "OKLab distance x100 after simulating full dichromacy. Below 8 the pair is too close. Status still always carries an icon and a word.",
          "", "| Mode | Pair | Protanopia | Deuteranopia | Tritanopia |", "|---|---|---|---|---|"]
    acc = {}
    for m, s, t, k, d, _ in cvd_rows(b):
        acc.setdefault((m, s, t), []).append(d)
    L += [f"| {m} | {s} / {t} | " + " | ".join(f"{d:.1f}" for d in v) + " |" for (m, s, t), v in acc.items()]
    return "\n".join(L) + "\n"


def design_md(b):
    """Same section order as the DESIGN.md style-reference files other design skills read."""
    sc, t = scale(b), b["type"]
    L = [f"# {b['name']} — Style Reference", f"> {b.get('north_star', '')}", "", "**Theme:** light and dark", "", b.get("summary", ""), "",
         "## Tokens — Colors", "", "| Name | Value | Token | Role |", "|------|-------|-------|------|"]
    L += [f"| {c['name']} | `{C.rgb8_to_hex(C.oklch_to_rgb8(c['oklch']))}` | `--brand-{n}` | {c['use']} |" for n, c in b["palette"].items()]
    L += ["", "## Tokens — Typography", ""]
    L += [f"- **{f['family']}** (`--font-{k}`): {f['why']} Licence: {f['licence']}." for k, f in t["families"].items()]
    L += ["", "| Role | Family | Size | Line height | Tracking |", "|------|------|------|------|------|"]
    L += [f"| {n} | {r['family']} | {sc[r['size']]['min_px']:.0f}–{sc[r['size']]['max_px']:.0f}px | {r['line_height']} | {r['tracking_em']}em |" for n, r in t["roles"].items()]
    L += ["", "## Tokens — Spacing & Shapes", "", "- Space: " + ", ".join(f"{k}={v}px" for k, v in b["space"].items()),
          "- Radius: " + ", ".join(f"{k}={v}px" for k, v in b["radius"].items()), "", "## Do's and Don'ts", "", "### Do"]
    L += [f"- {x}" for x in b.get("dos", [])] + ["", "### Don't"] + [f"- {x}" for x in b.get("donts", [])]
    L += ["", "## Agent Prompt Guide", "", b.get("agent_prompt", ""), ""]
    return "\n".join(L)


def rubric(b):
    L = [f"# Critique rubric: {b['name']}", "", "Generated from rules.json. Judge any asset against these questions, with evidence for each answer.", "",
         "## Score", "", "- Must rules weigh 3, should rules weigh 1. Pass 1, partial 0.5, fail 0.",
         "- Not applicable and unverified answers do not count towards the score.", "- A measured failure cannot be overruled.", "",
         "## Verdict", "", "| Verdict | When |", "|---|---|", "| ON BRAND | 85 or more, no must rule failed, none unverified |",
         "| REVISE | A must rule failed or is unverified, or the score is under 85 |", "| REJECT | Under 60, or four or more must rules failed |", ""]
    for area in dict.fromkeys(r["area"] for r in b["_rules"]):
        L += [f"## {area.capitalize()}", ""]
        for r in (r for r in b["_rules"] if r["area"] == area):
            ch = r["check"]
            how = ch["question"] if ch["type"] == "judge" else "Measured by critique_asset.py (" + ch["type"].replace("_", " ") + ")"
            L += [f"### {r['id']} ({r['severity']}): {r['rule']}", "", f"- Why: {r['why']}", f"- Do: {r['do']}", f"- Don't: {r['dont']}",
                  f"- Check: {how}", f"- From: {', '.join(r['trace'])}", ""]
    return "\n".join(L)


def outputs(b):
    extra = {"critique-rubric.md": rubric(b)} if b["_rules"] else {}
    return {**extra, "tokens.json": json.dumps(tokens(b), indent=2, ensure_ascii=False) + "\n", "tokens.css": css(b),
            "tailwind-theme.css": tailwind(b), "components.css": COMPONENTS.format(name=b["name"]),
            "contrast-report.md": report(b), "DESIGN.md": design_md(b)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brand")
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    b, out = load(a.brand), Path(a.out or Path(a.brand).parent)
    drift = []
    for f, text in outputs(b).items():
        p = out / f
        if a.check:
            if not p.exists() or p.read_text(encoding="utf-8-sig") != text:
                drift.append(f)
        else:
            out.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    if a.check:
        print(f"FAIL drifted from brand.json: {', '.join(drift)}" if drift else "PASS token files match brand.json")
        return bool(drift)
    print(f"wrote {', '.join(outputs(b))} to {out}")
    bad = [r for r in contrast_rows(b) if r[4] < r[5]]
    for m, f, g, k, r, n in bad:
        print(f"  contrast FAIL {m} {f} on {g}: {r:.2f}, needs {n}")
    for m, s, t, k, d, fl in cvd_rows(b):
        if d < fl:
            print(f"  status FAIL {m} {s}/{t} under {k}: {d:.1f}, needs {fl}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
