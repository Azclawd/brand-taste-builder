# Type pairing evidence

A pairing needs three things written down: why these faces fit this brand, where the pair or face has been seen working, and what the licence says. "It looks good" is the fourth thing.

## Run this on every font file

```bash
python3 $SKILL/scripts/font_check.py Display.ttf Body.ttf
```

It reads the licence text inside the file, whether default digits share one width, and which accented letters are missing. An embedded licence is evidence. Confirm it on the foundry or repository page, and check separately for commercial fonts.

## Choose roles, then faces

- **Display** carries the territory. It can be odd. It must survive at the largest size on the smallest screen.
- **Body** must disappear. Judge it at 16px on a poor screen.
- **Utility** is numbers, labels and tables. If the body face has even-width digits, you do not need a third family.

Contrast in structure (slab with humanist sans) reads as a decision. Two similar sans-serifs read as a mistake.

## Checked evidence

Checked in December 2026. Licences were read from font files; sightings from the page named. Recheck before relying on them.

| Face | Licence in file | Default digits | Seen in use |
|---|---|---|---|
| Archivo Black | OFL 1.1 | Even width | University of Essex uses it for headings (essex.ac.uk/staff/brand/font) |
| Archivo | OFL 1.1, per the foundry's Google Fonts listing; no file checked | Not measured | Typewolf suggests pairing it with Lora (typewolf.com/archivo) |
| Source Sans 3 | OFL 1.1 | Even width | Stanford's main sans-serif, with Source Serif 4 (identity.stanford.edu); LinkedIn's brand site names Source Sans (brand.linkedin.com) |
| Bitter | OFL 1.1 | Uneven; has a `tnum` feature | wplook.com lists Source Sans Pro among its popular pairings |
| DM Sans | OFL 1.1 | **Uneven, and no `tnum` in the checked file** | On the over-used list, so defend it |
| Anton | OFL 1.1 | Not measured | Display only |

The digits column matters more than it looks. Money and times in DM Sans will not line up in a table, whatever CSS you write.

## Finding your own

1. Typewolf: find a site with the feeling you want, note the faces, then find their open alternatives.
2. Fonts In Use: search the customer's trade or material (transport, packaging, signage), not "startup".
3. If neither has the pair, say "no sighting found" and rely on the reasoning. Do not invent one.

## Scale and rhythm

- Fluid sizes with `clamp()`: a smaller ratio on phones (about 1.2), larger on desktop (1.25 to 1.333). The builder computes them and the validator checks the maths.
- Always keep a rem part in `clamp()`, and never let a size grow more than 2.5 times, or zooming text to 200% can fail.
- Line height: 0.95 to 1.1 for display, 1.4 to 1.75 for body. Measure: 45 to 75 characters for body.
- Tighten tracking as size grows. Leave body at zero.
- Fallbacks: choose the nearest system face by width and structure, not simply "sans-serif".

## Over-used in 2026

Inter, Roboto, Open Sans, Poppins, Montserrat, Lato, Space Grotesk, Playfair Display, DM Sans, Geist, Satoshi, Plus Jakarta Sans, Manrope, Instrument Serif, Fraunces. This is a judgement, not a measurement. They are good fonts that no longer say anything. Use one if the brand has a reason, and write it in `defended`.
