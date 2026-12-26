# Moorhand applications

> Fictional brand. Sources are in `applications/`, copy is in `copy.json`.

Every surface uses the hull: topside green, the boot-top stripe, red oxide below. The stripe shows row D of the example harbour, with 18 of 24 moorings taken. The app shows it a day later, after Puffin takes D3, so 19 segments are solid there. On narrow surfaces the row folds in two, so no segment is under 20px. Visiting boats pay by length: £16 a night up to 7 metres, £22 up to 10 metres.

## Landing hero

![Landing hero](applications/landing-hero.png)

- **Layout:** the line fills the width. Under it, the claim on the left and the actual texts on the right, including the one question a new boat gets.
- **Type:** the line in Bitter 800, everything else in Source Sans 3.
- **Colour:** fog on topside; fog button, using the dark theme's `primary`; ink on chalk in the slip.
- **Copy:** "Kittiwake D2 6n" / "On the quay, Moorhand is just a phone number." / "Text a boat to 07700 900118" (a number reserved for fiction)
- **Easy to get wrong:** adding a normal headline above the line. The line is the headline.

## App header

![App header](applications/app-header.png)

- **Layout:** the sidebar is the hull. The text that just came in is the biggest thing on the page, because it is the product.
- **Behaviour:** "Booked" repeats the text in plain words with the boat's length and price. The booking is already made and the bill already sent, so the button is Undo. A boat that has stayed before is known. A new one gets a single question by text.
- **Colour:** `danger` only for overdue, always with an icon and the word.
- **Copy:** "Puffin D3 2n" / "Booked: Puffin, 6.5 m, on D3 for two nights at £16. £32 bill sent." / "Overdue: Mary Ann left on Monday owing £66."
- **Easy to get wrong:** making the office confirm a text. That breaks the promise on the landing page.

## Social post

![Social post](applications/social-post.png)

- **Layout:** the line fills the green, one supporting line sits in the red.
- **Copy:** "Kittiwake D2 6n" / "That's moorhand: shorthand for harbours. Text it from the quay and the £132 bill is already on its way."
- **Easy to get wrong:** a second message. One per post.

## OG image

![OG image](applications/og-image.png)

- **Layout:** the line, its explanation and what the company makes. It must read at 300px wide.
- **Copy:** "Kittiwake D2 6n" / "Text that. Kittiwake's booked in and billed." / "On the quay, Moorhand is just a phone number."
- **Easy to get wrong:** dropping the explanation. Without it the line is a riddle.

## Email header

![Email header](applications/email-header.png)

- **Layout:** a 128px strip of hull, then the news as the headline.
- **Copy:** subject "Kittiwake leaves D2 on Sunday"; headline "D2 is free from noon on Sunday"; "Or text it: Curlew Too D2 2n Sun"
- **Easy to get wrong:** sending the CSS as it is. Email needs inline hex values and system fonts.
