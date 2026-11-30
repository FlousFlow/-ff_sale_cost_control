# Sale Price Cost Control — 20.0.0.9.0 (Beta)

Odoo 20 Community addon by Flous Flow. Depends on `sale` and `point_of_sale`. No core modifications. Install on a staging database only until all release gates pass.

## Installation
Copy this directory to a custom addons path, restart Odoo, update the Apps list and install **Sale Price Cost Control**. Both company-level controls default to enabled. Administrators can change them under Point of Sale > Configuration > Settings > Pricing. Sync outstanding POS orders before installing, changing settings or upgrading.

## Policy
Compare tax-exclusive net line totals to standard variant cost multiplied by quantity, rounded at currency precision. Convert cost currency and sales UoM using the native ORM. Display the net unit minimum rounded upward at product-price precision. A separately posted negative, zero-cost line or native Sales global discount is allocated by positive net revenue; positive-margin products cannot subsidize a losing line. Combo parent and components are checked as one commercial group. Down payments are excluded. Negative Sales quantities are blocked; standard returns/credit notes are outside this addon. POS refunds require a linked original paid line, same product, company, currency, price and discount; server checks aggregate refund quantity.

## Frontend and offline limitations
Native manual POS price and line-discount UI handlers restore prior values on violation. Native additions/configurators and automatic repricing can leave an invalid draft; warning is shown on successful addition and checkout is blocked. Do not claim every third-party mutation is intercepted instantly. Standard pay, validateOrder and fast checkout paths are patched, with server-side validation at action_pos_order_paid and paid order writes. Offline uses existing standard POS cost data, which is visible to technically skilled browser users. A changed current server cost may reject an already collected offline payment on sync; reconcile manually, never delete pending orders. No atomic online reservation of cost or payment is provided. Direct SQL or external workflows outside Sales/POS are not covered. Multi-step edits to confirmed Sales orders may be blocked while temporarily inconsistent.

## Verification
`python tests/check_policy.py` and `node tests/check_policy.mjs` run independent allocation tests. Actual Odoo tests: `odoo -d TEST_DB -i ff_sale_cost_control --test-enable --test-tags /ff_sale_cost_control --stop-after-init`. Backend tests are included but not run here. Real browser, server installation, refund, combo, foreign currency, taxes, global discounts and third-party integrations remain unverified.

- [English guide](docs/USER_GUIDE_EN.md)
- [Arabic guide](docs/USER_GUIDE_AR.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)
- [Changelog](CHANGELOG.md)

## Upstream sources reviewed
- https://github.com/odoo/odoo/blob/20.0/addons/sale/models/sale_order.py
- https://github.com/odoo/odoo/blob/20.0/addons/sale/models/sale_order_line.py
- https://github.com/odoo/odoo/blob/20.0/addons/point_of_sale/models/pos_order.py
- https://github.com/odoo/odoo/blob/20.0/addons/point_of_sale/models/pos_order_line.py
- https://github.com/odoo/odoo/blob/20.0/addons/point_of_sale/static/src/app/services/pos_store.js
- https://github.com/odoo/odoo/blob/20.0/addons/point_of_sale/static/src/app/screens/product_screen/order_summary/order_summary.js

LGPL-3. See LICENSE and COPYING. No external service, telemetry or activation key.
