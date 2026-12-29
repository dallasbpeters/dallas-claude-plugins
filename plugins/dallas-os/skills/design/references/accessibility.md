# Accessibility

- Meet WCAG AA contrast (4.5:1) for all text, including small helper and error text.
- Check legibility in light and dark mode. Run axe-core on every view.
- Use `aria-current`, `aria-expanded`, `role=status`, and real headings.
- Modals trap focus, close on Escape, and return focus to the trigger.
- Make touch targets at least 44px, and enlarge controls with an @media (pointer: coarse) query instead of guessing from screen width.
- Give every icon-only control a hover tooltip that names its action. (Users cannot tell what an unlabeled icon does without a tooltip.)
- Give every image alt text, with an editable alt text field that editors can always reach; auto-generate logo alt text as "Logo of [site title]" and let editors override it.
- Check every screen for overlapping, cut-off, or hard-to-read text before you call the layout done. (Overlapping text makes a screen unusable.)
