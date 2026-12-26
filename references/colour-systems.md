# Colour systems

Work in OKLCH: equal lightness numbers look equally light, which is not true of HSL. `build_system.py` rejects colours outside sRGB and tells you the highest chroma that fits.

## Build order

1. **Lead colour** from the territory, not from the category.
2. **Ground.** Tint it towards the lead: chroma 0.004 to 0.015. Pure grey next to a strong colour looks dirty.
3. **Ink.** Lightness near 0.2, same hue, a little chroma.
4. **Working neutrals:** one quiet fill, one hairline, one control outline at 3:1, one secondary text at 4.5:1.
5. **Signal.** The bright one, with a single job. Give it its own role.
6. **Status:** success, warning, danger, info.
7. **Dark theme** as its own design, not an inversion. Raise lightness and lower chroma on text colours. Decide again which colour leads; it is often the signal.

## Useful starting ranges

| Role | Light L | Dark L | Chroma |
|---|---|---|---|
| Background | 0.95–0.99 | 0.16–0.22 | up to 0.02 |
| Text | 0.18–0.26 | 0.93–0.97 | up to 0.03 |
| Secondary text | 0.42–0.5 | 0.72–0.8 | up to 0.04 |
| Control outline | 0.5–0.6 | 0.6–0.8 | up to 0.04 |
| Filled button | 0.3–0.5, light text | 0.75–0.88, dark text | as the brand needs |

These save time. The measured ratio decides.

## Required pairs

Listed in `PAIRS` in `build_system.py` and checked in both themes. Text needs 4.5:1. Control outlines, focus rings and meaningful graphics need 3:1. Add brand pairs in `extra_pairs`; you cannot remove the built-in ones. Use kind `text-aaa` for 7:1.

## Status colours

Red and green at the same lightness merge for people with protanopia or deuteranopia. Separate them in **lightness** first. The check needs an OKLab distance of 8 under all three simulations. Then add an icon and a word anyway, since a printout has no hue at all.

Keep status red apart from a brand red. If the brand owns a red, shift danger brighter and write down which is which.

## Defaults that need a defence

Indigo or violet primary; cream with terracotta; near-black with acid green. `genericness.py` flags them. They are allowed when the brand can say why, in `defended`.
