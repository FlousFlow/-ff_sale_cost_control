# Odoo 20 Engineering Log

## 2026-12-01 — `ff_sale_cost_control` 20.0.0.18.0

- Finding: POS correctly allowed price entry and blocked payment below cost, but the Arabic warning mixed English unit-price labels into the Arabic body.
- Evidence: On training POS, product 30183 had cost floor SAR 15.074 (displayed SAR 15.08). Editing the draft line to SAR 10 raised no warning; pressing Pay displayed the warning and blocked payment. The selected line showed stock availability and minimum price together.
- Change: Build the browser warning labels explicitly from the active POS user's language; keep the existing server-side validation authoritative and retain pay-time-only client feedback.
- Validation: Confirmed the existing `.17` behavior in training UI. Recheck after upgrading `.18`, including the Arabic labels and that price entry remains unblocked until Pay. No payment/validation was completed.
- Deployment: Training first; back up production before upgrading. No production data is changed by this log entry.
