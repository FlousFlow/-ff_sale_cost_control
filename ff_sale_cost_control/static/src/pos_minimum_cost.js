/** @odoo-module **/
import { Component, onWillStart, t, useProps } from "@odoo/owl";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { useTrackedAsync } from "@point_of_sale/app/hooks/hooks";
import { useService } from "@web/core/utils/hooks";
import { Orderline } from "@point_of_sale/app/components/orderline/orderline";
import { patch } from "@web/core/utils/patch";

export class PosOrderlineMinimumCost extends Component {
    static template = "ff_sale_cost_control.OrderlineMinimumCost";
    props = useProps({ line: t.object() });

    setup() {
        this.pos = usePos();
        this.orm = useService("orm");
        this.costFloorInfo = useTrackedAsync(
            (sessionId, productId, packagingQty) => this.orm.call(
                "pos.session", "ff_get_product_cost_floor", [sessionId, productId, packagingQty]
            ),
            { keepLast: true }
        );
        onWillStart(async () => {
            const line = this.props.line;
            const factor = line.ff_packaging_qty > 0 ? line.ff_packaging_qty : 1;
            await this.costFloorInfo.call(this.pos.session.id, line.product_id.id, factor);
        });
    }

    get minimumLabel() {
        const language = this.pos.user?.lang || document.documentElement.lang || "en";
        return language.startsWith("ar") ? "أقل سعر بيع:" : "Minimum sale price:";
    }

    get minimumCost() {
        if (!this.pos.config.ff_pos_cost_guard || this.props.line.product_id.type === "combo") {
            return null;
        }
        const cost = this.costFloorInfo.result;
        if (!Number.isFinite(cost) || cost < 0) return null;
        const digits = this.pos.currency.decimal_places ?? 2;
        const roundedUp = Math.ceil((cost - Number.EPSILON) * 10 ** digits) / 10 ** digits;
        return this.pos.formatCurrency(roundedUp);
    }
}

patch(Orderline, {
    components: {
        ...Orderline.components,
        PosOrderlineMinimumCost,
    },
});
