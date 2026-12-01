# Sale Price Cost Control — 20.0.0.16.0 (Beta)

Odoo 20 Community addon by Flous Flow. Depends on `sale` and `point_of_sale`. No core modifications. Install on a staging database only until all release gates pass.

## Installation
Copy this directory to a custom addons path, restart Odoo, update the Apps list and install **Sale Price Cost Control**. Both company-level controls default to enabled. Administrators can change them under Point of Sale > Configuration > Settings > Pricing. Sync outstanding POS orders before installing, changing settings or upgrading.

## Policy
Compare tax-exclusive net line totals to standard variant cost multiplied by quantity, rounded at currency precision. Convert cost currency and sales UoM using the native ORM. Display the net unit minimum rounded upward at product-price precision. A separately posted negative, zero-cost line or native Sales global discount is allocated by positive net revenue; positive-margin products cannot subsidize a losing line. Combo parent and components are checked as one commercial group. Down payments are excluded. Negative Sales quantities are blocked; standard returns/credit notes are outside this addon. POS refunds require a linked original paid line, same product, company, currency, price and discount; server checks aggregate refund quantity.

## Frontend and offline limitations
POS price and discount edits remain available while the cashier prepares the order. The below-cost check is shown when the cashier starts payment, and the server rechecks before marking the POS order paid. The selected order line also displays the rounded-up minimum price beside live availability; for commercial packaging, it multiplies base-unit cost by the configured package quantity. This display uses the product cost already loaded in the POS client and is visible to technically skilled browser users. Do not claim every third-party mutation is intercepted instantly. Offline uses existing standard POS cost data; a changed current server cost may reject an already collected offline payment on sync. Reconcile manually and never delete pending orders. No atomic online reservation of cost or payment is provided. Direct SQL or external workflows outside Sales/POS are not covered. Multi-step edits to confirmed Sales orders may be blocked while temporarily inconsistent.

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
