# Applications

Five surfaces prove that the system works under pressure. Each needs a spec, final copy and a rendered file. Write the copy in `copy.json` first, because the gate and the blind judge read it from there.

| Surface | Size | It must prove |
|---|---|---|
| Landing hero | 1600 × 900 and 390 wide | The idea lands in three seconds without a paragraph |
| App header | 1600 × 900 | The brand survives real data and gets out of the way |
| Social post | 1080 × 1080 | It is recognisable with the logo covered |
| OG image | 1200 × 630 | It reads at 300px wide in a chat |
| Email header | 600–680 wide | It works with images off and in dark mode |

## For each, specify

Layout in one sentence. Type roles by token name. Colour roles by token name. The state of the ownable device. The copy. One thing people will get wrong.

## Build them from the tokens

Link `tokens.css` and `components.css`. If you need a value that is not a token, either the system is missing one or the design is wrong. Decide which.

Email clients ignore CSS variables and `oklch()`. Use the hex values from the comments in `tokens.css`, inline, with system fallbacks for type.

## Look at them

Render every file and view it. Scripts do not see a button overlapping a stripe, a word broken across lines, or an empty half. Check that names, dates and amounts agree across all five: a boat cannot be overdue in the app and paid in the email on the same day.

Then run `critique_asset.py scan` on each one. If your own applications fail your own rules, fix the application or admit that the rule is wrong.
