from pathlib import Path
import importlib.util
import unittest
from decimal import Decimal, ROUND_HALF_UP

spec = importlib.util.spec_from_file_location('policy', Path(__file__).resolve().parents[1] / 'models/cost_policy.py')
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)


def compare(a, b):
    rounded = lambda n: Decimal(str(n)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return (rounded(a) > rounded(b)) - (rounded(a) < rounded(b))


class PolicyTests(unittest.TestCase):
    def row(self, revenue, cost=100, quantity=1):
        return dict(key=1, label='Test', revenue=revenue, cost=cost, quantity=quantity)

    def test_at_cost(self):
        self.assertEqual(policy.evaluate_groups([self.row(100)], 0, compare), [])

    def test_loss(self):
        self.assertEqual(policy.evaluate_groups([self.row(90)], 0, compare)[0]['minimum_unit'], 100)

    def test_order_discount(self):
        self.assertEqual(len(policy.evaluate_groups([self.row(150), self.row(120)], 60, compare)), 1)

    def test_no_cross_subsidy(self):
        self.assertEqual(len(policy.evaluate_groups([self.row(90), self.row(500)], 0, compare)), 1)

    def test_multiple_quantity(self):
        self.assertEqual(policy.evaluate_groups([self.row(180, 200, 2)], 0, compare)[0]['minimum_unit'], 100)

    def test_empty_discount(self):
        with self.assertRaises(ValueError): policy.evaluate_groups([], 1, compare)

    def test_invalid_data(self):
        with self.assertRaises(ValueError): policy.evaluate_groups([self.row(float('nan'))], 0, compare)

    def test_free_product(self):
        self.assertEqual(policy.evaluate_groups([self.row(0, 0)], 0, compare), [])

if __name__ == '__main__': unittest.main()
