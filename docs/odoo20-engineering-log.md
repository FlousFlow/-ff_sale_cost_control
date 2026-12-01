# Odoo 20 Engineering Log

## 2026-12-01 — `ff_sale_cost_control` 20.0.0.20.0

- Finding: The `.19` training upgrade confirmed the cost-floor field and Sales view, but the server warning remained English. Odoo 20 loads runtime Python translations only from PO entries marked `odoo-python`; the shared strings had only the JavaScript marker.
- Change: Mark the shared and backend-only validation strings as Python translations in both PO and POT, and map the new Sale Order Line field label to Arabic.
- Validation: Re-upgrade training, run the module tests, and call the actual backend validation helper under `ar_001`; deploy production only after the error text is Arabic and the service is healthy.
- Deployment: The database change is only a computed informational field and inherited view. No sales, stock, accounting, tax, or payment records are rewritten.

## 2026-12-01 — `ff_sale_cost_control` 20.0.0.19.0

- Finding: The Arabic sales-cost rejection appeared in English because Python message entries in the PO/POT lacked Odoo's `odoo-python` extraction marker. Sales order lines also lacked a visible cost-floor column.
- Change: Add a read-only, currency-converted minimum sale price to the standard Sales order line list, visible only when company cost control is enabled. Keep confirmation validation authoritative and load the Arabic translation during the module upgrade.
- Validation: Unit tests cover the displayed floor and disabled setting; verify Arabic error wording and list rendering after upgrading training and production.
- Deployment: Training first, then production after training verification. No sale/accounting/tax records are changed by the field or view.

## 2026-12-01 — `ff_sale_cost_control` 20.0.0.18.0

- Finding: POS correctly allowed price entry and blocked payment below cost, but the Arabic warning mixed English unit-price labels into the Arabic body.
- Evidence: On training POS, product 30183 had cost floor SAR 15.074 (displayed SAR 15.08). Editing the draft line to SAR 10 raised no warning; pressing Pay displayed the warning and blocked payment. The selected line showed stock availability and minimum price together.
- Change: Build the browser warning labels explicitly from the active POS user's language; keep the existing server-side validation authoritative and retain pay-time-only client feedback.
- Validation: Confirmed the existing `.17` behavior in training UI. Recheck after upgrading `.18`, including the Arabic labels and that price entry remains unblocked until Pay. No payment/validation was completed.
- Deployment: Training first; back up production before upgrading. No production data is changed by this log entry.
