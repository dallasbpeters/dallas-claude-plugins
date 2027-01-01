# Icons and imagery

- Use Hugeicons as the default icon set. Install only the icons an app needs, one file per icon.
- Bundle icons locally. Do not load them from an API.
- Color SVG icons with `currentColor` or CSS variables, so states can recolor them.
- Keep icon markup simple. No wrapper boxes; use a larger icon instead.
- Update OG images and favicons whenever the logo changes.
- Apply blur and other effects to SVG artwork with clipping masks instead of blur filters.
- Offer dither and other texture effects for SVG artwork as an extra option.
- Pull every logo and mark from one assets source, using real client logos from Brandfetch, and provide separate light and dark variants so no white logo sits on a light background.
- Choose icons that match what the element or state actually means or does, such as a battery icon for level states, not a generic stand-in.
- Size icons to fit their context so no icon looks oversized. (Oversized icons look out of place and break visual balance.)
- Use an icon, not a text character, to show a UI element. (A character used in place of an icon looks off and does not scale or recolor like an icon.)
- Make story imagery look realistic, and do not add decorative framing brackets around it. (A realistic look suits story visuals better than framing decoration.)
