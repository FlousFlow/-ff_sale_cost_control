## 20.0.0.18.0
- Render the POS below-cost warning labels in Arabic explicitly when the cashier language is Arabic, preventing mixed-direction untranslated labels.

## 20.0.0.17.0
- Render the minimum-price label from the active POS language without compiling template translation strings during startup.

## 20.0.0.16.0
- Declare the POS child-component props with Owl 3 useProps, matching Odoo 20 component conventions.

## 20.0.0.15.0
- Resolve the Arabic minimum-price caption at component render time instead of compiling it as template text.

## 20.0.0.14.0
- Evaluate the POS configuration guard inside the child component, where the POS store is available.

## 20.0.0.13.0
- Import the OWL patch helper so the POS minimum-cost component loads correctly.

# Changelog
## 20.0.0.12.0
- Register the minimum-cost OWL component with the standard POS order-line component registry.

## 20.0.0.11.0
- Mount the minimum-cost display directly into the standard POS order line so it renders beside live stock availability.

## 20.0.0.10.0
- Keep POS unit price and discount edits unrestricted; show the below-cost dialog only when payment is started, with server-side paid-order checks retained.
- Format each violating line with explicit Arabic labels instead of broken positional translation interpolation.
- Show the rounded-up cost floor next to the selected line's stock availability, including configured commercial packaging quantity.
- Include packaging quantity in browser-side and server-side POS cost calculations.

## 20.0.0.9.0 — Initial beta
- Company-level Sales and POS guards, net-cost evaluation and minimum price messages.
- Native Sales confirmation/edit and POS checkout/server hooks.
- Proportional order discount allocation, linked refund and bundle checks.
- Arabic translations, English source template, bilingual guides, illustrated cover and icon.
- Pure policy tests passed locally; actual Odoo runtime is not certified.
