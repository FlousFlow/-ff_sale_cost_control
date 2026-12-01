from odoo import Command
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestSaleCost(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.ff_sale_cost_guard = True
        cls.customer = cls.env['res.partner'].create({'name': 'Cost Guard Test'})
        cls.product = cls.env['product.product'].create({'name': 'Test item', 'type': 'service', 'standard_price': 100, 'list_price': 150, 'taxes_id': [Command.clear()]})

    def order(self, price, discount=0):
        return self.env['sale.order'].create({'partner_id': self.customer.id, 'order_line': [Command.create({'product_id': self.product.id, 'product_uom_qty': 1, 'price_unit': price, 'discount': discount, 'tax_ids': [Command.clear()]})]})

    def test_below_cost(self):
        order = self.order(99)
        with self.assertRaises(ValidationError), self.cr.savepoint():
            order.action_confirm()
        self.assertEqual(order.state, 'draft')

    def test_equal_cost(self):
        self.order(100).action_confirm()

    def test_minimum_sale_price_is_visible_as_cost_floor(self):
        order = self.order(150)
        self.assertEqual(order.order_line.ff_minimum_sale_price, 100.0)

    def test_minimum_sale_price_hides_when_guard_is_disabled(self):
        order = self.order(150)
        self.company.ff_sale_cost_guard = False
        self.assertEqual(order.order_line.ff_minimum_sale_price, 0.0)

    def test_discount(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.order(150, 40).action_confirm()
        self.order(150, 20).action_confirm()

    def test_confirmed_order_edit(self):
        order = self.order(120)
        order.action_confirm()
        with self.assertRaises(ValidationError), self.cr.savepoint():
            order.order_line.write({'price_unit': 90})

    def test_disabled(self):
        self.company.ff_sale_cost_guard = False
        self.order(90).action_confirm()
