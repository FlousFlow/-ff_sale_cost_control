# User guide
1. Install on Odoo 20 Community staging; sync existing POS orders first.
2. As an administrator open Point of Sale > Configuration > Settings > Pricing, and set Prevent Sales below cost / Prevent POS sales below cost independently. Save and safely reload POS. Settings affect the current company, not just one terminal.
3. Sales: prepare a quotation, confirm. If any line violates the minimum, correct the net price or discount and confirm again.
4. POS: add products; manual price and discount attempts that cause a loss show a warning and restore the previous value. A product added by automatic pricing can remain in draft; correct it before payment. The checkout dialog lists the minimum net price.
5. Example: cost 100, selling price 150 with 40% discount gives 90, so it is rejected. Selling at 100 is allowed. The minimum is before tax and after all allocated discounts.
6. Use native linked POS refunds, not negative manual sale quantities. For Sales use standard return/credit-note procedures. Bundles and reductions must be verified on the exact client build.
7. Offline: local cost can be stale. If synchronization rejects an already paid order, preserve the pending order and reconcile with the administrator. Do not clear browser storage. No online payment reservation is implemented.
8. No per-sale manager bypass. Only authorized settings changes can disable the company control. Cost data is already loaded by standard POS; this addon is not a cost-confidentiality mechanism.

Support: support@flousflow.com. Send version, Odoo commit, redacted error, currency/UoM, tax and discount configuration.
