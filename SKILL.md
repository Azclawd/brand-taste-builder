---
name: brand-taste-builder
description: Build a complete, usable brand system from the user's own taste (strategy, voice, logo brief, OKLCH palette, type, motion, DTCG tokens, shadcn/ui + Tailwind theme, applications), then judge every later asset against it. Use whenever someone wants a brand, rebrand, visual identity, brand book, brand voice, design tokens, colour palette, font pairing, theme or style guide, says "make it look like us", "is this on brand?", "critique this page/post/screenshot", or shares references they love or hate, even if they never say "brand system". Also use to evolve an existing brand or turn a DESIGN.md or website into a system.
license: MIT
compatibility: Python 3.9+ (standard library only) for the scripts. No network needed; web access improves licence and reference checks.
---

# Brand Taste Builder

Claude can already produce one good-looking page. What it does not do unprompted is ask what this person likes, name and avoid the first idea everyone would have, leave files a builder can use, or say no to the next asset. That is this skill's job, so spend effort there.

In the commands below, replace `$SKILL` with the full path of this folder; it is not a set variable. The brand lives in `brand/` in the user's working folder, unless they name another.

## Start here, every time

```bash
python3 $SKILL/scripts/profile_tool.py status --dir brand
```

| Output | Do this |
|---|---|
| `ONBOARD` | Start `references/forge-core/onboarding-engine.md` now. Do not ask whether they want onboarding |
| `RESUME` | Ask the first round it lists, save, run it again |
| `READY` | Load `brand/profile.json`. Never ask again for anything it answers |
| `BROKEN` | Repair the JSON. Do not restart onboarding |

Then pick the route:

- **Building or evolving a brand:** run the pipeline.
- **An asset to judge** (screenshot, copy, page, URL): go to `references/critique-mode.md`. If there is no brand yet, say so and offer onboarding; judging against your own taste would be a different service.
- **One thing changed** (a colour, a word): edit `brand.json` or `rules.json`, rebuild, rerun the gate.

If scripts cannot run here, follow the same steps by hand, mark every measured check "not run", and never print SHIP.

## Pipeline

Show work at the two points where the user decides (territories, then the finished system). Between them, keep going.

**1. Strategy.** Write `strategy.md`: audience, one positioning sentence, personality, message order, and what this brand must never look or sound like. Every line cites a profile field. Follow `references/forge-core/evidence-discipline.md`: unknown stays unknown.

**2. Taste.** Turn loves and hates into testable rules with `references/taste-calibration.md`. "Clean" is not a rule. "Corners of 4px or less" is.

**3. The obvious answer.** Before inventing anything, write down what a capable designer would produce in five minutes from the product description alone. Record it in `territories.json`. It is often decent, which is why it is dangerous: competitors will arrive at it too. No territory may share more than two of five axes with it.

**4. Three territories.** Use `references/territory-patterns.md` and `references/forge-core/reference-atlas.md`. They must disagree about the idea, not the paint. Recommend one, with reasons from the profile. The user picks or blends.

**5. Build.** Write one source file, `brand.json`, and generate the rest, so files cannot contradict each other:

```bash
python3 $SKILL/scripts/build_system.py brand/brand.json
```

| Part | Read first |
|---|---|
| `brand.json`, `rules.json`, `copy.json` formats | `references/file-formats.md` |
| Colour | `references/colour-systems.md` |
| Type and licences (run `font_check.py` on the files) | `references/type-pairing-evidence.md` |
| Voice guide | `references/voice-patterns.md` |
| Logo brief, imagery, icons, layout, motion | `references/visual-language.md` |
| shadcn/ui, Tailwind, component states | `references/forge-core/component-stack.md` |

Find one **ownable device**: a graphic idea only this brand can justify, ideally one that carries information. A stripe is decoration. A stripe set at how full the harbour is belongs to one company.

**6. Applications.** Landing hero, app header, social post, OG image, email header, built from the generated tokens. See `references/applications.md`. Render them and look at them; fix collisions, awkward line breaks and facts that contradict each other between surfaces.

**7. Gate.** Follow `references/forge-core/qa-gate.md`:

```bash
python3 $SKILL/scripts/qa_gate.py packet brand   # hand this to a judge with no context
python3 $SKILL/scripts/qa_gate.py run brand      # SHIP or HOLD
```

Fix the brand, not the check. If a check is wrong for this brand, say so and record why. Show the verdict as printed, including what is still unknown.

## Deliverables in `brand/`

`profile.md`, `strategy.md`, `territories.json`, `brand-book.md`, `voice-guide.md`, `critique-rubric.md`, `applications.md`, `tokens.json`, `tokens.css`, `tailwind-theme.css`, `components.css`, `contrast-report.md`, `DESIGN.md`, `qa/qa-report.md`.

`DESIGN.md` is the hand-off file: other design skills and coding agents can read it without knowing about this one. See `references/forge-core/interop.md` for what to read in and pass out.

## Standards that hold throughout

- Every rule has a do, a don't, a reason, a trace to the profile and a way to test it. A rule nobody can fail helps nobody.
- Borrow principles and structure from references, never assets, layouts or wording.
- No font, icon or image recommendation without a licence status and where it came from.
- State contrast ratios only when a script measured them.
- Ask before publishing, pushing or buying anything.

A complete example, including a rejected asset, its fix and an honest HOLD, is in `examples/moorhand/`. Read it when unsure how specific to be. Do not reuse its palette, fonts or device.
