# File formats

Working examples of each file are in `examples/moorhand/`. Start from those shapes, never those values.

## brand.json (the source)

| Key | Contents |
|---|---|
| `name`, `north_star`, `summary`, `agent_prompt` | Text used in `DESIGN.md` |
| `palette` | `id: {name, oklch: [L, C, H], use}`. Must fit sRGB |
| `roles.light`, `roles.dark` | Role to palette id. Needs every shadcn role plus `destructive-foreground`, `link`, and `success`, `warning`, `danger`, `info` with their `-foreground`. Add your own, such as `signal` |
| `extra_pairs` | `[foreground, background, kind]`, kind `text`, `ui`, `large` or `text-aaa` |
| `type.families` | `display`, `body`, optionally `utility`: `family`, `fallback`, `licence`, `licence_evidence`, `why` |
| `type.weights` | Named weights |
| `type.scale` | `base_min_px`, `base_max_px`, `ratio_min`, `ratio_max`, `viewport_min_px`, `viewport_max_px`, `floor_px`, `steps` (name to integer) |
| `type.roles` | `family`, `size` (a step), `weight` (a name), `line_height`, `tracking_em`, `measure_ch` |
| `space`, `radius` | Pixels. `radius` needs `control` and `surface` |
| `motion` | `duration_ms` (needs `fast`, `settle`), `easing` (needs `standard`, `settle`) |
| `ownable` | `device` (a description) and `words` (market words the copy must use) |
| `name_note` | Optional. What the name means, if the copy depends on it. The blind packet prints it without the name |
| `defended` | Reason for each flagged default: `font:Inter`, `palette`, `radius` |
| `dos`, `donts` | Lists for `DESIGN.md` |

Generated from it: `tokens.json`, `tokens.css`, `tailwind-theme.css`, `components.css`, `contrast-report.md`, `DESIGN.md`, and `critique-rubric.md` (from `rules.json`). Do not edit those.

`tokens.json` follows the DTCG 2025.10 format. A fluid size cannot be expressed as one DTCG dimension, so each step stores `min` and `max` tokens, with the `clamp()` under `$extensions`.

## rules.json

`id`, `area`, `severity` (`must` or `should`), `rule`, `why`, `do`, `dont`, `trace` (profile ids), `check`.

- **Areas:** voice, colour, typography, logo, imagery, layout, motion, accessibility (at least one rule each), strategy.
- **Trace ids:** the `id` of a love, hate or taste rule; `personality.<slider>`; `non_negotiable.<n>`; `product.audience`; `positioning.reason`; `constraints.accessibility`; and others in `check_rules.py`.
- **Checks:** `banned_terms` (`terms`), `max_sentence_words` (`max`), `no_exclamation`, `allowed_fonts`, `palette` (`tolerance`, `min_share`), `min_contrast` (`ratio`), `max_radius_px` (`max`), `no_gradient`, `no_shadow`, `max_text_transform_upper` (`max`), `require_reduced_motion`, or `judge` (`question`, answerable yes or no).

One idea per rule. A rule that bans puns and exclamation marks together gets measured for one and forgotten for the other.

Keep it to 15 to 30 rules. More and nobody reads them.

## territories.json

`obvious_answer` (`description`, `tags`), `territories` (three, each with `id`, `idea`, `tags`, `type_direction`, `colour_direction`, `imagery_direction`, `references`, `voice_sample`, `trade_off`), `recommended`, `chosen`, `reasoning`. Tags: `concept`, `type`, `colour`, `imagery`, `voice`.

## copy.json

`applications`: `landing`, `app_header`, `social`, `og`, `email`, each a set of named strings.

## Documents the gate looks for

- `brand-book.md`: headings containing Strategy, Voice, Colour, Typography, Logo, Imagery, Layout, Motion, Components, Applications.
- `voice-guide.md`: Principles, Words, Tone.
- `critique-rubric.md`: generated.
- `applications.md`: Landing, App header, Social, OG, Email.
