"""Pure allocation logic shared conceptually with the POS browser implementation."""
from math import isfinite


def evaluate_groups(groups, reduction, compare):
    """Allocate an order-level reduction by positive net revenue.

    Groups are dictionaries with key, label, quantity, revenue, cost. Combo
    groups use the sum of the actual components' costs and their revenue.
    A reduction is always a nonnegative amount, excluding tax.
    compare(a, b) is the caller's currency precision comparison.
    """
    if not isfinite(reduction) or reduction < 0:
        raise ValueError('Invalid reduction')
    for row in groups:
        if any(not isfinite(row[k]) for k in ('quantity', 'revenue', 'cost')) or row['quantity'] <= 0:
            raise ValueError('Invalid cost-control inputs')
    base = sum(max(row['revenue'], 0) for row in groups)
    factor = max(0.0, 1 - reduction / base) if base else 0.0
    violations = []
    for row in groups:
        net = row['revenue'] - reduction * max(row['revenue'], 0) / base if base else row['revenue']
        if compare(net, row['cost']) < 0:
            violations.append({**row, 'net_unit': net / row['quantity'],
                               'minimum_unit': row['cost'] / row['quantity'],
                               'required_before_order_discount': row['cost'] / row['quantity'] / factor if factor else None})
    if not groups and reduction:
        raise ValueError('Reduction without sale')
    return violations
