/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { OrderSummary } from "@point_of_sale/app/screens/product_screen/order_summary/order_summary";
import { evaluateGroups } from "./cost_policy";

function orderViolation(pos, order) {
    if (!pos.config.ff_pos_cost_guard || !order) return null;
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
            const cost = product.type === "combo" ? 0 : product.standard_price * qty;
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
                    return _t("A product with a cost cannot have a negative selling price: %s", product.display_name);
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
        const fmt = n => n.toFixed(digits) + " " + order.currency.name;
        const minimum = n => fmt(Math.ceil((n - Number.EPSILON) * 10 ** digits) / 10 ** digits);
        return [_t("Cannot sell below cost. Correct the following lines (after discounts, excluding taxes):"),
            ...violations.map(row => _t("%s — Net unit price: %s; Minimum net unit price: %s", row.label, fmt(row.netUnit), minimum(row.minimumUnit)))].join("\n");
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
    async setDiscountFromUI(line, val) {
        if (!this.config.ff_pos_cost_guard) return super.setDiscountFromUI(...arguments);
        const lines = [line, ...line.combo_line_ids];
        const previous = lines.map(l => [l, l.discount]);
        const result = await super.setDiscountFromUI(...arguments);
        if (block(this, line.order_id, false)) {
            for (const [l, discount] of previous) l.setDiscount(discount);
        }
        return result;
    },
    async addLineToOrder(vals, order, opts = {}, configure = true) {
        const result = await super.addLineToOrder(...arguments);
        // Keep native merges/configurators intact: an invalid draft is highlighted,
        // and all standard checkout entry points are blocked until corrected.
        if (result) block(this, order, false);
        return result;
    },
});

patch(OrderSummary.prototype, {
    async setLinePrice(line, price) {
        if (!this.pos.config.ff_pos_cost_guard) return super.setLinePrice(...arguments);
        const previous = { price: line.price_unit, type: line.price_type, qty: line.qty };
        const result = await super.setLinePrice(...arguments);
        if (block(this.pos, line.order_id, false)) {
            if (line.qty !== previous.qty) line.setQuantity(previous.qty, true);
            line.setUnitPrice(previous.price);
            line.price_type = previous.type;
        }
        return result;
    },
});
