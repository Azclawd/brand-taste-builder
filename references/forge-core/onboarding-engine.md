# Onboarding engine

Goal: enough truth to build from, in about six minutes of the user's time. A skill cannot run code at the moment it is installed, so "first run" means the first time it is triggered with no profile. Start then, without asking permission.

## How to run it

1. **Look before asking.** Read what the user already gave: message, files, links, repo, `DESIGN.md`, `.agents/product-marketing.md` (see `interop.md`). Fill the profile from those and tell them what you took from where. Ask them to correct it, not repeat it.
2. **Create the file:** `python3 $SKILL/scripts/profile_tool.py template --dir brand`.
3. **Ask in rounds**, one round per message, at most four questions each, using the host's question card if it has one. Save after each round. `status` groups what is missing by round, so an interrupted session picks up where it stopped.
4. **Say this once at the start:** "Say *skip* to any question and I'll choose a default and mark it as my assumption."
5. **Finish:** `validate`, then `render`, then show `profile.md` and ask what is wrong with it.

Where files do not persist between chats, give the user `profile.json` and `brand.json`, and say to add them to the project or attach them next time. Do not claim to remember.

## Rounds

**Round 1: what and why**
- What is it, and who uses it, in what situation? Push for the situation. "Harbour staff on a wet quay" shapes a brand; "SMEs" does not.
- What would they use if you did not exist, and why are you better than that?
- What do you already have: name, logo, colours? Keep, evolve or replace each?

**Round 2: forced choices.** Show both ends and take 1, 2, 4 or 5. There is no 3, because a middle answer decides nothing.

| Slider | 1 | 5 |
|---|---|---|
| calm_bold | A quiet room | A painted sign |
| premium_playful | A tailored coat | A good joke |
| technical_human | A data sheet | A person talking |
| traditional_unexpected | Looks like it was always here | Nobody has seen this |
| quiet_talkative | Says the fact and stops | Enjoys the conversation |

**Round 3: taste.** Three references they love, two they hate. Anything counts: a site, a shop sign, a tool. Then run `../taste-calibration.md`. This round is the point of the skill, so do not let it collapse into adjectives.

**Round 4: limits**
- Three alternatives customers compare you with. How do they look and sound? Record a source for each: a URL you opened, `user`, or `not observed`.
- Surfaces: web, app, social, video, email, print.
- Languages, scripts and cultural points: right-to-left, names with accents, colours with local meaning.
- Accessibility needs above WCAG 2.2 AA, and anything non-negotiable.

## Branches

| If | Then |
|---|---|
| Existing brand, "evolve" | Extract current colours and fonts first. Ask what customers would miss. That becomes a non-negotiable |
| No logo | Skip logo questions. Produce the brief; do not draw a final mark |
| No name | Set `product.name` to "Working name", `assets.name` to `none`, and add it to `unknowns`. Name checks are a separate job |
| A one-line brief | Save what it says, say what you saved in one sentence, and start round 1. Do not preview all four rounds |
| Hates nothing | Offer pairs and ask which is worse. A hate gives a clearer rule than a love |
| Cannot name references | Ask for three objects or places they respect, and work from those |
| Accessibility-led | Move that question to round 1 and raise targets in `extra_pairs` with kind `text-aaa` |
| Says "just decide" | Default everything except taste, list the defaults under `assumptions`, then show the three taste pairs below. That is one message, and it is the only thing worth insisting on |
| Print or signage | Add one-colour reproduction to the non-negotiables |

## Defaults on skip

Sliders: infer 2 or 4 from the audience, never blank. Competitors: "doing nothing", "a spreadsheet", "the category leader (not observed)". Accessibility: WCAG 2.2 AA. Surfaces: web, social, email. Taste cannot be defaulted. If references are skipped, describe three contrasting pairs and ask for a pick from each: a hand-painted shop sign or an airport sign; a printed timetable or a glossy brochure; a workshop or a gallery. Record each pick as a love and at least two of the rejected ones as hates, with `source` set to "picked from a pair" and `why` in the user's words.

Every default goes in `assumptions`. A default passed off as an answer is a lie the whole system then rests on.
