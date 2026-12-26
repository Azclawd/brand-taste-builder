# QA gate

One command, one verdict: `python3 $SKILL/scripts/qa_gate.py run brand`. There is no "ship with caveats".

| Check | Script | Fails when |
|---|---|---|
| Profile complete | `profile_tool.py` | A field is blank, or a slider sits in the middle |
| Files match the source | `build_system.py --check` | Someone hand-edited a generated file |
| Tokens | `validate_tokens.py` | DTCG structure, aliases, shadcn roles or type maths are wrong |
| Contrast | `contrast_check.py` | A required pair misses AA, or a recorded ratio is not what it measures |
| Colour vision | `contrast_check.py` | Two status colours look alike under simulated colour blindness |
| Rules | `check_rules.py` | A rule lacks a do, a don't, a trace or a test, or a taste rule was dropped |
| Genericness | `genericness.py` | Stock phrases, default palettes, over-used fonts, copy with no market word, territories that agree |
| Documents | `qa_gate.py` | A section is missing or unfinished, or a licence has no evidence |
| Blind pass | `qa/blind-pass.json` | See below |

## The blind pass

You cannot judge your own work blind. Someone with no context must.

1. `qa_gate.py packet brand` writes the copy, colours, type and device with the name removed.
2. Copy the packet to a neutral path first, since a folder named after the brand gives the answer away. Add renders of two or three applications with the wordmark hidden, because a judge who cannot see the work can only score the words. Then give only that folder to a fresh judge: a subagent with no other context, a new chat, or a person. Ask them to be hostile.
3. Save the answer as `qa/blind-pass.json`. Add `packet_of` (the code the packet command printed) and `audience_guess_correct` (your comparison with the profile).
4. Answer each `generic_lines` entry with `response`: what you changed, or why it stays.

Use this prompt as it stands. Rewording it between attempts is the easiest way to fool yourself.

> You are a hostile brand critic. Read only the packet and the renders. Do not open, list or search anything else. Answer the JSON questions honestly and harshly; you are rewarded for finding what is generic, borrowed, confusing or weak, not for being kind. In `swap_test` list at least 10 kinds of company across different industries, including at least 3 close neighbours in the same trade, and set `could_use_it` true wherever the copy and look would fit with only the name changed. In `generic_lines` quote every line that could appear on another company's site. Score strictly: 5 is an ordinary competent brand, 7 is clearly ownable, 9 is rare.

It passes when the judge names the audience, at most one in five companies could use the brand unchanged, close neighbours included, and distinctiveness is 7 or more. Neighbours in the same trade count too. It is tempting to leave them out, but a brand that a direct rival could adopt overnight is exactly what this test is for. The report prints the judge's strongest remaining attack: read it, even on SHIP.

Changing the copy or brand makes the pass stale. Judge again rather than updating the code by hand.

Keep failed answers (`qa/blind-pass-1-hold.json` and so on). They show what changed and why, and they stop anyone rerunning the judge until it says yes: change the work between judgements, and record how many it took.

**Know when to stop.** If two judges in a row return the same score for the same reason, either change the idea or accept HOLD and say so. A third roll of the dice is not evidence.

If no independent judge is available, the verdict is HOLD, and the reason is "not judged". Say that plainly.

## Reading the verdict

- **HOLD:** list the failures in order of harm, fix them, run again.
- **SHIP:** the system is sound. It does not settle trade marks, real user reactions or anything under `unknowns`. Repeat those.

The deterministic checks prove the system is consistent and accessible. They cannot prove it is good. That is what the user's eye and the blind judge are for.
