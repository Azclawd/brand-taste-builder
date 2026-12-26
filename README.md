# Brand Taste Builder

**A Claude skill that turns your taste into a brand system, then judges every new asset against it.**

![Same brief, with and without the skill](docs/before-after.png)

Claude can already make you one good-looking page. What it won't do unasked is find out what you like, avoid the idea everyone else will have, leave files a builder can use, or tell you the next page is wrong. This skill does those four things.

- [Install](#install)
- [First run](#first-run)
- [Three prompts to try](#three-prompts-to-try)
- [What you get](#what-you-get)
- [Judging new work](#judging-new-work)
- [How it works](#how-it-works)
- [The example, and why it says HOLD](#the-example-and-why-it-says-hold)
- [Troubleshooting](#troubleshooting)
- [Limits](#limits)

## Install

It takes under a minute. In the Claude app, code execution must be on (step 1). In Claude Code you need Python 3.9 or later, which macOS and most Linux systems have. There are no packages to install.

### Claude app (web, desktop or mobile)

1. In **Settings → Capabilities**, check that **Create and edit files** is on. Some accounts call it **Code execution and file creation**.
2. Open [`dist/brand-taste-builder.zip`](dist/brand-taste-builder.zip) and press the download button. Don't unzip it. If your browser unzips it for you, zip the `brand-taste-builder` folder again.
3. Go to [claude.ai/plugins](https://claude.ai/plugins), or **Plugins** in the sidebar. Press **Add**, then **Upload plugin**, and choose the zip. It takes skills too.
4. Start a new chat and say: `Build me a brand for …`

If your sidebar says **Customize** instead, go to **Customize → Skills → + → Create skill → Upload a skill**. On Team and Enterprise plans, an owner may need to allow uploads. Upload from a computer if you can; Claude's help pages don't cover phones. Steps checked on 26 December 2026 against [Claude's help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### Claude Code

```bash
git clone https://github.com/Azclawd/brand-taste-builder ~/.claude/skills/brand-taste-builder
```

For one project only, clone it into that project instead:

```bash
git clone https://github.com/Azclawd/brand-taste-builder .claude/skills/brand-taste-builder
```

Start a new session so that Claude picks it up.

### Other agents

Point the agent at `SKILL.md`. It is plain markdown that links to the other files as they are needed.

### Check that it works

```bash
cd ~/.claude/skills/brand-taste-builder
python3 tests/run_tests.py
```

You should see `OK` at the end, in about a second.

### Update or remove

```bash
git -C ~/.claude/skills/brand-taste-builder pull   # update
rm -rf ~/.claude/skills/brand-taste-builder        # remove
```

Your brands live in your own projects, in `brand/`, so neither command touches them.

## First run

The first time you use it, the skill starts a short onboarding by itself: four rounds, about six minutes. Say **skip** to any question and it picks a default and marks it as an assumption.

| Round | It asks about |
|---|---|
| 1 | What it is, who uses it and where, what they use today, what you already have |
| 2 | Five forced choices, such as calm or bold. There is no middle option |
| 3 | Three things you love and two you hate. Not only websites: a shop sign or a tool counts |
| 4 | Competitors, surfaces, languages, accessibility, and anything non-negotiable |

Answers are saved in `brand/profile.json`. Later runs load that file and don't ask again. In chats where files don't carry over, keep `profile.json` and `brand.json` and attach them next time, or add them to a project.

If you already have a `DESIGN.md`, a marketing context file or a live site, give it to the skill first. It fills in what it can and asks you to correct it.

## Three prompts to try

```text
Build me a brand for [what you make and who it's for].
```

```text
Here are three things I love and two I can't stand: [links, images or descriptions].
Turn them into rules before you design anything.
```

```text
Is this on brand? [attach a page, screenshot or some copy]
```

## What you get

Everything lands in `brand/`:

| File | For |
|---|---|
| `brand-book.md`, `strategy.md`, `voice-guide.md`, `applications.md` | People |
| `tokens.json` | Design tools. Follows the DTCG 2025.10 format |
| `tokens.css`, `tailwind-theme.css`, `components.css` | Builders. shadcn/ui variables, Tailwind v4 theme, light and dark, button, link and input states |
| `DESIGN.md` | Coding agents and other design skills |
| `critique-rubric.md` | Judging new work |
| `contrast-report.md`, `qa/qa-report.md` | Proof |

To use it in a Tailwind v4 and shadcn/ui project:

```css
@import "tailwindcss";
@import "./tokens.css";
@import "./tailwind-theme.css";
@import "./components.css";
```

Remove shadcn's own `:root`, `.dark` and `@theme inline` colour blocks, or whichever comes last wins.

## Judging new work

Give it an asset and you get a score, a verdict and fixes in order of importance. Colours, fonts, contrast, corners, shadows and banned words are measured. The rest is judged against your rules, with evidence quoted.

| Before: 3/100, REJECT | After: 100/100, ON BRAND |
|---|---|
| ![Rejected promo](examples/moorhand/critique-session/visitor-promo-v1.png) | ![Rebuilt promo](examples/moorhand/critique-session/visitor-promo-v2.png) |

A separate Claude session scored the same rejected promo 4/100. Expect a point or two of difference between runs.

## How it works

1. **Strategy** from your answers. Unknown things stay marked unknown.
2. **Taste rules.** "Clean" isn't a rule. "Corners of 4px or less" is.
3. **The obvious answer** is written down and ruled out.
4. **Three territories** that disagree about the idea, not only the colours. You pick.
5. **Build** from one source file, so nothing can contradict anything else.
6. **Applications:** landing page, app, social post, link preview, email.
7. **Gate:** measured checks, then a hostile judge who hasn't seen the strategy. SHIP or HOLD.

<details>
<summary>Folder structure</summary>

```text
SKILL.md            entry point
references/         guidance, read only when needed
  forge-core/       onboarding, evidence, reference atlas, component stack, QA gate, interop
scripts/            Python, standard library only
examples/moorhand/  a complete fictional brand
tests/              five scenarios, and attempts to cheat the gate
dist/               the packaged skill for the Claude app
```

</details>

<details>
<summary>Run the scripts yourself</summary>

```bash
python3 scripts/contrast_check.py --pair '#ecf6f1' '#104830'
python3 scripts/font_check.py MyFont.ttf                       # licence, digit widths, missing accents
python3 scripts/genericness.py --text "Unlock seamless growth"
python3 scripts/critique_asset.py scan page.html page.png --brand brand
python3 scripts/qa_gate.py run brand
```

</details>

## The example, and why it says HOLD

`examples/moorhand/` is a complete brand for made-up harbour software. **It has not passed its own gate, and it is published that way on purpose.**

![Moorhand landing page](examples/moorhand/applications/landing-hero.png)

Every measured check passes. The blind judge gives it 7/10, which is the pass mark, but says 3 of 13 kinds of company could reuse it. The limit is one in five. All three are direct rivals.

Seven judges looked at it over six rounds of changes. The brand got much better: a stripe that read backwards became a row of moorings, and an ordinary headline became the shorthand the product reads. The last four judges stopped at the same place, so the work stopped too. All seven answers are in [`examples/moorhand/qa/`](examples/moorhand/qa), and the [brand book](examples/moorhand/brand-book.md) says what changed each time.

## Troubleshooting

| Problem | Try |
|---|---|
| Claude doesn't use the skill | Start a new chat or session, then say "use brand-taste-builder" |
| It asks everything again | It can't find `brand/profile.json`. Attach the file, or run it from the same folder |
| `palette.x is outside sRGB` | Use the lower chroma value the message suggests |
| `tokens.css has drifted` | Someone edited a generated file. Change `brand.json` and rebuild |
| `blind pass is stale` | The brand changed after it was judged. Judge it again |
| `python3: command not found` | Install Python from python.org. On Windows, use `python` or `py` instead of `python3`. Without it, the skill still works but marks measured checks "not run" and won't say SHIP |

## Limits

- SHIP means a brand is consistent, accessible and not generic to one independent judge. It doesn't mean customers will like it.
- The judge is another Claude session. For work that matters, use a person as well.
- It doesn't clear names or trade marks, and it writes a logo brief rather than a finished logo.
- It won't invent research, competitors or licences. Expect some entries to say "unknown".
- DTCG has no type for fluid sizes yet, so `tokens.json` stores each one as a minimum and a maximum.

## Contributing

Issues and pull requests are welcome. Run `python3 tests/run_tests.py` first. If you add a check, add a test that tries to cheat it.

## Licence

[MIT](LICENSE). The example uses Bitter and Source Sans 3, both under the SIL Open Font License 1.1, and the font files are not included. Icon paths are from Lucide, under the ISC licence.
