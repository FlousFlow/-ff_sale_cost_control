/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { onWillStart } from "@odoo/owl";
import { PosOrderlineStockAvailability } from "@ff_pos_stock_availability/app/orderline_stock_availability";
import { useService } from "@web/core/utils/hooks";
import { useTrackedAsync } from "@point_of_sale/app/hooks/hooks";

patch(PosOrderlineStockAvailability.prototype, {
    setup() {
        super.setup(...arguments);
        this.orm = useService("orm");
        this.costFloorInfo = useTrackedAsync(
            (sessionId, productId, packagingQty) => this.orm.call(
                "pos.session", "ff_get_product_cost_floor", [sessionId, productId, packagingQty]
            ),
            { keepLast: true }
        );
        const loadCostFloor = async () => {
            const line = this.props.line;
            const factor = line.ff_packaging_qty > 0 ? line.ff_packaging_qty : 1;
            await this.costFloorInfo.call(this.pos.session.id, line.product_id.id, factor);
        };
        onWillStart(loadCostFloor);
    },

    get minimumUnitCost() {
        const line = this.props.line;
        const product = line.product_id;
        if (!this.pos.config.ff_pos_cost_guard || !product || product.type === "combo") {
            return null;
        }
        // The server converts company cost to the active POS currency and applies
        // the selected commercial package factor before returning this value.
        const cost = this.costFloorInfo.result;
        if (!Number.isFinite(cost) || cost < 0) return null;
        const digits = this.pos.currency.decimal_places ?? 2;
        const minimum = Math.ceil((cost - Number.EPSILON) * 10 ** digits) / 10 ** digits;
        return this.pos.formatCurrency(minimum);
    },
});
