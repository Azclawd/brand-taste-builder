# Critique: Visitor season promo, version 1

**REJECT, 3/100.** 14 must-fix rule(s) broken, 0 not verifiable from this asset.

## Fix, in this order

1. **STR-01** (must, fail): Claim nothing the profile cannot prove
   - Seen: "Trusted by 200+ harbours". The profile says there is no customer proof.
   - Fix: Delete the claim. Say what it does: "For harbours with 20 to 300 moorings."
2. **ACC-01** (must, fail): Text contrast is at least 4.5:1
   - Seen: .card: 2.56:1
   - Fix: Card text is 2.56:1. Use ink on chalk, which is 17:1.
3. **VOI-04** (must, fail): Name a boat, mooring, date or amount in every message
   - Seen: Headline: "Take the stress out of visitor season". No boat, mooring, date or amount.
   - Fix: Lead with a number and what staff do: "Four boats. Four texts."
4. **COL-03** (must, fail): Yellow is only ever a stripe segment: one per mooring, solid when taken, hollow when free
   - Seen: 8px yellow rule under the headline. It measures nothing.
   - Fix: Remove the rule. Add the stripe: one segment per mooring in the row, solid when taken.
5. **COL-02** (must, fail): No gradients anywhere
   - Seen: body: linear-gradient(135deg,#0f766e,#1d4ed8)
   - Fix: Replace the gradient with flat topside green.
6. **COL-01** (must, fail): Use only colours from the palette
   - Seen: #0f172a; #0f766e; #1d4ed8; #94a3b8
   - Fix: Remove the teal, blue and slate. Use topside, boot-top, oxide, fog and chalk from tokens.css.
7. **TYP-01** (must, fail): Bitter and Source Sans 3 only
   - Seen: poppins
   - Fix: Import tokens.css. Headline in var(--font-display), everything else in var(--font-body).
8. **LAY-01** (must, fail): Repeating items are ruled tables or plain lines, never cards
   - Seen: Three benefit cards in a row.
   - Fix: Replace the cards with one ruled table: the text that came in, and the bill it sent.
9. **VOI-01** (must, fail): Never use words from the banned list
   - Seen: 'seamless' in "...so your team can deliver a seamless experience from the first..."; 'effortlessly' in "...payments Get paid faster, effortlessly."; 'streamlines' in "Our powerful platform streamlines the whole guest journey so..."; 'platform' in "Our powerful platform streamlines the whole..."; 'Manage' in "Smart bookings Manage every visitor in one place."; 'guest' in "...streamlines the whole guest journey so your team can..."; 'guests' in "Happy guests Trusted by 200+ harbours."; 'journey' in "...the whole guest journey so your team can deliver a..."; and 2 more
   - Fix: Cut the paragraph. Use: "Text each one as it ties up: boat, mooring, nights."
10. **VOI-02** (must, fail): Keep every sentence to 18 words or fewer
   - Seen: 25 words: "Our powerful platform streamlines the whole guest journey so your team can deliver a seaml"
   - Fix: Split the 25-word sentence into two, each under 18 words.
11. **VOI-03** (must, fail): No exclamation marks
   - Seen: "Ahoy! Take the stress out of visitor season"
   - Fix: Drop the exclamation mark along with "Ahoy".
12. **LAY-02** (must, fail): Corners are 4px or less, and surfaces are square
   - Seen: .card: 24px
   - Fix: Remove the 24px corners along with the cards.
13. **LAY-03** (must, fail): No drop shadows; separate layers with colour or a hairline
   - Seen: .card: 0 20px 40px rgba(0,0,0,.25)
   - Fix: Remove the shadow. Set the table straight on the paint.
14. **VOI-06** (must, fail): No nautical puns or sailor talk
   - Seen: "Ahoy!" opens the headline.
   - Fix: Open with the night and the number of boats.
15. **LOG-01** (must, partial): The wordmark is one flat colour on a flat ground, never tilted, outlined or on a photo
   - Seen: Wordmark is one colour and level, but set in Poppins on a gradient.
   - Fix: Set it in Bitter 800, fog on flat topside green.
16. **TYP-03** (should, fail): Sentence case, with no all-caps labels
   - Seen: .eyebrow
   - Fix: Delete the eyebrow. It repeats the headline.

## Keep

- One message per page is right for this format.
- Naming visitor season is a good seasonal hook. Give it a date.

## Not in your rules, so not scored

- There is no button or web address, so a reader who is persuaded has nowhere to go.
- "Instant payments" is a product claim nobody has checked.

## Every rule

| Rule | Severity | Result | Evidence |
|---|---|---|---|
| ACC-01 | must | fail | .card: 2.56:1 |
| COL-01 | must | fail | #0f172a; #0f766e; #1d4ed8; #94a3b8 |
| COL-02 | must | fail | body: linear-gradient(135deg,#0f766e,#1d4ed8) |
| COL-03 | must | fail | 8px yellow rule under the headline. It measures nothing. |
| LAY-01 | must | fail | Three benefit cards in a row. |
| LAY-02 | must | fail | .card: 24px |
| LAY-03 | must | fail | .card: 0 20px 40px rgba(0,0,0,.25) |
| STR-01 | must | fail | "Trusted by 200+ harbours". The profile says there is no customer proof. |
| TYP-01 | must | fail | poppins |
| TYP-03 | should | fail | .eyebrow |
| VOI-01 | must | fail | 'seamless' in "...so your team can deliver a seamless experience from the first..."; 'effortlessly' in "...payments Get paid faster, effortlessly."; 'streamlines' in "Our powerful  |
| VOI-02 | must | fail | 25 words: "Our powerful platform streamlines the whole guest journey so your team can deliver a seaml" |
| VOI-03 | must | fail | "Ahoy! Take the stress out of visitor season" |
| VOI-04 | must | fail | Headline: "Take the stress out of visitor season". No boat, mooring, date or amount. |
| VOI-06 | must | fail | "Ahoy!" opens the headline. |
| LOG-01 | must | partial | Wordmark is one colour and level, but set in Poppins on a gradient. |
| ACC-02 | must | na | No status shown. |
| IMG-01 | must | na | No photographs. |
| IMG-02 | should | na | No icons. |
| MOT-01 | should | na | Static page. |
| MOT-02 | must | na | nothing moves |
| TYP-02 | must | na | Bitter is not used at all; TYP-01 covers that. |
| VOI-05 | should | na | No error or empty state shown. |
| VOI-07 | must | na | No shorthand appears. |
