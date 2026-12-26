#!/usr/bin/env python3
"""Read licence and figure facts out of a .ttf/.otf file. Python stdlib only.

  font_check.py Font.ttf [More.ttf ...] [--json]

Reports the licence text embedded in the font, whether default digits share one
width (tables line up without a feature flag) and which Latin letters are missing.
An embedded licence is evidence, not legal advice: confirm at the foundry page.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

LATIN_EXT = "ÀÁÂÄÅÆÇÈÉÊËÍÎÏÑÓÔÖØÙÚÛÜÝßŒœŁłŠšŽžČčĞğİıŞşŐőŰűŴŵŶŷ€£"


def tables(b):
    n = struct.unpack(">H", b[4:6])[0]
    return {b[12 + 16 * i:16 + 16 * i].decode("latin1"): struct.unpack(">II", b[20 + 16 * i:28 + 16 * i]) for i in range(n)}


def names(b, t):
    off, _ = t["name"]
    _, count, so = struct.unpack(">HHH", b[off:off + 6])
    out = {}
    for i in range(count):
        pid, _, lang, nid, ln, o = struct.unpack(">6H", b[off + 6 + 12 * i:off + 18 + 12 * i])
        raw = b[off + so + o:off + so + o + ln]
        s = raw.decode("utf-16-be" if pid in (0, 3) else "mac_roman", "replace")
        if nid not in out or lang == 0x409:
            out[nid] = s
    return out


def cmap(b, t):
    off, _ = t["cmap"]
    n = struct.unpack(">H", b[off + 2:off + 4])[0]
    subs = [struct.unpack(">HHI", b[off + 4 + 8 * i:off + 12 + 8 * i]) for i in range(n)]
    for _, _, so in subs:
        p = off + so
        if struct.unpack(">H", b[p:p + 2])[0] != 4:
            continue
        sc = struct.unpack(">H", b[p + 6:p + 8])[0] // 2
        rd = lambda q: struct.unpack(f">{sc}H", b[q:q + 2 * sc])
        ends, starts = rd(p + 14), rd(p + 16 + 2 * sc)
        deltas, ro_at = rd(p + 16 + 4 * sc), p + 16 + 6 * sc
        ros = rd(ro_at)

        def look(ch):
            for i in range(sc):
                if starts[i] <= ch <= ends[i]:
                    if ros[i] == 0:
                        return (ch + deltas[i]) & 0xFFFF
                    q = ro_at + 2 * i + ros[i] + 2 * (ch - starts[i])
                    g = struct.unpack(">H", b[q:q + 2])[0]
                    return (g + deltas[i]) & 0xFFFF if g else 0
            return 0
        return look
    raise ValueError("no format 4 cmap")


def inspect(path):
    b = Path(path).read_bytes()
    if b[:4] not in (b"\0\1\0\0", b"OTTO", b"true"):
        raise ValueError("not a .ttf/.otf file (unpack woff2 or .ttc first)")
    t, nm = tables(b), None
    nm, look = names(b, t), cmap(b, t)
    nh = struct.unpack(">H", b[t["hhea"][0] + 34:t["hhea"][0] + 36])[0]
    adv = lambda g: struct.unpack(">H", b[t["hmtx"][0] + 4 * min(g, nh - 1):][:2])[0]
    widths = [adv(look(ord(d))) for d in "0123456789"]
    lic = " ".join(nm.get(i, "") for i in (0, 13, 14))
    low = lic.lower()
    if "open font license" in low or "/ofl" in low or "openfontlicense" in low:
        status = "OFL-1.1 (embedded)"
    elif "apache" in low:
        status = "Apache-2.0 (embedded)"
    else:
        status = "UNVERIFIED: no open licence embedded, find the vendor licence"
    return {"file": Path(path).name, "family": nm.get(16) or nm.get(1, "?"), "licence": status,
            "licence_text": nm.get(13, "").strip()[:220], "licence_url": nm.get(14, ""),
            "digits_tabular_by_default": len(set(widths)) == 1,
            "missing_latin": "".join(c for c in LATIN_EXT if not look(ord(c)))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fonts", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res, bad = [], 0
    for f in a.fonts:
        try:
            res.append(inspect(f))
        except (ValueError, KeyError, struct.error, OSError) as e:
            bad = 1
            res.append({"file": Path(f).name, "error": str(e)})
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        for r in res:
            print("\n".join(f"{k}: {v}" for k, v in r.items()), end="\n\n")
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
