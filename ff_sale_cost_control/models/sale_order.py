from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import float_round
from .common import unit_cost, raise_violations


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _ff_check_sale_cost(self):
        for order in self:
            if not order.company_id.ff_sale_cost_guard:
                continue
            groups = {}
            reduction = 0.0
            lines = order.order_line.filtered(lambda l: not l.display_type and not l.is_downpayment and l.product_id)
            for line in lines:
                qty = line.product_uom_qty
                revenue = line.price_subtotal
                if line._is_global_discount() and revenue < 0 and not unit_cost(
                        line.product_id, order.company_id, order.currency_id, order.date_order, line.product_uom_id):
                    reduction -= revenue
                    continue
                if qty < 0:
                    raise ValidationError(self.env._('Negative sale quantities are not supported by cost control. Use the standard return or credit note workflow.'))
                if not qty:
                    continue
                # Combo parent and components are assessed as a single commercial bundle.
                parent = line.linked_line_id if line.combo_item_id else line
                if line.combo_item_id and (not parent or parent not in lines or parent.product_id.type != 'combo'):
                    raise ValidationError(self.env._('Cannot validate the cost of an incomplete combo.'))
                key = parent.id
                row = groups.setdefault(key, dict(key=key, label=parent.product_id.display_name,
                    quantity=parent.product_uom_qty, revenue=0.0, cost=0.0))
                if line.product_id.type == 'combo':
                    if not lines.filtered(lambda l: l.combo_item_id and l.linked_line_id == line):
                        raise ValidationError(self.env._('Cannot validate the cost of an incomplete combo.'))
                    cost = 0.0
                else:
                    cost = unit_cost(line.product_id, order.company_id, order.currency_id, order.date_order, line.product_uom_id) * qty
                if revenue < 0 and not line.combo_item_id:
                    if cost > 0 or line.product_id.type == 'combo':
                        raise ValidationError(self.env._('A product with a cost cannot have a negative selling price: %s', line.product_id.display_name))
                    reduction -= revenue
                    groups.pop(key, None)
                    continue
                row['revenue'] += revenue
                row['cost'] += cost
            raise_violations(order.env, order.currency_id, list(groups.values()), reduction)

    def action_confirm(self):
        self._ff_check_sale_cost()
        return super().action_confirm()

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        orders.filtered(lambda o: o.state == 'sale')._ff_check_sale_cost()
        return orders

    def write(self, vals):
        result = super().write(vals)
        if set(vals) & {'state', 'order_line', 'company_id', 'currency_id', 'date_order', 'partner_id', 'fiscal_position_id', 'pricelist_id'}:
            self.filtered(lambda o: o.state == 'sale')._ff_check_sale_cost()
        return result


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    ff_minimum_sale_price = fields.Monetary(
        string='Minimum Sale Price',
        currency_field='currency_id',
        compute='_compute_ff_minimum_sale_price',
    )

    @api.depends(
        'product_id', 'product_uom_id', 'display_type', 'company_id', 'currency_id',
        'order_id.date_order', 'order_id.company_id.ff_sale_cost_guard',
    )
    def _compute_ff_minimum_sale_price(self):
        for line in self:
            if (line.display_type or not line.product_id or not line.company_id
                    or not line.company_id.ff_sale_cost_guard):
                line.ff_minimum_sale_price = 0.0
                continue
            date = line.order_id.date_order or fields.Date.context_today(line)
            cost = unit_cost(
                line.product_id,
                line.company_id,
                line.currency_id,
                date,
                line.product_uom_id,
            )
            line.ff_minimum_sale_price = float_round(
                cost,
                precision_rounding=line.currency_id.rounding,
                rounding_method='UP',
            )

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines.order_id.filtered(lambda o: o.state == 'sale')._ff_check_sale_cost()
        return lines

    def write(self, vals):
        orders = self.order_id
        result = super().write(vals)
        if set(vals) & {'price_unit', 'discount', 'product_id', 'product_uom_id', 'product_uom_qty', 'tax_ids', 'order_id', 'extra_tax_data', 'linked_line_id', 'combo_item_id', 'is_downpayment', 'display_type'}:
            (orders | self.order_id).filtered(lambda o: o.state == 'sale')._ff_check_sale_cost()
        return result

    def unlink(self):
        orders = self.order_id
        result = super().unlink()
        orders.exists().filtered(lambda o: o.state == 'sale')._ff_check_sale_cost()
        return result
