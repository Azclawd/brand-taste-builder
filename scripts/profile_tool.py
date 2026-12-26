#!/usr/bin/env python3
"""Onboarding state for brand-taste-builder.

  profile_tool.py status   [--dir brand]   READY / RESUME / ONBOARD, and what is still missing
  profile_tool.py template [--dir brand]   write an empty profile.json (never overwrites)
  profile_tool.py validate [--dir brand]   exit 1 if the profile cannot support a brand system
  profile_tool.py render   [--dir brand]   write profile.md from profile.json
"""
import argparse
import json
import sys
from pathlib import Path

SLIDERS = ["calm_bold", "premium_playful", "technical_human", "traditional_unexpected", "quiet_talkative"]
SLIDER_ENDS = {"calm_bold": ("calm", "bold"), "premium_playful": ("premium", "playful"),
               "technical_human": ("technical", "human"),
               "traditional_unexpected": ("traditional", "unexpected"), "quiet_talkative": ("quiet", "talkative")}
REQUIRED = {
    "product.name": "What is it called?",
    "product.what": "What does it do, in one plain sentence?",
    "product.audience": "Who uses it, and in what situation?",
    "positioning.alternative": "What would they use if you did not exist?",
    "positioning.reason": "Why choose you over that?",
    "surfaces": "Which surfaces do you need?",
    "culture.languages": "Which languages, and any cultural points?",
    "constraints.accessibility": "Any accessibility requirement above WCAG 2.2 AA?",
}
ROUNDS = [("1: what and why", ("product", "positioning", "assets")), ("2: forced choices", ("personality",)),
          ("3: taste", ("taste",)), ("4: limits", ("competitors", "surfaces", "culture", "constraints"))]
EMPTY = {
    "schema": 1,
    "fictional": False,
    "product": {"name": "", "what": "", "audience": "", "stage": ""},
    "positioning": {"alternative": "", "reason": "", "proof": []},
    "competitors": [],
    "personality": {k: None for k in SLIDERS},
    "taste": {"loves": [], "hates": [], "rules": []},
    "assets": {"name": None, "logo": None, "colours": None, "notes": ""},
    "surfaces": [],
    "culture": {"languages": [], "notes": ""},
    "constraints": {"accessibility": "", "non_negotiables": None, "notes": ""},
    "assumptions": [],
    "unknowns": [],
}


def get(d, path):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def problems(p):
    out = []
    for path, q in REQUIRED.items():
        if not get(p, path):
            out.append((path, q))
    pers = p.get("personality") or {}
    for s in SLIDERS:
        v = pers.get(s)
        if not isinstance(v, int) or not 1 <= v <= 5 or v == 3:
            a, b = SLIDER_ENDS[s]
            out.append((f"personality.{s}", f"{a} (1) or {b} (5)? Answer 1, 2, 4 or 5; there is no middle."))
    if get(p, "constraints.non_negotiables") is None:
        out.append(("constraints.non_negotiables", "Anything that must or must never happen? An empty list means asked, and none."))
    comp = p.get("competitors") or []
    if len(comp) < 3:
        out.append(("competitors", "Name three. A spreadsheet or a paper habit counts."))
    for i, c in enumerate(comp):
        if not c.get("source"):
            out.append((f"competitors.{i}.source", "Where did the look/sound note come from: a URL, 'user', or 'not observed'?"))
    t = p.get("taste") or {}
    if len(t.get("loves") or []) < 3:
        out.append(("taste.loves", "Three references they love, each with why."))
    if len(t.get("hates") or []) < 2:
        out.append(("taste.hates", "Two references they hate, each with why."))
    ids = set()
    for r in t.get("rules") or []:
        ids.add(r.get("id"))
        if not r.get("from") or not r.get("rule") or not r.get("test"):
            out.append((f"taste.rules.{r.get('id')}", "Each taste rule needs rule, from (which reference) and test."))
    if len(t.get("rules") or []) < 5:
        out.append(("taste.rules", "Extract at least five: type, colour, density, imagery, tone."))
    for k in ("name", "logo", "colours"):
        if get(p, f"assets.{k}") not in ("keep", "evolve", "replace", "none"):
            out.append((f"assets.{k}", "keep, evolve, replace or none"))
    return out


def load(d):
    f = Path(d) / "profile.json"
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else None


def render(p):
    L = [f"# Brand profile: {get(p, 'product.name')}", ""]
    if p.get("fictional"):
        L += ["> Fictional brand. Every name, person, place, price and figure is invented.", ""]
    L += [f"- **What it is:** {get(p, 'product.what')}", f"- **Who it is for:** {get(p, 'product.audience')}",
          f"- **Instead of:** {get(p, 'positioning.alternative')}", f"- **Because:** {get(p, 'positioning.reason')}",
          f"- **Surfaces:** {', '.join(p['surfaces'])}", "", "## Personality", ""]
    for s in SLIDERS:
        a, b = SLIDER_ENDS[s]
        v = p["personality"][s]
        L.append(f"- {a} / {b}: {v} of 5 ({'strongly ' if v in (1, 5) else 'leans '}{a if v < 3 else b})")
    L += ["", "## Competitors", "", "| Alternative | Looks | Sounds | Source |", "|---|---|---|---|"]
    L += [f"| {c['name']} | {c.get('looks', '')} | {c.get('sounds', '')} | {c.get('source', '')} |" for c in p["competitors"]]
    L += ["", "## Taste", ""]
    for k, label in (("loves", "Loves"), ("hates", "Hates")):
        L += [f"**{label}**", ""] + [f"- `{r['id']}` {r['ref']}: {r['why']}" for r in p["taste"][k]] + [""]
    L += ["## Taste rules", "", "| Rule | From | How we test it |", "|---|---|---|"]
    L += [f"| `{r['id']}` {r['rule']} | {', '.join(r['from'])} | {r['test']} |" for r in p["taste"]["rules"]]
    a = p["assets"]
    L += ["", "## Assets, culture and constraints", "",
          f"- Name: {a['name']}. Logo: {a['logo']}. Colours: {a['colours']}. {a.get('notes', '')}",
          f"- Languages: {', '.join(p['culture']['languages'])}. {p['culture'].get('notes', '')}",
          f"- Accessibility: {p['constraints']['accessibility']}"]
    L += [f"- Non-negotiable: {n}" for n in (p["constraints"].get("non_negotiables") or [])]
    L += ["", "## Assumptions (defaults we chose)", ""] + ([f"- {x}" for x in p.get("assumptions", [])] or ["- None."])
    L += ["", "## Unknowns", ""] + ([f"- {x}" for x in p.get("unknowns", [])] or ["- None recorded."])
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["status", "template", "validate", "render"])
    ap.add_argument("--dir", default="brand")
    a = ap.parse_args()
    d = Path(a.dir)
    try:
        p = load(d)
    except json.JSONDecodeError as e:
        print(f"BROKEN {d}/profile.json is not valid JSON ({e}). Repair it; do not restart onboarding.")
        return 1
    if a.cmd == "template":
        if p is not None:
            print("profile.json already exists; left untouched")
            return 0
        d.mkdir(parents=True, exist_ok=True)
        (d / "profile.json").write_text(json.dumps(EMPTY, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {d}/profile.json")
        return 0
    if p is None:
        print("ONBOARD no profile found. Start references/forge-core/onboarding-engine.md now.")
        return 0 if a.cmd == "status" else 1
    miss = problems(p)
    if a.cmd == "status":
        if not miss:
            print(f"READY {get(p, 'product.name')}: load the profile, ask nothing it already answers.")
        else:
            print(f"RESUME {len(miss)} gap(s). Ask the first round below, then save and run this again:")
            for name, heads in ROUNDS:
                got = [(path, q) for path, q in miss if path.split(".")[0] in heads]
                if got:
                    print(f"  Round {name}")
                    for path, q in got:
                        print(f"    {path}: {q}")
        return 0
    if miss:
        for path, q in miss:
            print(f"FAIL {path}: {q}")
        return 1
    if a.cmd == "render":
        (d / "profile.md").write_text(render(p), encoding="utf-8")
        print(f"wrote {d}/profile.md")
    else:
        print("PASS profile complete")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
