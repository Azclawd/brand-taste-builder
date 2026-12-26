# Component stack

Tokens are delivered as CSS variables that shadcn/ui and Tailwind already understand, so applying a brand is two imports.

```css
/* app/globals.css, Tailwind v4 */
@import "tailwindcss";
@import "./tokens.css";
@import "./tailwind-theme.css";
@import "./components.css"; /* optional: states for projects without shadcn/ui */
```

Remove shadcn's own `:root`, `.dark` and `@theme inline` colour blocks first, or whichever comes last wins.

**Tailwind v3:** map the same variables in `tailwind.config.js`: `colors: { primary: { DEFAULT: "var(--primary)", foreground: "var(--primary-foreground)" } }`. Opacity modifiers such as `bg-primary/50` will not work on plain variables in v3.

## Roles that are easy to get wrong

- **`accent` is a hover fill in shadcn/ui, not your accent colour.** Put a bright brand colour there and every menu row flashes it. Keep it quiet, and give the bright colour its own role, such as `signal`.
- **`border` may be faint. `input` may not:** a control's edge needs 3:1.
- **`ring`** needs 3:1 against both page and card, in both themes.
- **`destructive-foreground`** is not in shadcn's current default list. The builder adds it because the pair must be tested.
- **Radius:** shadcn derives sm to 4xl by multiplying one value. If your brand has a square surface and a 4px control, that flattens the difference, so the generated theme maps them explicitly.

## States

Design all of these; most brands stop at the first two: rest, hover, focus-visible, active, disabled, busy, invalid. `components.css` covers button, link and input. Focus is an outline, never only a colour shift. Disabled looks inert but stays readable. Invalid adds an icon and words.

## Icons

Lucide, 24px grid, 2px stroke, `currentColor`. One size per context, always with a label. If the brand's type is very light or very heavy, change stroke width once, globally, and write it down.

## Motion

Use CSS transitions with the duration and easing tokens. Reach for the Motion library only when something must interrupt, spring or share layout. With Motion, wrap the app in `<MotionConfig reducedMotion="user">`; `tokens.css` zeroes the CSS durations by itself.

## Facts to recheck

shadcn variable names, the radius multipliers and Tailwind syntax were read from ui.shadcn.com/docs/theming, and token rules from the DTCG 2025.10 format module, in December 2026. If the user's project differs, follow the project.
