# Evidence discipline

A brand system reads as fact to everyone who uses it later. An invented line in the strategy becomes a claim on the website.

## Label what you know

| Label | Meaning | Allowed in |
|---|---|---|
| **Observed** | You opened the page, file or image in this session. Record where and when | Anywhere |
| **User said** | The user told you | Anywhere, as their view |
| **Assumed** | You chose a default | `assumptions`, and nowhere that reads as fact |
| **Unknown** | Nobody has checked | `unknowns`, repeated in the QA report |

## Never invent

- **Audience research.** No "72% of users", no quotes, no personas with invented biographies. Write "founder's description, not research".
- **Competitor facts.** Describe a named company's look or voice only after opening its site this session. Otherwise write `not observed`, or describe the category in the user's words.
- **Licences.** "It's on Google Fonts" is a lead, not a licence. Open the licence page or read the font file with `font_check.py`, and record which.
- **Proof.** No customer counts, logos, ratings or testimonials the profile lacks, even as filler. Filler ships.
- **Name clearance.** A web search is a web search. It is not a trade mark check, and you are not a lawyer.
- **Ratios and sizes.** Quote a contrast ratio only from a script.
- **References.** Do not cite a project on Brand New or Fonts In Use from memory. Open it, or give the search to run.

## When a source and a wish disagree

Say so in one line, use the source, and carry on. If the user insists on an unproven claim, leave it out of the generated copy and list it under `unknowns` with what would prove it.

## Demo and example data

Label it where the viewer sees it, not only in a file. "Example harbour. Figures are made up." is a caption, not small print.
