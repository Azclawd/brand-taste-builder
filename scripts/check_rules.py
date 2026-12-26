#!/usr/bin/env python3
"""Check that rules.json is usable: every rule is specific, exampled, traced and testable.

  check_rules.py brand/     folder holding rules.json and profile.json
"""
import argparse
import json
import re
import sys
from pathlib import Path

AREAS = {"voice", "colour", "typography", "logo", "imagery", "layout", "motion", "accessibility", "strategy"}
AUTO = {"banned_terms", "max_sentence_words", "no_exclamation", "allowed_fonts", "palette", "min_contrast",
        "max_radius_px", "no_gradient", "no_shadow", "max_text_transform_upper", "require_reduced_motion", "judge"}
VAGUE = re.compile(r"\b(nice|good-looking|beautiful|on-brand|appropriate(ly)?|modern feel|clean look|engaging|as needed|tasteful)\b", re.I)


def trace_ids(p):
    ids = {r["id"] for k in ("loves", "hates", "rules") for r in p["taste"].get(k, [])}
    ids |= {f"personality.{k}" for k in p["personality"]}
    ids |= {"product.what", "product.audience", "positioning.alternative", "positioning.reason", "competitors",
            "constraints.accessibility", "culture.languages", "surfaces", "assets"}
    return ids | {f"non_negotiable.{i + 1}" for i in range(len(p["constraints"].get("non_negotiables") or []))}


def check(folder):
    f, fails = Path(folder), []
    try:
        rules, prof = (json.loads((f / n).read_text(encoding="utf-8-sig")) for n in ("rules.json", "profile.json"))
    except (OSError, json.JSONDecodeError) as e:
        return 0, [f"cannot read rules or profile: {e}"]
    rules, ok, seen = rules["rules"], trace_ids(prof), set()
    for r in rules:
        i = r.get("id", "?")
        if i in seen:
            fails.append(f"{i}: duplicate id")
        seen.add(i)
        for k in ("rule", "why", "do", "dont"):
            if len(str(r.get(k, "")).strip()) < 8:
                fails.append(f"{i}: '{k}' is missing or too thin")
        if r.get("do", "").strip() == r.get("dont", "").strip():
            fails.append(f"{i}: do and don't are the same")
        if r.get("area") not in AREAS:
            fails.append(f"{i}: unknown area {r.get('area')}")
        if r.get("severity") not in ("must", "should"):
            fails.append(f"{i}: severity must be 'must' or 'should'")
        if (r.get("check") or {}).get("type") not in AUTO:
            fails.append(f"{i}: check.type must be one of {sorted(AUTO)}")
        if (r.get("check") or {}).get("type") == "judge" and len(r["check"].get("question", "")) < 15:
            fails.append(f"{i}: a judged rule needs a yes/no question")
        if not r.get("trace"):
            fails.append(f"{i}: no trace to the profile")
        for t in r.get("trace", []):
            if t not in ok:
                fails.append(f"{i}: trace '{t}' is not in the profile")
        m = VAGUE.search(r.get("rule", ""))
        if m:
            fails.append(f"{i}: '{m.group()}' cannot be tested; say what you would see")
    for a in AREAS - {"strategy"}:
        if not any(r.get("area") == a for r in rules):
            fails.append(f"no {a} rule")
    used = {t for r in rules for t in r.get("trace", [])}
    for t in prof["taste"]["rules"]:
        if t["id"] not in used:
            fails.append(f"taste rule {t['id']} never made it into the system")
    for n in range(len(prof["constraints"].get("non_negotiables") or [])):
        if f"non_negotiable.{n + 1}" not in used:
            fails.append(f"non-negotiable {n + 1} is not enforced by any rule")
    return len(rules), fails


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    n, fails = check(ap.parse_args().folder)
    print("\n".join(f"FAIL {x}" for x in fails) or f"PASS {n} rules: all exampled, traced and testable")
    return bool(fails)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
