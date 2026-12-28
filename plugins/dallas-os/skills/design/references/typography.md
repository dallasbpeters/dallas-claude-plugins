# Typography

- Use the design system's font-size tokens, not a custom text scale.
- Set body text to at least 16px, font weight 400, and line-height 1.6. (Body text must be easy to read at length.)
- Never center text. Left-align body and UI text.
- Keep the key message large. Never let a headline or key text get tiny or crammed.
- Keep line lengths short and break up walls of text.
- Headings use the title text color, not the muted color.
- Label form fields in a dark enough color. Keep helper text tight to its input.
- Keep card titles, form labels, helper text, notices, and other secondary UI small and restrained; if something feels too large, drop the size.
- Use normal weight (400) for button labels, not semibold.
- Load custom fonts through the framework's font loader. Keep an alternate font commented out instead of shipping a font picker.
- Set a section title as bold body-size text followed by a colon, in line with its text, instead of using a heading. (The title and its text read as one flow of copy.)
- Set line-height tight and check vertical alignment, especially with custom or display fonts, so labels sit optically centered in buttons, chips, and rows.
- Use a monospace font at weight 500 (medium) for badges, short action words, and system labels, and keep badges small and all caps.
- Set links and eyebrow labels in the design system's UI font. (Links and eyebrows were using the wrong font.)
- Derive every font size from one root size value with calc(). (One root value lets all text scale together.)
- Keep font weight when converting text to vector. (Converting bold text to vector made it thinner.)
- Match the user manual's text styles, line height, and heading weight to the brand kit. (The manual's line height and heading weight did not match the kit.)
- Show headlines as thicker placeholder lines and body copy as thinner lines in graphic text. (Line weight shows the difference between headline and body, like real type.)
