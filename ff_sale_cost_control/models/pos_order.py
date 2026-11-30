from odoo import api, models
from odoo.exceptions import ValidationError
from odoo.tools import float_compare
from .common import unit_cost, raise_violations


class PosOrder(models.Model):
    _inherit = 'pos.order'

    def _ff_check_pos_cost(self):
        for order in self:
            if not order.company_id.ff_pos_cost_guard:
                continue
            groups = {}
            reduction = 0.0
            # Recompute from authoritative ORM data, not the subtotal sent by the browser.
            base_lines = order.lines._prepare_base_lines_for_taxes_computation()
            tax = order.env['account.tax']
            tax._add_tax_details_in_base_lines(base_lines, order.company_id)
            tax._round_base_lines_tax_details(base_lines, order.company_id)
            sign = -1 if order.is_refund_or_negative() else 1
            for base in base_lines:
                line = base['record']
                qty = line.qty
                revenue = sign * base['tax_details']['total_excluded_currency']
                if qty < 0:
                    original = line.refunded_orderline_id
                    # An actual refund must reference a paid original, with matching product and terms.
                    if (not original or original.qty <= 0 or original.order_id.state not in ('paid', 'done', 'invoiced')
                            or original.product_id != line.product_id or original.company_id != order.company_id
                            or original.currency_id != order.currency_id
                            or float_compare(original.price_unit, line.price_unit, precision_digits=8)
                            or float_compare(original.discount, line.discount, precision_digits=8)):
                        raise ValidationError(self.env._('Refunds must reference the original paid sale with the same product, price and discount.'))
                    refunded = sum(abs(l.qty) for l in original.refund_orderline_ids if l.order_id.state != 'cancel')
                    if float_compare(refunded, original.qty, precision_digits=8) > 0:
                        raise ValidationError(self.env._('The refund exceeds the original sold quantity.'))
                    continue
                if not qty:
                    continue
                parent = line.combo_parent_id or line
                if line.combo_parent_id and (parent.order_id != order or parent.product_id.type != 'combo' or not line.combo_item_id):
                    raise ValidationError(self.env._('Cannot validate the cost of an incomplete combo.'))
                key = parent.id
                row = groups.setdefault(key, dict(key=key, label=parent.product_id.display_name,
                    quantity=parent.qty, revenue=0.0, cost=0.0))
                if line.product_id.type == 'combo':
                    if not line.combo_line_ids:
                        raise ValidationError(self.env._('Cannot validate the cost of an incomplete combo.'))
                    cost = 0.0
                else:
                    cost = unit_cost(line.product_id, order.company_id, order.currency_id, order.date_order, line.product_uom_id) * qty
                if revenue < 0 and not line.combo_parent_id:
                    if cost > 0 or line.product_id.type == 'combo':
                        raise ValidationError(self.env._('A product with a cost cannot have a negative selling price: %s', line.product_id.display_name))
                    reduction -= revenue
                    groups.pop(key, None)
                    continue
                row['revenue'] += revenue
                row['cost'] += cost
            raise_violations(order.env, order.currency_id, list(groups.values()), reduction)

    def action_pos_order_paid(self):
        self._ff_check_pos_cost()
        return super().action_pos_order_paid()

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        orders.filtered(lambda o: o.state in ('paid', 'done', 'invoiced'))._ff_check_pos_cost()
        return orders

    def write(self, vals):
        result = super().write(vals)
        if vals.get('state') == 'paid' or set(vals) & {'lines', 'fiscal_position_id', 'pricelist_id'}:
            self.filtered(lambda o: o.state in ('paid', 'done', 'invoiced'))._ff_check_pos_cost()
        return result
