from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tools import float_compare, float_round
from .cost_policy import evaluate_groups


def unit_cost(product, company, currency, date, uom=None):
    # Narrow privilege elevation: read the actual cost only, never elevate sale writes.
    product = product.sudo().with_company(company)
    cost = product.standard_price
    if uom and product.uom_id != uom:
        cost = product.uom_id._compute_price(cost, uom)
    return product.cost_currency_id._convert(cost, currency, company,
                                             fields.Date.to_date(date), round=False)


def raise_violations(env, currency, groups, reduction):
    try:
        errors = evaluate_groups(groups, reduction, lambda a, b: float_compare(a, b, precision_rounding=currency.rounding))
    except ValueError:
        raise ValidationError(env._('Cannot validate the order cost. Check its prices and quantities.')) from None
    if errors:
        digits = max(currency.decimal_places, env['decimal.precision'].precision_get('Product Price'))
        lines = []
        for item in errors:
            minimum = float_round(item['minimum_unit'], precision_digits=digits, rounding_method='UP')
            lines.append(env._('%(product)s — Net unit price: %(net)s %(currency)s; Minimum net unit price: %(minimum)s %(currency)s',
                               product=item['label'], net=f"{item['net_unit']:.{digits}f}",
                               minimum=f"{minimum:.{digits}f}", currency=currency.name))
        raise ValidationError(env._('Cannot sell below cost. Correct the following lines (after discounts, excluding taxes):') + '\n' + '\n'.join(lines))
