/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { evaluateGroups, packagedUnitCost } from "./cost_policy";

function orderViolation(pos, order) {
    if (!pos.config.ff_pos_cost_guard || !order) return null;
    const language = pos.user?.lang || document.documentElement.lang || "en";
    const isArabic = language.startsWith("ar");
    const groups = new Map();
    let reduction = 0;
    try {
        for (const line of order.lines) {
            const qty = line.qty;
            const product = line.product_id;
            if (qty < 0) {
                const original = line.refunded_orderline_id;
                if (!original || original.product_id.id !== product.id ||
                    original.price_unit !== line.price_unit || original.discount !== line.discount) {
                    return _t("Refunds must reference the original paid sale with the same product, price and discount.");
                }
                continue;
            }
            if (!qty) continue;
            const parent = line.combo_parent_id || line;
            const packagingQty = line.ff_packaging_qty > 0 ? line.ff_packaging_qty : 1;
            const cost = product.type === "combo" ? 0 : packagedUnitCost(product.standard_price, packagingQty) * qty;
            const revenue = line.priceExcl;
            if (!Number.isFinite(cost) || !Number.isFinite(revenue)) throw new Error("Missing cost data");
            if (line.combo_parent_id && (parent.product_id.type !== "combo" || !line.combo_item_id)) {
                return _t("Cannot validate the cost of an incomplete combo.");
            }
            if (product.type === "combo" && !line.combo_line_ids.length) {
                return _t("Cannot validate the cost of an incomplete combo.");
            }
            if (revenue < 0 && !line.combo_parent_id) {
                if (cost > 0 || product.type === "combo") {
                    return `${_t("A product with a cost cannot have a negative selling price:")} ${product.display_name}`;
                }
                reduction -= revenue;
                continue;
            }
            const row = groups.get(parent.uuid) || {
                label: parent.product_id.display_name, quantity: parent.qty, revenue: 0, cost: 0,
            };
            row.revenue += revenue;
            row.cost += cost;
            groups.set(parent.uuid, row);
        }
        const violations = evaluateGroups([...groups.values()], reduction, n => order.currency.round(n));
        if (!violations.length) return null;
        // Round the displayed minimum upwards at the configured unit-price precision.
        const dp = pos.models["decimal.precision"].find(p => p.name === "Product Price");
        const digits = Math.min(12, Math.max(dp?.digits ?? 2, order.currency.decimal_places ?? 2));
        const fmt = n => `${n.toFixed(digits)} ${order.currency.name}`;
        const minimum = n => fmt(Math.ceil((n - Number.EPSILON) * 10 ** digits) / 10 ** digits);
        const heading = isArabic
            ? "لا يمكن البيع بأقل من التكلفة. صحح البنود التالية (بعد الخصومات وقبل الضرائب):"
            : _t("Cannot sell below cost. Correct the following lines (after discounts, excluding taxes):");
        const netLabel = isArabic ? "صافي سعر الوحدة" : _t("Net unit price");
        const minimumLabel = isArabic ? "الحد الأدنى لصافي سعر الوحدة" : _t("Minimum net unit price");
        return [heading,
            ...violations.map(row => `${row.label} — ${netLabel}: ${fmt(row.netUnit)}؛ ${minimumLabel}: ${minimum(row.minimumUnit)}`)].join("\n");
    } catch {
        return _t("Cannot validate the order cost. Check its prices and quantities.");
    }
}

function block(pos, order, modal = true) {
    const message = orderViolation(pos, order);
    if (!message) return false;
    if (modal) {
        pos.dialog.add(AlertDialog, { title: _t("Minimum Sale Price"), body: message });
    } else {
        pos.notification.add(message, { type: "warning" });
    }
    return true;
}

patch(PosStore.prototype, {
    async pay() {
        if (block(this, this.getOrder())) return;
        return super.pay(...arguments);
    },
    async validateOrder(args = {}) {
        if (block(this, args.order || this.getOrder())) return false;
        return super.validateOrder(...arguments);
    },
    async validateOrderFast() {
        if (block(this, this.getOrder())) return;
        return super.validateOrderFast(...arguments);
    },
});
