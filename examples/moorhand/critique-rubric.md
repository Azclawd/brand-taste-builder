# Critique rubric: Moorhand

Generated from rules.json. Judge any asset against these questions, with evidence for each answer.

## Score

- Must rules weigh 3, should rules weigh 1. Pass 1, partial 0.5, fail 0.
- Not applicable and unverified answers do not count towards the score.
- A measured failure cannot be overruled.

## Verdict

| Verdict | When |
|---|---|
| ON BRAND | 85 or more, no must rule failed, none unverified |
| REVISE | A must rule failed or is unverified, or the score is under 85 |
| REJECT | Under 60, or four or more must rules failed |

## Voice

### VOI-01 (must): Never use words from the banned list

- Why: Software words make harbour staff feel sold to.
- Do: Moorhand books the mooring and sends the bill.
- Don't: Our solution streamlines the visitor journey.
- Check: Measured by critique_asset.py (banned terms)
- From: positioning.alternative, personality.technical_human

### VOI-02 (must): Keep every sentence to 18 words or fewer

- Why: It is read standing up, in glare, between two other jobs.
- Do: Kittiwake has paid £44 for two nights.
- Don't: We're pleased to let you know that the payment for your visiting vessel has now been successfully received and processed.
- Check: Measured by critique_asset.py (max sentence words)
- From: taste.tone, love.2

### VOI-03 (must): No exclamation marks

- Why: Bills and notices are not exciting to the person reading them.
- Do: 3 bills overdue.
- Don't: 3 bills overdue!
- Check: Measured by critique_asset.py (no exclamation)
- From: personality.quiet_talkative, taste.tone

### VOI-04 (must): Name a boat, mooring, date or amount in every message

- Why: Facts are what separate this from any other software.
- Do: D2 is free from noon on Sunday.
- Don't: Your availability has been updated.
- Check: Does every headline, notice or message carry at least one boat, mooring, date, time or amount, or name the job it does in harbour words?
- From: taste.tone, positioning.reason

### VOI-05 (should): Errors say what happened and what to do next, in that order

- Why: Signal drops on a quay. The reader needs the next step, not an apology.
- Do: No signal. Saved on this phone. It sends when you're back in range.
- Don't: Oops, something went wrong. Please try again later.
- Check: If there is an error or empty state, does it state the cause first and the next action second?
- From: product.audience

### VOI-06 (must): No nautical puns or sailor talk

- Why: The founder's first non-negotiable. A pun on an overdue bill costs trust.
- Do: Three visiting boats tonight.
- Don't: Ahoy, some bills are lost at sea.
- Check: Is the copy free of nautical puns, 'ahoy' and sailor talk, while still using working harbour words?
- From: non_negotiable.1

### VOI-07 (must): Moorhand (the shorthand) is always boat, mooring, nights, exactly as typed, and explained once nearby

- Why: It is the product. Tidied up, it becomes an ordinary headline; unexplained, it is a riddle.
- Do: Kittiwake D2 6n. Text it boat, mooring, nights. It books Kittiwake in and sends the £132 bill.
- Don't: KITTIWAKE / D2 / 6 NIGHTS, set as a label with no explanation.
- Check: If shorthand appears, is it in the order boat, mooring, nights (then a day if not today), set as typed, with a plain explanation close by?
- From: positioning.reason, love.2

## Colour

### COL-01 (must): Use only colours from the palette

- Why: Three paints are the identity. A fourth is a different boat.
- Do: Topside green, boot-top yellow, red oxide on sea fog.
- Don't: A teal button because the page felt flat.
- Check: Measured by critique_asset.py (palette)
- From: taste.colour, love.3

### COL-02 (must): No gradients anywhere

- Why: Paint is flat, and gradients are the first thing the founder said they hate.
- Do: A solid topside green panel.
- Don't: Blue fading to teal behind the headline.
- Check: Measured by critique_asset.py (no gradient)
- From: hate.1, taste.colour

### COL-03 (must): Yellow is only ever a stripe segment: one per mooring, solid when taken, hollow when free

- Why: If yellow also means 'click' or 'careful', nobody can read the stripe.
- Do: Row D, 18 of 24 taken: eighteen solid segments, six hollow, in order, none narrower than 20px.
- Don't: A yellow button, or a yellow rule under a heading.
- Check: Is yellow used only for stripe segments, and do solid and hollow segments match the stated number of moorings taken and free?
- From: love.1, taste.colour

## Typography

### TYP-01 (must): Bitter and Source Sans 3 only

- Why: One painted voice, one working voice.
- Do: Headline in Bitter 800, table in Source Sans 3.
- Don't: Inter for the button because it was the default.
- Check: Measured by critique_asset.py (allowed fonts)
- From: taste.type

### TYP-02 (must): Bitter is for headings of 28px and up, at weight 800

- Why: Small slabs clog, and light ones look like a brochure.
- Do: Bitter 800 at 72px: Kittiwake D2 6n
- Don't: Bitter 400 for a paragraph or a table cell.
- Check: Is Bitter used only for headings of 28px or more, and only at weight 800?
- From: taste.type, hate.2

### TYP-03 (should): Sentence case, with no all-caps labels

- Why: Capitals are slower to read in glare.
- Do: Moorings taken
- Don't: MOORINGS TAKEN
- Check: Measured by critique_asset.py (max text transform upper)
- From: constraints.accessibility

## Layout

### LAY-01 (must): Repeating items are ruled tables or plain lines, never cards

- Why: Staff compare rows. Cards hide the comparison, on marketing pages too.
- Do: One row per mooring, hairline between, figures right-aligned.
- Don't: A three-column grid of boat cards.
- Check: Are repeating items (records, features, prices) shown as aligned rows or plain lines, with no cards?
- From: taste.density, love.2, hate.1

### LAY-02 (must): Corners are 4px or less, and surfaces are square

- Why: Painted edges are masked, not rounded.
- Do: A 4px button on a square panel.
- Don't: A 24px rounded card or a pill button.
- Check: Measured by critique_asset.py (max radius px)
- From: taste.edge

### LAY-03 (must): No drop shadows; separate layers with colour or a hairline

- Why: Floating cards are on the hate list.
- Do: A chalk table sitting directly on topside green.
- Don't: A white card with a soft grey shadow.
- Check: Measured by critique_asset.py (no shadow)
- From: hate.1, taste.edge

## Imagery

### IMG-01 (must): Photographs show work, equipment or weather, never leisure

- Why: The buyer is staff, not a yacht owner.
- Do: A wet cleat with a doubled line, overcast light.
- Don't: Friends with champagne on deck at sunset.
- Check: If there is imagery, does it show harbour work, equipment or weather, with no leisure scenes?
- From: taste.imagery, hate.2

### IMG-02 (should): Icons are Lucide outlines at 2px, always beside a word

- Why: A lone icon is a guess when your hands are cold.
- Do: Lucide anchor icon with the word Moorings.
- Don't: An unlabelled filled icon.
- Check: Is every icon a 2px outline with a visible text label?
- From: surfaces, constraints.accessibility

## Logo

### LOG-01 (must): The wordmark is one flat colour on a flat ground, never tilted, outlined or on a photo

- Why: It must print in one colour on a quay sign.
- Do: Fog wordmark on topside green.
- Don't: Yellow wordmark with an anchor swapped in for the letter o.
- Check: Is the wordmark one flat colour, level, clear of other elements and on a flat ground?
- From: non_negotiable.3, assets

## Motion

### MOT-01 (should): Only the stripe changes on its own, and only when a mooring is taken or freed

- Why: Movement is reserved for news.
- Do: A boat is added and its segment fills with paint over 480ms.
- Don't: Sections fading up as you scroll.
- Check: Is the only unprompted movement a stripe segment filling or emptying?
- From: love.1, personality.quiet_talkative

### MOT-02 (must): Every movement stops under prefers-reduced-motion

- Why: Accessibility requirement.
- Do: Import tokens.css, which zeroes the durations.
- Don't: A hard-coded 600ms transition.
- Check: Measured by critique_asset.py (require reduced motion)
- From: constraints.accessibility

## Accessibility

### ACC-01 (must): Text contrast is at least 4.5:1

- Why: Read outdoors in glare.
- Do: Fog on topside green, 9.5:1.
- Don't: White on boot-top yellow, 1.58:1.
- Check: Measured by critique_asset.py (min contrast)
- From: constraints.accessibility

### ACC-02 (must): Every status has a word and an icon as well as a colour

- Why: Non-negotiable, and red-green colour blindness is common.
- Do: Warning icon, flare red, and the word Overdue.
- Don't: A red dot.
- Check: Does every status shown by colour also carry a word?
- From: non_negotiable.2

## Strategy

### STR-01 (must): Claim nothing the profile cannot prove

- Why: There are no customers yet.
- Do: For harbours with 20 to 300 moorings.
- Don't: Trusted by 200 harbours.
- Check: Is every claim, number and testimonial supported by the profile, or clearly labelled as example data?
- From: positioning.reason, competitors
