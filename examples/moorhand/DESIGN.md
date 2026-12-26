# Moorhand — Style Reference
> a working hull, out of the water

**Theme:** light and dark

Painted like a boat that earns its living: bottle green above, a counted yellow stripe, red oxide below. The headline is what a harbour master scrawls on the whiteboard. Flat colour, hard edges, ruled lines.

## Tokens — Colors

| Name | Value | Token | Role |
|------|-------|-------|------|
| Sea fog | `#ecf6f1` | `--brand-fog` | Light page ground; text on dark paint |
| Chalk | `#f9fdfb` | `--brand-chalk` | Tables, sheets and inputs on light |
| Mist | `#d7e7e0` | `--brand-mist` | Quiet fills, selected rows, hover |
| Hairline | `#b0c3ba` | `--brand-hairline` | Table rules. Decorative only, below 3:1 |
| Galvanised | `#677d73` | `--brand-galvanised` | Input and control outlines on light |
| Lichen | `#43584e` | `--brand-lichen` | Secondary text on light |
| Bilge ink | `#091d15` | `--brand-ink` | Text on light; text on yellow |
| Topside green | `#104830` | `--brand-enamel` | The lead colour: large painted areas, primary button on light |
| Deep topside | `#082e1e` | `--brand-enamel-deep` | Cards and tables in the dark theme |
| Night quay | `#051810` | `--brand-night` | Page ground in the dark theme |
| Wet slate | `#364e43` | `--brand-slate-green` | Rules in the dark theme |
| Lamp grey | `#a9bdb3` | `--brand-lamp` | Secondary text and outlines in the dark theme |
| Boot-top yellow | `#f4c929` | `--brand-boot` | Stripe segments only: a boat is on that mooring. Never a button, a line or a warning |
| Red oxide | `#8e2c20` | `--brand-oxide` | Below the stripe on painted surfaces |
| Flare red | `#c52c26` | `--brand-flare` | Overdue bills and destructive actions on light |
| Flare red, lit | `#ed7668` | `--brand-flare-light` | Overdue bills on dark |
| Paid green | `#023b1f` | `--brand-paid` | Paid and settled on light |
| Paid green, lit | `#aef0c4` | `--brand-paid-light` | Paid and settled on dark |
| Ensign blue | `#005798` | `--brand-ensign` | Visiting boats, links and focus on light |
| Ensign blue, lit | `#6cb2ec` | `--brand-ensign-light` | Visiting boats and links on dark |
| Lantern amber | `#fab050` | `--brand-lantern` | Bills due soon |

## Tokens — Typography

- **Bitter** (`--font-display`): Thick slab serifs look painted on a transom, and stay readable at 40 metres on a sign. Licence: SIL OFL 1.1.
- **Source Sans 3** (`--font-body`): Its default digits are all one width, measured in the file, so mooring numbers and money line up without a feature flag. Licence: SIL OFL 1.1.

| Role | Family | Size | Line height | Tracking |
|------|------|------|------|------|
| display | display | 42–76px | 0.98 | -0.025em |
| headline | display | 35–57px | 1.05 | -0.02em |
| heading | display | 29–43px | 1.12 | -0.015em |
| title | body | 24–32px | 1.25 | -0.005em |
| lead | body | 20–24px | 1.4 | 0em |
| body | body | 17–18px | 1.5 | 0em |
| figure | body | 17–18px | 1.3 | 0em |
| caption | body | 14–14px | 1.4 | 0.005em |

## Tokens — Spacing & Shapes

- Space: 1=4px, 2=8px, 3=12px, 4=20px, 5=32px, 6=52px, 7=84px, 8=136px
- Radius: control=4px, surface=0px

## Do's and Don'ts

### Do
- Paint large areas in three flat bands: green, yellow stripe, red oxide
- Draw one stripe per row, one segment per mooring, solid when taken and hollow when free
- Set harbour shorthand large, exactly as typed: Kittiwake D2 6n
- Rule tables with hairlines and right-align figures
- Put a word and an icon next to every status colour

### Don't
- Use yellow for a button, a warning, a divider or a highlight
- Make a segment narrower than 20px; fold the row in two or add another stripe
- Add gradients, shadows or corners above 4px
- Use red oxide for errors; errors are flare red
- Set body copy or table data in Bitter

## Agent Prompt Guide

Build for a harbour master standing in rain. Flat topside green, a boot-top stripe showing one row of moorings (solid yellow is taken, hollow is free), red oxide below it. Yellow is never used for anything else; buttons are fog on paint and green on light. Lead with harbour shorthand in Bitter 800, exactly as texted: Kittiwake D2 6n. Source Sans 3 for everything else. Ruled tables, no cards, no shadows, 4px corners on controls, 0 elsewhere.
