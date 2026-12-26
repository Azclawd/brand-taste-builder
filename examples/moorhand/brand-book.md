# Moorhand brand book

> Fictional brand, built end to end with brand-taste-builder. Harbours, boats, prices and people are invented.

**A working hull, out of the water.** Moorhand is painted like a boat that earns its living: bottle green above, a counted yellow stripe, red oxide below. Its headline is what a harbour master scrawls on the whiteboard.

![Landing hero](applications/landing-hero.png)

## Strategy

For small harbours still running on a whiteboard, a diary and a spreadsheet, Moorhand reads the shorthand staff already write and turns it into the booking, the mooring plan and the bill. Full version: `strategy.md`.

**How we got here.** The obvious answer was a sea chart: pale water, sand, a red buoy. An unassisted run produced exactly that, and it was good. It is also where every rival would land. Three territories were kept away from it:

| Territory | Idea | Cost |
|---|---|---|
| **Working hull** (chosen) | Painted, not designed. The stripe counts the moorings | Heavy in small spaces |
| Duty log | Every screen is a timed logbook entry | Best app, weakest poster |
| Slip crew | Named harbour staff, photographed at work | Needs real people; faking them would be a lie |

Working hull won on `love.1` and the bold slider at 4. It borrows ruled tables from Duty log because `love.2` asked for them.

## moorhand

`Kittiwake D2 6n`: boat, mooring, nights. The shorthand is called **moorhand**, and the product is named after it. Staff text it from the quay, because that is where they are, with wet hands and one bar of signal. On the quay the product is only a phone number. The shorthand is the headline and the main control. A rival could copy the paint in a day. It cannot say "This is moorhand".

- **Do:** set it large in Bitter 800, exactly as texted, with a plain explanation close by.
- **Don't:** tidy it, label its parts or put a normal headline above it.

**What the line leaves out.** Length and payer are asked once, by text, on a boat's first visit, then remembered. The day is added only when it isn't today: Curlew Too D2 2n Sun.

The shorthand is invented for this example. So are the text-message entry and the prices. Before using the idea for real, find out what harbours actually write, and test it on a quay with bad signal.

## The boot-top

A boat has one colour above the waterline, one below, and a painted stripe between. Moorhand's stripe is **one row of moorings**, with a segment for each, in order. Solid means a boat is on it. Hollow means it is free.

- **Do:** row D, 18 of 24 taken: eighteen solid, six hollow, with the number in words nearby.
- **Do:** give a bigger harbour more stripes, one per row.
- **Do:** fold the row in two when a segment would be narrower than 20px.
- **Don't:** use yellow for anything else: no buttons, rules, warnings or highlights.
- **Don't:** draw a number of segments that matches nothing.

## Status: HOLD

**This example has not passed its own gate.** Every measured check passes. The blind judge gives it 7/10, which is the pass mark, but says 3 of 13 kinds of company could reuse it, and the limit is one in five. The three are direct rivals: marina software, yacht-club mooring software and a harbour's own text service.

Four judges in a row landed there. More rounds would have been looking for a lenient judge, so the work stopped and the verdict stands. Open points from the last judge: "6n" is never spelled out as six nights, and "one text" is really two for a new boat.

## What the gate changed

Seven judges, six rounds of changes. The answers are in `qa/`.

| Version | Held because | Change |
|---|---|---|
| 1 | 6/10. The stripe was a plain line that dropped as the harbour filled, so 75% full looked nearly empty | One segment per mooring |
| 2 | 6/10. The copy never said why to choose Moorhand | Lead with the single entry |
| 3 | 7/10, but 3 of 10 companies could reuse it. The stripe also broke above 60 moorings, and yellow meant two things | The shorthand became the headline, a stripe became one row, and yellow became boats only |
| 4 | 7/10, but 3 of 12 could reuse it. The line also skipped who pays and which day | The shorthand took the product's name, returning boats are remembered, and a day can be added |
| 5 | 7/10, but 3 of 12 could reuse it, all direct rivals. Length never changed the price, and the stripe shrank to slivers in the app | moorhand became a text message, price follows length, and the stripe folds instead of shrinking |
| 6 | 7/10, but 3 of 13 could reuse it. The site said a text books the boat, while the app waited for a button | A text now books and bills by itself, a new boat gets one question, and the claim became "just a phone number" |
| 7 | 7/10, 3 of 13 could reuse it | None. This is the version you see |

## Voice

A deputy harbour master at half past six in the morning. Fact before feeling, short over complete, harbour words over software words, dry over cheerful. Full version: `voice-guide.md`.

- **Do:** D2 is free from noon on Sunday.
- **Don't:** Great news about your availability!

## Colour

| Paint | Hex | Job |
|---|---|---|
| Topside green | `#104830` | Large painted areas; primary button on light |
| Boot-top yellow | `#f4c929` | A taken mooring, and nothing else |
| Red oxide | `#8e2c20` | Below the stripe, nowhere else |
| Sea fog | `#ecf6f1` | Page; text and buttons on paint |
| Bilge ink | `#091d15` | Text |

Flare red means overdue. Lantern amber means due soon. Ensign blue means a visiting boat or a link. Paid green means settled. Each always has a word and an icon. All 66 text and control pairs pass WCAG 2.2 AA in both themes, and status colours stay apart under three simulated types of colour blindness: `contrast-report.md`.

- **Do:** fog on topside, 9.54:1.
- **Don't:** white on boot-top, 1.58:1, or any text on it at all.
- **Don't:** use red oxide for errors, or flare red as paint.

## Typography

| Role | Face | Size | Notes |
|---|---|---|---|
| Display, headline, heading | Bitter 800 | 29px and up | Tracking tightens as it grows |
| Title, lead, body, table, button | Source Sans 3, 400 and 600 | 14px to 32px | Line height 1.5 for body, measure up to 68 characters |

**Why this pair.** Thick slabs look painted on a transom. Source Sans 3 stays out of the way, and its digits are all one width, measured in the font file, so amounts line up. **Seen in use:** Source Sans 3 is Stanford's main sans-serif (identity.stanford.edu), and wplook.com lists it (as Source Sans Pro) among popular partners for Bitter. No sighting of this exact pair on Typewolf or Fonts In Use was found, so the pairing rests on the reasoning.

**Licence.** Both files carry the SIL Open Font License 1.1, read with `font_check.py` on 26 December 2026. Confirm at the foundry repositories before launch.

- **Do:** Bitter 800 for a headline of 28px or more.
- **Don't:** Bitter in a table, a button or a paragraph.

## Logo

This is a direction brief. The wordmark in the examples is Bitter 800 set as type, an interim, not a finished logo.

- **Job.** Smallest: a 16px browser tab. Largest: a painted sign on a quay wall, one colour, read from a boat.
- **Idea.** The name painted on the side of a working boat.
- **Construction.** Start from Bitter 800, tracking -0.02em. Redraw the joins of the two o's and the r so they hold when cut in vinyl. Serifs stay square. Baseline is always level.
- **Compact mark.** A square of topside with a fog M, above a fixed boot-top of three segments: two solid, one hollow. This is the one place where the stripe does not report live data.
- **Clearspace.** The height of the M on all sides.
- **Minimum sizes.** Wordmark 88px or 24mm wide. Compact mark 24px or 8mm. At 16px, drop the stripe and use the M alone.
- **Variants.** Fog on topside (primary), ink on fog, one-colour black, one-colour reversed, compact, favicon.
- **Misuse.** Yellow lettering. An anchor, wheel or wave added or swapped for a letter. Tilting. Outlines. Placing on a photograph. Placing across the stripe. Rope borders.
- **Reject if** it resembles an existing marine brand. No clearance search has been done.

## Imagery

**Photographs.** Side-on, close, overcast. Hulls, cleats, chain, wet concrete, hands at work. Flat light, no filters. If there is no real photograph, use the hull and a table.

**Icons.** Lucide outlines, 24px grid, 2px stroke, always beside a word.

- **Do:** a doubled line on a wet cleat.
- **Don't:** sunsets, champagne, drone shots, posed crew.
- **Never generate:** people presented as customers, a named real harbour, or screens the product does not have.

## Layout

- Spacing jumps: 4, 8, 12, 20, 32, 52, 84, 136.
- Left-aligned. Amounts are right-aligned. Nothing is centred.
- Records are ruled tables with 58px rows on screen, 44px at least.
- Corners: 4px on controls, square on surfaces. No shadows.
- **Do:** a chalk table sitting straight on the paint.
- **Don't:** a grid of cards.

## Motion

| Moves | Why | How |
|---|---|---|
| A stripe segment | That mooring was taken or freed | Fills or empties over 480ms, settle easing |
| A pressed button | Confirms the press | 1px, 120ms |
| A row that opens | Shows where it came from | 220ms, standard |

Nothing else moves by itself. Under `prefers-reduced-motion` all durations drop to zero.

- **Do:** fill the segment when a boat is added.
- **Don't:** fade sections up on scroll.

## Components

`tokens.css` sets every shadcn/ui variable for light and dark. `tailwind-theme.css` maps them for Tailwind v4. `components.css` has button, link and input states.

```css
@import "tailwindcss";
@import "./tokens.css";
@import "./tailwind-theme.css";
@import "./components.css";
```

`accent` is deliberately quiet, since shadcn/ui uses it for hover. The yellow is `signal`, and only the stripe may use it.

## Applications

Landing hero, app header, social post, OG image and email header, with specs and copy: `applications.md`.

## Judging new work

`critique-rubric.md` has all 24 rules. `critique-session/` shows a promo rejected at 3/100, then rebuilt and passed.
