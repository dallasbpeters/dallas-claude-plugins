# Icons and imagery

- Use Hugeicons as the default icon set. Install only the icons an app needs, one file per icon.
- Bundle icons locally. Do not load them from an API.
- Pull every logo and mark from one assets source.
- Provide separate light and dark logo variants. Use real client logos.
- Color SVG icons with `currentColor` or CSS variables, so states can recolor them.
- Keep icon markup simple. No wrapper boxes; use a larger icon instead.
- Update OG images and favicons whenever the logo changes.
- Use real HTML text for wordmarks and labels, not text converted to shapes.
- Use real client logos from Brandfetch. Do not use white logos on light backgrounds; use dark logo versions. (White logos were invisible on light cards.)
- Show a preview of each icon in the icon picker, and offer a wide set of icons. (Users need to see an icon before choosing it, and the picker had too few icons.)
- Choose a custom icon that fits each state, such as a battery icon for levels like genius, competency, and frustration. (Dallas chose a battery icon for these three states instead of a generic image.)
- Choose icons that match what the element actually does, not a generic stand-in. (A wrong table icon confused the review.)
- Apply blur and other effects to SVG artwork with clipping masks instead of blur filters.
- Offer dither and other texture effects for SVG artwork as an extra option.
- Mark AI-generated findings with the kit's robot icon, and mark human-unedited findings with a different clear icon, using the same labels across the platform. (Users need to see at a glance where a finding came from.)
