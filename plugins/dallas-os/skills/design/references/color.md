# Color

- Use only colors from the theme, at their base step unless you mean a different step. Use the tokens directly, never hard-coded values.
- Write every theme color in OKLCH.
- Keep all colors in one central theme file, so brand colors, logos, and marks change in one place.
- Never use a red primary for positive or confirming actions. Red reads as negative.
- Give related chart data the same color across every chart. (Matching colors help readers link related data.)
- Use the sequential scale for ordered values and the diverging scale for values that split around a midpoint.
- When users can change a background, set text and border colors from that background with `contrast-color()` or similar, never a fixed color.
- Put grouped sections on a neutral step token, not a custom background. (Sections need a calm surface that matches the rest of the design system.)
- Use the chart palette's third color for positive values. (Positive values should read the same way everywhere.)
- Make embedded widgets inherit the host site's primary colors. (The widget should look like part of the site it sits on.)
- Keep background colors low in saturation so graphics do not look muddy. (A saturated background made the whole graphic feel muddy.)
- Use the kit's primary and secondary colors for borders and graphic accents, not off-kit colors. (An off-kit orange broke the brand palette.)
- Make paper and sheet surfaces slightly off-white, with no box shadow. (Pure white and drop shadows looked harsh and fake.)
- Give each app section its own color and carry it into table header rows, the navbar top bar, and its report views. (One color per section makes it clear which area of the app the user is in.)
- Change the Save button background color when a form has unsaved changes. (Users must see a pending change before they lose it.)
- Rotate the diverging scale's hue to color groups of chart elements. (Gives each group a distinct color from one scale.)
- Use a darker shade of the section color for editable table columns and a lighter tint for read-only columns. (Editable cells should stand out from read-only cells within the same table.)
- Match the sidebar background to the page background color. (The sidebar should blend into the section color scheme.)
