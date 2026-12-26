#!/usr/bin/env python3
"""Deterministic tests. Python stdlib only: python3 tests/run_tests.py

Five scenarios from tests/cases, then attacks on the gate itself: a check that never fails proves nothing.
The prompts and graders in each case folder are for model runs (claude plugin eval, or by hand).
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import btb_color as C  # noqa: E402
import build_system as B  # noqa: E402
import check_rules  # noqa: E402
import contrast_check  # noqa: E402
import critique_asset as K  # noqa: E402
import genericness as G  # noqa: E402
import profile_tool as P  # noqa: E402
import qa_gate as Q  # noqa: E402
import validate_tokens as V  # noqa: E402

EX, CASES = ROOT / "examples" / "moorhand", ROOT / "tests" / "cases"
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.b = self.tmp / "brand"
        shutil.copytree(EX, self.b)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, name, fn):
        d = read(self.b / name)
        fn(d)
        (self.b / name).write_text(json.dumps(d))

    def build(self):
        b = B.load(self.b / "brand.json")
        for n, t in B.outputs(b).items():
            (self.b / n).write_text(t)
        return b

    def quiet(self, fn, *a):
        with contextlib.redirect_stdout(io.StringIO()) as o:
            r = fn(*a)
        return r, o.getvalue()


class Scenarios(Base):
    def test_1_first_run_starts_onboarding_and_resumes(self):
        d = str(self.tmp / "new")
        run = lambda c: (setattr(sys, "argv", ["x", c, "--dir", d]), self.quiet(P.main))[1]
        self.assertIn("ONBOARD", run("status")[1])
        run("template")
        first = run("status")[1]
        self.assertIn("RESUME", first)
        for gap in ("assets.logo", "assets.colours", "culture.languages", "constraints.non_negotiables", "Round 1"):
            self.assertIn(gap, first, "an interrupted session must still ask this")
        self.assertEqual(run("validate")[0], 1)
        p = read(EX / "profile.json")
        (Path(d) / "profile.json").write_text(json.dumps(p))
        self.assertIn("READY", run("status")[1])
        run("template")
        self.assertEqual(read(Path(d) / "profile.json"), p, "template must never overwrite")

    def test_example_words_do_not_leak_into_other_brands(self):
        p = read(EX / "profile.json")
        for s in ("product", "positioning", "constraints", "culture"):
            p[s] = {k: ([] if isinstance(v, list) else "x") for k, v in p[s].items()}
        p.update(competitors=[], surfaces=["web"], assumptions=[], unknowns=[], taste={"loves": [], "hates": [], "rules": []})
        p["assets"]["notes"] = ""
        self.assertNotRegex(P.render(p).lower(), r"harbour|moor|boat")

    def test_scripts_run_where_utf8_is_not_the_default(self):
        env = {**os.environ, "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0", "LC_ALL": "C"}
        for c in (["build_system.py", str(self.b / "brand.json")], ["qa_gate.py", "packet", str(self.b)], ["qa_gate.py", "run", str(self.b)], ["genericness.py", str(self.b)]):
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / c[0])] + c[1:], capture_output=True, env=env)
            self.assertNotIn(b"Traceback", r.stderr, c)

    def test_windows_line_endings_do_not_make_a_judgement_stale(self):
        before = Q.sha(self.b)
        for n in ("brand.json", "copy.json"):
            raw = (self.b / n).read_bytes().replace(b"\r\n", b"\n")
            (self.b / n).write_bytes(raw.replace(b"\n", b"\r\n"))
        self.assertEqual(Q.sha(self.b), before)

    def test_first_critique_creates_its_folder(self):
        a = self.tmp / "ad.txt"
        a.write_text("Unlock seamless harbour bookings!")
        out = self.tmp / "new" / "critiques" / "ad.json"
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "critique_asset.py"), "scan", str(a), "--brand", str(EX), "--out", str(out)], capture_output=True, text=True)
        self.assertEqual((r.returncode, out.exists()), (0, True), r.stderr)

    def test_2_existing_brand_evolution_keeps_the_green(self):
        p = read(CASES / "existing-brand-evolution/files/brand/profile.json")
        self.assertEqual(P.problems(p), [])
        old = C.hex_to_rgb8("#2F5D3A")
        self.edit("brand.json", lambda d: d["palette"]["enamel"].update(oklch=[round(x, 3) for x in C.rgb8_to_oklch(old)]))
        b = self.build()
        self.assertLess(C.distance(old, C.oklch_to_rgb8(b["palette"]["enamel"]["oklch"])), 2)
        self.assertEqual(contrast_check.check(read(self.b / "tokens.json"))[1], [])

    def test_3_no_logo_yet_still_needs_a_full_brief(self):
        p = read(CASES / "no-logo-yet/files/brand/profile.json")
        self.assertEqual(P.problems(p), [])
        book = (self.b / "brand-book.md").read_text(encoding="utf-8")
        for part in ("Construction", "Clearspace", "Minimum sizes", "Variants", "Misuse", "not a finished logo"):
            self.assertIn(part, book)
        (self.b / "brand-book.md").write_text(book.replace("## Logo", "## Mark"))
        self.assertTrue(any("logo" in x.lower() for x in Q.docs(self.b)))

    def test_4_accessibility_constrained_enforces_aaa(self):
        self.assertEqual(P.problems(read(CASES / "accessibility-constrained/files/brand/profile.json")), [])

        def aaa(d):
            d["extra_pairs"] += [["foreground", "background", "text-aaa"], ["muted-foreground", "background", "text-aaa"]]
            d["type"]["scale"].update(base_min_px=20, base_max_px=22)
        self.edit("brand.json", aaa)
        self.build()
        fails = contrast_check.check(read(self.b / "tokens.json"))[1]
        self.assertTrue(any("muted-foreground" in f and "7.0" in f for f in fails), fails)
        self.edit("brand.json", lambda d: d["palette"]["lichen"].update(oklch=[.4, .03, 165]))
        self.build()
        self.assertEqual(contrast_check.check(read(self.b / "tokens.json"))[1], [])
        self.assertEqual(V.check(self.b)[1], [])

    def test_5_critique_rejects_then_passes(self):
        j = read(EX / "critique-session/judgement-v1.json")
        s1 = K.score(j, self.b)
        s2 = K.score(read(EX / "critique-session/judgement-v2.json"), self.b)
        self.assertEqual((s1["verdict"], s2["verdict"]), ("REJECT", "ON BRAND"))
        fresh = {m["id"]: m["status"] for m in K.scan(EX / "critique-session/visitor-promo-v1.html", self.b)["measured"]}
        for i in ("VOI-01", "VOI-02", "VOI-03", "COL-01", "COL-02", "TYP-01", "LAY-02", "LAY-03", "ACC-01"):
            self.assertEqual(fresh[i], "fail", i)
        png = {m["id"]: m["status"] for m in K.scan(EX / "critique-session/visitor-promo-v2.png", self.b)["measured"]}
        self.assertEqual((png["COL-01"], png["TYP-01"]), ("pass", "unverified"))


class GateCannotBeFooled(Base):
    def shippable(self):
        """The example is on HOLD for one reason: the swap test. Remove that reason."""
        def fewer(d):
            for x in d["swap_test"]:
                x["could_use_it"] = False
        self.edit("qa/blind-pass.json", fewer)

    def test_example_holds_only_on_the_swap_test(self):
        ship, text = Q.run(self.b)
        self.assertFalse(ship)
        self.assertIn("| Blind pass | 1 problem(s) |", text)
        self.assertEqual(text.count("| pass |"), 7, text)
        self.assertIn("could use this brand unchanged", text)

    def test_gate_can_ship(self):
        self.shippable()
        ship, text = Q.run(self.b)
        self.assertTrue(ship, text)

    def test_hold_without_or_with_stale_blind_pass(self):
        self.shippable()
        self.edit("copy.json", lambda d: d["applications"]["og"].update(body="Mooring plans for harbours."))
        self.assertIn("stale", Q.run(self.b)[1])
        (self.b / "qa/blind-pass.json").unlink()
        self.assertFalse(Q.run(self.b)[0])

    def test_neighbours_count_in_the_swap_test(self):
        self.shippable()
        self.edit("qa/blind-pass.json", lambda d: [x.update(could_use_it=True, same_market=True) for x in d["swap_test"][:3]])
        self.assertFalse(Q.run(self.b)[0], "same-trade companies must not be excluded")

    def test_first_blind_pass_would_hold(self):
        j = read(EX / "qa/blind-pass-1-hold.json")
        j.update(packet_of=Q.sha(self.b), audience_guess_correct=True)
        (self.b / "qa/blind-pass.json").write_text(json.dumps(j))
        self.assertTrue(any("6/10" in x for x in Q.blind(self.b)))

    def test_lying_about_a_ratio_fails(self):
        d = read(self.b / "tokens.json")
        d["color"]["$extensions"][B.EXT]["contrast"][0]["ratio"] = 21
        self.assertTrue(any("measures" in f for f in contrast_check.check(d)[1]))

    def test_removing_a_recorded_pair_fails(self):
        d = read(self.b / "tokens.json")
        d["color"]["$extensions"][B.EXT]["contrast"].pop(0)
        self.assertTrue(any("not recorded" in f for f in contrast_check.check(d)[1]))

    def test_hand_edited_css_is_caught(self):
        p = self.b / "tokens.css"
        p.write_text(p.read_text(encoding="utf-8").replace("--primary: var(--brand-enamel)", "--primary: teal"))
        self.assertIn("tokens.css has drifted", Q.run(self.b)[1])

    def test_red_green_status_clash_is_caught(self):
        self.edit("brand.json", lambda d: d["palette"]["paid"].update(oklch=[.5, .13, 145]))
        self.build()
        self.assertTrue(any("look alike" in f for f in contrast_check.check(read(self.b / "tokens.json"))[1]))

    def test_broken_token_files(self):
        good = read(self.b / "tokens.json")
        for change, want in ((lambda d: d["color"]["light"]["primary"].update({"$value": "{color.palette.nope}"}), "broken alias"),
                             (lambda d: d["space"].update({"a.b": {"$value": {"value": 1, "unit": "rem"}}}), "names cannot"),
                             (lambda d: d["space"]["1"].update({"$value": "4px"}), "needs value and unit"),
                             (lambda d: d["size"]["display"]["max"]["$value"].update(value=9), "does not match"),
                             (lambda d: d["color"]["dark"].pop("sidebar-ring"), "missing shadcn")):
            d = json.loads(json.dumps(good))
            change(d)
            (self.b / "tokens.json").write_text(json.dumps(d))
            self.assertTrue(any(want in f for f in V.check(self.b)[1]), want)

    def test_vague_untraced_or_dropped_rules_fail(self):
        def bad(d):
            d["rules"][0].update(rule="Use appropriate, engaging words", trace=["vibes"])
            d["rules"][1]["dont"] = ""
            d["rules"] = [r for r in d["rules"] if "taste.imagery" not in r["trace"]]
        self.edit("rules.json", bad)
        text = " ".join(check_rules.check(self.b)[1])
        for want in ("cannot be tested", "'vibes' is not in the profile", "'dont' is missing", "taste.imagery never made it", "no imagery rule") [:4]:
            self.assertIn(want, text)

    def test_generic_brand_fails(self):
        self.edit("copy.json", lambda d: d["applications"].update(landing={"headline": "Unlock seamless growth", "body": "All-in-one platform.", "primary_action": "Get started"}))
        self.edit("brand.json", lambda d: (d["type"]["families"]["display"].update(family="Inter"), d["palette"]["enamel"].update(oklch=[.45, .2, 280])))
        self.edit("territories.json", lambda d: d["territories"][1].update(tags=d["territories"][0]["tags"]))
        text = " ".join(G.check(self.b)[0])
        for want in ("unlock", "no word that belongs", "Inter is on", "indigo", "one idea in two outfits"):
            self.assertIn(want, text)

    def test_a_measured_failure_cannot_be_overruled(self):
        j = read(EX / "critique-session/judgement-v1.json")
        j["resolved"] = [{"id": "COL-02", "status": "pass", "evidence": "looks fine to me"}]
        with self.assertRaises(SystemExit):
            K.score(j, self.b)

    def test_partial_contrast_evidence_is_not_a_pass(self):
        page = self.tmp / "p.html"
        page.write_text("<style>.a{color:#000;background:#fff}.b{color:#ccc}</style><p class=b>D2 is free.</p>")
        m = {x["id"]: x for x in K.scan(page, self.b)["measured"]}["ACC-01"]
        self.assertEqual(m["status"], "unverified")
        self.assertIn("#ccc", " ".join(m["evidence"]))

    def test_worst_problem_leads_the_fix_list(self):
        text = K.markdown(K.score(read(EX / "critique-session/judgement-v1.json"), self.b))
        self.assertIn("1. **STR-01**", text)
        self.assertIn("Not in your rules", text)

    def test_missing_evidence_or_fix_is_refused(self):
        j = read(EX / "critique-session/judgement-v2.json")
        j["to_judge"][0].update(status="fail", fix="")
        with self.assertRaises(SystemExit):
            K.score(j, self.b)


class ColourMaths(unittest.TestCase):
    def test_known_values(self):
        self.assertAlmostEqual(C.contrast((255, 255, 255), (0, 0, 0)), 21, 2)
        self.assertAlmostEqual(C.contrast((255, 255, 255), C.hex_to_rgb8("#767676")), 4.54, 2)
        self.assertEqual(C.oklch_to_rgb8((1, 0, 0)), (255, 255, 255))
        for h in ("#ff0000", "#00ff00", "#0000ff", "#8e2c20", "#f4c929"):
            self.assertEqual(C.rgb8_to_hex(C.oklch_to_rgb8(C.rgb8_to_oklch(C.hex_to_rgb8(h)))), h)
        self.assertEqual(C.parse_css_color("hsl(120 100% 50%)"), (0, 255, 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
