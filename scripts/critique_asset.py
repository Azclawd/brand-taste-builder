#!/usr/bin/env python3
"""Critique mode. Measure what can be measured, then score a full judgement.

  critique_asset.py scan asset.html --brand brand/ [--out findings.json]
      Assets: .html .htm .css .svg .txt .md .png. Give a page and its screenshot together for best evidence.
  critique_asset.py score judgement.json --brand brand/ [--out critique.md]
      Every rule needs pass / partial / fail / na / unverified. Measured failures cannot be overruled.

Each scan result is pass, fail or unverified. "unverified" means this file cannot show it.
score exits 0 for ON BRAND and 1 for REVISE or REJECT, so it can block a build. 1 is not a crash.
"""
import argparse
import json
import re
import struct
import sys
import zlib
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import btb_color as C  # noqa: E402

COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b|(?:rgba?|hsla?|oklch)\([^()]*\)")
GENERIC = {"serif", "sans-serif", "monospace", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace", "inherit", "initial", "unset", "cursive"}


class Page(HTMLParser):
    BLOCK = {"p", "h1", "h2", "h3", "h4", "li", "td", "th", "button", "a", "label", "div", "section", "header", "footer", "title", "br", "dt", "dd"}

    def __init__(self):
        super().__init__()
        self.text, self.css, self.mode, self.buf, self.hidden = [], [], None, "", 0

    def flush(self):
        t = " ".join(self.buf.split())
        if t:
            self.text.append(t)
        self.buf = ""

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("style", "script"):
            self.mode = tag
        if tag in self.BLOCK:
            self.flush()
        if d.get("style"):
            self.css.append("x{" + d["style"] + "}")
        for k in ("fill", "stroke", "stop-color"):
            if d.get(k):
                self.css.append(f"x{{color:{d[k]}}}")
        for k in ("alt", "placeholder", "aria-label"):
            if d.get(k):
                self.text.append(d[k])

    def handle_endtag(self, tag):
        if tag == self.mode:
            self.mode = None
        elif tag in self.BLOCK:
            self.flush()
        else:
            self.buf += " "

    def handle_data(self, data):
        if self.mode == "style":
            self.css.append(data)
        elif self.mode is None:
            self.buf += data


def png_colours(path, step=6):
    """Dominant colours of an 8-bit, non-interlaced PNG as (share, rgb), without third-party packages."""
    b = Path(path).read_bytes()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, idat, pal = 8, b"", None
    while pos < len(b):
        n, kind = struct.unpack(">I4s", b[pos:pos + 8])
        data = b[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, lace = struct.unpack(">IIBBBBB", data)
        elif kind == b"PLTE":
            pal = data
        elif kind == b"IDAT":
            idat += data
        pos += 12 + n
    if depth != 8 or lace:
        raise ValueError("only 8-bit non-interlaced PNG is supported")
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw, stride, prev, count = zlib.decompress(idat), w * bpp, bytearray(w * bpp), Counter()
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if f == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif f == 2:
            line = bytearray((x + u) & 255 for x, u in zip(line, prev))
        elif f == 3:
            for i in range(stride):
                line[i] = (line[i] + ((line[i - bpp] if i >= bpp else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(stride):
                a, u, c = (line[i - bpp], prev[i], prev[i - bpp]) if i >= bpp else (0, prev[i], 0)
                p = a + u - c
                pa, pb, pc = abs(p - a), abs(p - u), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else u if pb <= pc else c)) & 255
        if y % step == 0:
            for x in range(0, w, step):
                q = line[x * bpp:x * bpp + bpp]
                rgb = tuple(pal[3 * q[0]:3 * q[0] + 3]) if ctype == 3 else (q[0],) * 3 if ctype in (0, 4) else tuple(q[:3])
                count[rgb] += 1
        prev = line
    total, groups = sum(count.values()), []
    for rgb, n in count.most_common(400):
        for g in groups:
            if C.distance(g[1], rgb) < 4:
                g[0] += n
                break
        else:
            groups.append([n, rgb])
    return [(n / total, rgb) for n, rgb in sorted(groups, reverse=True)]


def snip(s, m, pad=28):
    """Quote whole words around a match."""
    a, b = max(0, m.start() - pad), min(len(s), m.end() + pad)
    a = 0 if a == 0 else s.find(" ", a, m.start()) + 1 or m.start()
    b = len(s) if b == len(s) else max(s.rfind(" ", m.end(), b), m.end())
    return ("..." if a else "") + s[a:b].strip() + ("..." if b < len(s) else "")


def css_vars(css, base):
    v = dict(base)
    for _ in range(4):
        for k, x in re.findall(r"(--[\w-]+)\s*:\s*([^;}]+)", css):
            v[k] = x.strip()
    return v


def subst(val, v, depth=0):
    if depth > 8:
        return val
    return re.sub(r"var\((--[\w-]+)(?:\s*,\s*([^()]*))?\)", lambda m: subst(v.get(m.group(1), m.group(2) or ""), v, depth + 1), val)


def gather(path, brand_dir):
    ext, ev = path.suffix.lower(), {"text": None, "css": None, "png": None, "vars": {}, "own_vars": ""}
    if ext == ".png":
        ev["png"] = png_colours(path)
        return ev
    src = path.read_text(encoding="utf-8", errors="replace")
    if ext in (".txt", ".md"):
        ev["text"] = [s.strip(" #*->|") for s in src.splitlines() if s.strip(" #*->|")]
        return ev
    if ext == ".css":
        ev["css"] = src
    else:
        p = Page()
        p.feed(src)
        p.flush()
        ev["text"], ev["css"] = p.text, "\n".join(p.css)
        for href in re.findall(r'<link[^>]+href="([^":]+\.css)"', src):
            q = (path.parent / href)
            if q.exists():
                if q.name in ("tokens.css", "components.css"):
                    ev["linked_tokens"] = True
                else:
                    ev["css"] += q.read_text(encoding="utf-8-sig")
    tok = brand_dir / "tokens.css"
    base = css_vars(tok.read_text(encoding="utf-8-sig").split(".dark {")[0], {}) if tok.exists() else {}
    ev["vars"] = css_vars(ev["css"], base)
    return ev


def rules_of(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        yield sel.strip(), dict((k.strip().lower(), v.strip()) for k, _, v in (d.partition(":") for d in body.split(";")) if v)


def scan(path, brand_dir):
    brand = json.loads((brand_dir / "brand.json").read_text(encoding="utf-8-sig"))
    rules = json.loads((brand_dir / "rules.json").read_text(encoding="utf-8-sig"))["rules"]
    ev = gather(path, brand_dir)
    v, css = ev["vars"], ev["css"]
    pal = {n: C.oklch_to_rgb8(c["oklch"]) for n, c in brand["palette"].items()}
    decls = [(s, k, subst(x, v)) for s, d in rules_of(css) for k, x in d.items() if not k.startswith("--")] if css is not None else None
    out = []

    def add(r, status, evidence):
        out.append({"id": r["id"], "severity": r["severity"], "status": status, "evidence": evidence})

    for r in rules:
        ch, t = r["check"], r["check"]["type"]
        if t == "judge":
            continue
        txt = ev["text"]
        if t in ("banned_terms", "max_sentence_words", "no_exclamation"):
            if not txt:
                add(r, "unverified", "No readable text in this file. Transcribe the copy, then judge it.")
                continue
            if t == "banned_terms":
                hits = [f"'{m.group()}' in \"{snip(s, m)}\"" for w in ch["terms"] for s in txt
                        if (m := re.search(rf"(?<![\w-]){re.escape(w)}(?:s|es|d|ed|ing|ly)?(?![\w-])", s.replace("’", "'"), re.I))]
            elif t == "no_exclamation":
                hits = [f'"{s[:90]}"' for s in txt if "!" in s]
            else:
                sents = [x for s in txt for x in re.split(r"(?<=[.!?])\s+", s)]
                hits = [f"{len(x.split())} words: \"{x[:90]}\"" for x in sents if len(x.split()) > ch["max"]]
            add(r, "fail" if hits else "pass", (hits[:8] + [f"and {len(hits) - 8} more"] if len(hits) > 8 else hits) or f"{len(txt)} text blocks checked")
        elif t == "palette":
            if ev["png"]:
                off = [f"{C.rgb8_to_hex(c)} covers {s:.0%}" for s, c in ev["png"] if s >= ch.get("min_share", .02) and min(C.distance(c, p) for p in pal.values()) > ch["tolerance"]]
                add(r, "fail" if off else "pass", off[:6] or "every colour over 2% of the picture is in the palette")
            elif decls is not None:
                cols = {m for _, k, x in decls if k != "box-shadow" for m in COLOR.findall(x)}
                off = [c for c in cols if (p := C.parse_css_color(c)) and min(C.distance(p, q) for q in pal.values()) > ch["tolerance"]]
                add(r, "fail" if off else "pass" if cols else "unverified", sorted(off)[:8] or f"{len(cols)} colours, all in palette")
            else:
                add(r, "unverified", "No colour data in a text file.")
        elif decls is None:
            add(r, "unverified", "Needs the page source.")
        elif t == "allowed_fonts":
            def families(k, val):
                if k == "font":  # shorthand: the family list starts after size and optional line height
                    for _ in range(3):
                        val = re.sub(r"[\w-]*\([^()]*\)", "0px", val)
                    m = re.search(r"(?:^|\s)[\d.]+(?:px|r?em|%|vw|pt)(?:\s*/\s*[\d.]+[\w%]*)?\s+(.+)$", val)
                    val = m.group(1) if m else ""
                return val.split(",")[0].strip(" '\"").lower()

            used = {families(k, val) for _, k, val in decls if k in ("font-family", "font")}
            used = {u for u in used if u and u not in GENERIC and "var(" not in u and "inherit" not in u}
            allow = {f["family"].lower() for f in brand["type"]["families"].values()}
            add(r, "fail" if used - allow else "pass" if used else "unverified", sorted(used - allow) or sorted(used) or "no font declared")
        elif t == "max_radius_px":
            hits = []
            for s, k, val in decls:
                if "radius" in k:
                    for n, u in re.findall(r"([\d.]+)(px|rem|%)", val):
                        px = float(n) * (16 if u == "rem" else 1)
                        if (u == "%" and px > 0) or px > ch["max"]:
                            hits.append(f"{s}: {val}")
            add(r, "fail" if hits else "pass", hits[:6] or f"no corner above {ch['max']}px")
        elif t in ("no_gradient", "no_shadow"):
            if t == "no_gradient":
                hits = [f"{s}: {val[:70]}" for s, k, val in decls if "gradient(" in val]
            else:
                hits = [f"{s}: {val[:70]}" for s, k, val in decls if (k == "box-shadow" and val != "none" and "inset" not in val) or "drop-shadow" in val]
            add(r, "fail" if hits else "pass", hits[:6] or "none found")
        elif t == "max_text_transform_upper":
            hits = [s for s, k, val in decls if k == "text-transform" and "uppercase" in val]
            add(r, "fail" if len(hits) > ch["max"] else "pass", hits or "none found")
        elif t == "require_reduced_motion":
            moves = [s for s, k, val in decls if k.startswith(("animation", "transition")) and val not in ("none", "0s")]
            ok = "prefers-reduced-motion" in css or ev.get("linked_tokens")
            add(r, "fail" if moves and not ok else "pass" if moves else "na", moves[:5] or "nothing moves")
        elif t == "min_contrast":
            hits, seen, loose = [], 0, []
            for s, d in rules_of(css):
                fg = C.parse_css_color(subst(d.get("color", ""), v))
                bgv = subst(d.get("background-color", d.get("background", "")), v)
                bg = C.parse_css_color(bgv) if "gradient" not in bgv else None
                if fg and not bg:
                    loose.append(f"{s} {subst(d['color'], v)}")
                if fg and bg:
                    seen += 1
                    ratio = C.contrast(fg, bg)
                    if ratio < ch["ratio"]:
                        hits.append(f"{s}: {ratio:.2f}:1")
            add(r, "fail" if hits else "pass" if seen and not loose else "unverified",
                hits or (["Text colours on an inherited background, check each with contrast_check.py --pair:"] + loose[:8] if loose else f"{seen} pairs measured" if seen else "no text colours set here"))
    judge = [{"id": r["id"], "severity": r["severity"], "question": r["check"]["question"], "status": "", "evidence": "", "fix": ""} for r in rules if r["check"]["type"] == "judge"]
    return {"asset": path.name, "measured": out, "to_judge": judge}


def score(j, brand_dir):
    rules = {r["id"]: r for r in json.loads((brand_dir / "rules.json").read_text(encoding="utf-8-sig"))["rules"]}
    meas = {}
    for m in j.get("measured", []):
        old = meas.get(m["id"])
        rank = {"fail": 3, "pass": 2, "na": 1, "unverified": 0}
        if old is None or rank[m["status"]] > rank[old["status"]]:
            meas[m["id"]] = dict(m)
    rows = {**meas, **{}}
    for x in j.get("to_judge", []):
        rows[x["id"]] = x
    for x in j.get("resolved", []):  # a human or Claude settling an "unverified" measurement
        if meas.get(x["id"], {}).get("status") == "fail":
            raise SystemExit(f"{x['id']}: measured as a failure; fix the asset or change the rule, do not overrule it")
        rows[x["id"]] = {**rows.get(x["id"], {}), **x}
    err = [f"{i}: not judged" for i in rules if i not in rows or rows[i].get("status") not in ("pass", "partial", "fail", "na", "unverified")]
    fixes = {f["id"]: f["fix"] for f in j.get("fixes", [])}
    for i, r in rows.items():
        r["fix"] = r.get("fix") or fixes.get(i, "")
        if i in rules and r.get("status") in ("fail", "partial") and len(r["fix"]) < 12:
            err.append(f"{i}: {r['status']} with no specific fix")
        if i in rules and r.get("status") in ("fail", "partial", "pass") and not r.get("evidence"):
            err.append(f"{i}: no evidence quoted")
    if err:
        raise SystemExit("judgement incomplete:\n  " + "\n  ".join(err))
    got = tot = 0
    for i, r in rows.items():
        w = 3 if rules[i]["severity"] == "must" else 1
        if r["status"] in ("pass", "partial", "fail"):
            tot += w
            got += w * {"pass": 1, "partial": .5, "fail": 0}[r["status"]]
    pct = round(100 * got / tot) if tot else 0
    must = [i for i, r in rows.items() if r["status"] == "fail" and rules[i]["severity"] == "must"]
    unv = [i for i, r in rows.items() if r["status"] == "unverified"]
    unv_must = [i for i in unv if rules[i]["severity"] == "must"]
    if pct < 60 or len(must) >= 4:
        verdict = "REJECT"
    elif must or pct < 85:
        verdict = "REVISE"
    elif unv_must:
        verdict = "REVISE"
    else:
        verdict = "ON BRAND"
    return {"asset": j["asset"], "score": pct, "verdict": verdict, "must_fails": must, "unverified": unv, "rows": rows, "rules": rules, "keep": j.get("keep", []),
            "fix_first": j.get("fix_first", []), "not_in_rules": j.get("not_in_rules", [])}


def markdown(s):
    L = [f"# Critique: {s['asset']}", "", f"**{s['verdict']}, {s['score']}/100.** {len(s['must_fails'])} must-fix rule(s) broken, {len(s['unverified'])} not verifiable from this asset.", ""]
    order = {"fail": 0, "partial": 1, "unverified": 2, "pass": 3, "na": 4}
    todo = [(i, r) for i, r in s["rows"].items() if r["status"] in ("fail", "partial")]
    first = {i: n for n, i in enumerate(s["fix_first"])}
    todo.sort(key=lambda x: (first.get(x[0], 99), s["rules"][x[0]]["severity"] != "must", order[x[1]["status"]]))
    if todo:
        L += ["## Fix, in this order", ""]
        for n, (i, r) in enumerate(todo, 1):
            e = r["evidence"] if isinstance(r["evidence"], str) else "; ".join(r["evidence"])
            L += [f"{n}. **{i}** ({s['rules'][i]['severity']}, {r['status']}): {s['rules'][i]['rule']}", f"   - Seen: {e}", f"   - Fix: {r['fix']}"]
        L.append("")
    if s["keep"]:
        L += ["## Keep", ""] + [f"- {k}" for k in s["keep"]] + [""]
    if s["not_in_rules"]:
        L += ["## Not in your rules, so not scored", ""] + [f"- {k}" for k in s["not_in_rules"]] + [""]
    L += ["## Every rule", "", "| Rule | Severity | Result | Evidence |", "|---|---|---|---|"]
    for i, r in sorted(s["rows"].items(), key=lambda x: (order[x[1]["status"]], x[0])):
        e = r.get("evidence", "")
        e = e if isinstance(e, str) else "; ".join(e)
        L.append(f"| {i} | {s['rules'][i]['severity']} | {r['status']} | {e.replace('|', '/')[:180]} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["scan", "score"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--brand", default="brand")
    ap.add_argument("--out")
    a = ap.parse_args()
    bd = Path(a.brand)
    if a.cmd == "scan":
        res = [scan(Path(f), bd) for f in a.files]
        merged = {"asset": " + ".join(r["asset"] for r in res), "measured": [m for r in res for m in r["measured"]],
                  "resolved": [], "fixes": [], "fix_first": [], "keep": [], "not_in_rules": [], "to_judge": res[0]["to_judge"]}
        text = json.dumps(merged, indent=2, ensure_ascii=False) + "\n"
        code = 0
    else:
        s = score(json.loads(Path(a.files[0]).read_text(encoding="utf-8-sig")), bd)
        text, code = markdown(s), 0 if s["verdict"] == "ON BRAND" else 1
        print(f"{s['verdict']} {s['score']}/100")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        print(text)
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
