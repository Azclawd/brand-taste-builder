# Critique mode

The user drops in an asset and gets a judgement against **their** system. This is where the brand starts to pay for itself, so be exact and be willing to reject.

## Run it

1. `profile_tool.py status`. No brand means nothing to judge against. Say so.
2. **Scan:** `python3 $SKILL/scripts/critique_asset.py scan page.html page.png --brand brand --out brand/critiques/YYYY-MM-DD-name.json`. Give source and screenshot together when you have both. If you only have source, render it with whatever browser tool is available (Playwright, a browser connector); if there is none, say that you judged it unseen.
3. **Look at the asset yourself.** The scan cannot see composition, hierarchy or meaning.
4. **Judge** every entry in `to_judge`: `pass`, `partial`, `fail`, `na` or `unverified`, with evidence that quotes or points to what you saw.
5. **Settle** `unverified` measurements under `resolved` when you can see the answer. A measured failure cannot be overruled.
6. **Fix:** each failure and partial gets a specific repair. Put repairs for measured failures under `fixes`. List the ids that matter most in `fix_first`, worst first: untrue claims, then anything unreadable, then the ownable device, then the rest.
7. **Score:** `critique_asset.py score <that file>.json --brand brand --out <same name>.md`. It exits 1 on REVISE or REJECT by design.

**`na` or `fail`?** Use `na` when the thing is absent and nothing requires it, or when another rule already covers the same fault (wrong typeface fails the font rule; the size rule for the right typeface is then `na`). Count each fault once.

| Given | You can | You cannot |
|---|---|---|
| Screenshot | Judge composition, sample colours, read text | Confirm font files, exact radius, reduced motion |
| Copy only | Judge voice, words, length, claims | Judge anything visual |
| Page source | Measure colours, fonts, corners, shadows | See the result; render it first |
| URL | Fetch, render, then both | Judge pages behind a sign-in without the user |
| Photo of print | Judge layout and colour roughly | Trust colour values |

Transcribe the text of a screenshot into a `.txt` file and scan that too, so the word rules are measured rather than guessed.

## Score and verdict

"Must" rules weigh 3 and "should" rules weigh 1. Pass is 1, partial is 0.5, fail is 0. `na` and `unverified` do not count towards the score.

| Verdict | When |
|---|---|
| **ON BRAND** | 85 or more, no must-rule failed, none unverified |
| **REVISE** | A must-rule failed or is unverified, or the score is under 85 |
| **REJECT** | Under 60, or four or more must-rules failed. Rebuild; do not patch |

## Write a fix someone can do

| Weak | Useful |
|---|---|
| Make the headline stronger | Replace with "Six boats on Saturday. All billed." in Bitter 800 |
| Improve contrast | Card text is 2.56:1. Use ink on chalk, 17:1 |
| Feels off brand | The yellow rule measures nothing (COL-03). Remove it, or set it to occupancy |

Lead with the one change that matters most. Say what to keep, or the next version loses the good part too. Offer to make the fixed version; when you do, score it again and show both.

## Taste is not a rule

If something bothers you and no rule covers it, put it in `not_in_rules`. It prints in its own section and stays out of the score. If it matters, propose a new rule with a do, a don't and a test. If the user likes something that fails, the rule may be wrong: offer to change it, and record the date and reason.

## Let it compound

Keep every critique in `brand/critiques/`, as above. After five, look back. A rule broken three times is unclear, impractical or wrong. A rule that never fails may not be worth its place. Suggest the edit.
