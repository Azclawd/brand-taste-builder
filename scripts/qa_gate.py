#!/usr/bin/env python3
"""The QA gate. Runs every check, reads the blind pass and prints SHIP or HOLD.

  qa_gate.py packet brand/    write qa/blind-packet.md: the work with the name and the strategy removed
  qa_gate.py run brand/       run all checks, write qa/qa-report.md; exit 0 only on SHIP
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_system  # noqa: E402
import check_rules  # noqa: E402
import contrast_check  # noqa: E402
import genericness  # noqa: E402
import profile_tool  # noqa: E402
import validate_tokens  # noqa: E402

DOCS = {"brand-book.md": ["Strategy", "Voice", "Colour", "Typography", "Logo", "Imagery", "Layout", "Motion", "Components", "Applications"],
        "voice-guide.md": ["Principles", "Words", "Tone"], "critique-rubric.md": ["Score", "Verdict"], "applications.md": ["Landing", "App header", "Social", "OG", "Email"]}
HOLE = re.compile(r"\b(TODO|TBD|FIXME|lorem ipsum|placeholder text|insert \w+ here|XX+)\b|\[(your|insert)[^\]]*\]", re.I)


def packet(f):
    b, copy = (json.loads((f / n).read_text(encoding="utf-8-sig")) for n in ("brand.json", "copy.json"))
    hide = lambda s: re.sub(re.escape(b["name"]), "[NAME]", s, flags=re.I)
    L = ["# Blind packet", "", "You have not seen this brand's strategy. Judge only what is here, plus any nameless renders supplied with it.", "", "## Copy", ""]
    for app, c in copy["applications"].items():
        L += [f"### {app}", ""] + [f"- {hide(t)}" for t in genericness.words(c)] + [""]
    L += ["## Look", ""] + [f"- {c['name']} {build_system.C.rgb8_to_hex(build_system.C.oklch_to_rgb8(c['oklch']))}" for c in b["palette"].values()]
    L += [f"- {k} type: {x['family']}" for k, x in b["type"]["families"].items()] + [f"- Graphic device: {hide(b['ownable']['device'])}", ""]
    if b.get("name_note"):  # say what the name does without saying the name
        L += ["## About the withheld name", "", hide(b["name_note"]), ""]
    L += ["## Answer as JSON", "", "```json", json.dumps({
        "evaluator": "who judged, and that they had no other context", "independent": True,
        "guess_product": "what does it sell?", "guess_audience": "to whom?",
        "swap_test": [{"company": "a real category of company, not a rival", "could_use_it": False, "why": ""}],
        "generic_lines": [{"line": "", "why": ""}], "strongest_attack": "", "score_distinct_1_to_10": 0}, indent=2), "```",
        "", "List at least eight kinds of company in swap_test, across different industries, close neighbours included.", ""]
    text = "\n".join(L)
    (f / "qa").mkdir(exist_ok=True)
    (f / "qa" / "blind-packet.md").write_text(text, encoding="utf-8")
    return text


def sha(f):
    raw = (f / "copy.json").read_bytes() + (f / "brand.json").read_bytes()
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()[:12]  # Windows line endings are not a change


def blind(f):
    p = f / "qa" / "blind-pass.json"
    if not p.exists():
        return ["no blind pass yet: run 'packet', give it to a judge with no context, save the answer as qa/blind-pass.json"]
    j, out = json.loads(p.read_text(encoding="utf-8-sig")), []
    if j.get("packet_of") != sha(f):
        out.append(f"blind pass is stale: brand.json or copy.json changed since (set packet_of to {sha(f)} only after re-judging)")
    if j.get("independent") is not True:
        out.append("the judge was not independent, so this is a self-review")
    if j.get("audience_guess_correct") is not True:
        out.append("the judge could not tell who it is for")
    sw = j.get("swap_test", [])
    if len(sw) < 8:
        out.append("swap test needs at least eight companies, neighbours included")
    n = sum(bool(x.get("could_use_it")) for x in sw)
    if sw and n / len(sw) > .2:
        out.append(f"{n} of {len(sw)} companies could use this brand unchanged")
    if j.get("score_distinct_1_to_10", 0) < 7:
        out.append(f"distinctiveness {j.get('score_distinct_1_to_10', 0)}/10, needs 7")
    for g in j.get("generic_lines", []):
        if not g.get("response"):
            out.append(f"generic line not answered: {g.get('line')}")
    return out


def docs(f):
    out = []
    for name, heads in DOCS.items():
        p = f / name
        if not p.exists():
            out.append(f"{name} missing")
            continue
        t = p.read_text(encoding="utf-8-sig")
        hs = " ".join(re.findall(r"^#+ (.+)$", t, re.M)).lower()
        out += [f"{name}: no '{h}' section" for h in heads if h.lower() not in hs]
        m = HOLE.search(t)
        if m:
            out.append(f"{name}: unfinished text '{m.group()}'")
    b = json.loads((f / "brand.json").read_text(encoding="utf-8-sig"))
    for k, x in b["type"]["families"].items():
        if not x.get("licence") or not x.get("licence_evidence"):
            out.append(f"type.{k}: licence or its evidence is not recorded")
    return out


def run(f):
    prof = profile_tool.load(f)
    drift = []
    try:
        b = build_system.load(f / "brand.json")
        drift = [f"{n} has drifted from brand.json" for n, t in build_system.outputs(b).items() if not (f / n).exists() or (f / n).read_text(encoding="utf-8-sig") != t]
    except SystemExit as e:
        drift = [str(e)]
    gen, warn = genericness.check(f)
    try:
        con = contrast_check.check(json.loads((f / "tokens.json").read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, KeyError) as e:
        con = (0, [f"tokens.json: {e}"])
    checks = [("Profile complete", [f"{a}: {q}" for a, q in profile_tool.problems(prof)] if prof else ["no profile.json"]),
              ("Files match the source", drift), ("Token structure, shadcn roles, type scale", validate_tokens.check(f)[1]),
              ("Contrast and colour vision", con[1]), ("Rules exampled, traced, testable", check_rules.check(f)[1]),
              ("Not generic (measured)", gen), ("Documents finished, licences recorded", docs(f) if not drift else ["skipped until files match"]),
              ("Blind pass", blind(f))]
    ship = not any(x for _, x in checks)
    L = [f"# QA report: {prof['product']['name'] if prof else f.name}", "", f"**Verdict: {'SHIP' if ship else 'HOLD'}**", "",
         "| Check | Result |", "|---|---|"]
    L += [f"| {n} | {'pass' if not x else f'{len(x)} problem(s)'} |" for n, x in checks]
    for n, x in checks:
        if x:
            L += ["", f"## {n}", ""] + [f"- {i}" for i in x]
    if warn:
        L += ["", "## Defended choices", ""] + [f"- {w}" for w in warn]
    bp = f / "qa" / "blind-pass.json"
    if bp.exists():
        j = json.loads(bp.read_text(encoding="utf-8-sig"))
        near = [x["company"] for x in j.get("swap_test", []) if x.get("could_use_it")]
        L += ["", "## Blind judgement", "", f"- Held {len(list((f / 'qa').glob('blind-pass-*-hold.json')))} time(s) before this one. Distinctiveness now {j.get('score_distinct_1_to_10')}/10.",
              f"- Companies the judge said could reuse it: {', '.join(near) or 'none'}.",
              f"- Strongest remaining attack, in the judge's words: {j.get('strongest_attack', '')}"]
    unk = (prof or {}).get("unknowns", [])
    L += ["", "## Still unknown", "", "SHIP means the system is sound. It does not settle these:", ""] + ([f"- {u}" for u in unk] or ["- Nothing recorded."])
    text = "\n".join(L) + "\n"
    (f / "qa").mkdir(exist_ok=True)
    (f / "qa" / "qa-report.md").write_text(text, encoding="utf-8")
    return ship, text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["packet", "run"])
    ap.add_argument("folder")
    a = ap.parse_args()
    f = Path(a.folder)
    if a.cmd == "packet":
        packet(f)
        print(f"wrote {f}/qa/blind-packet.md; packet_of {sha(f)}")
        return 0
    ship, text = run(f)
    print(text)
    return 0 if ship else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
