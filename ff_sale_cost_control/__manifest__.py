{
    'name': 'Sale Price Cost Control',
    'summary': 'Prevent sales below product cost in Sales and Point of Sale',
    'version': '20.0.0.20.0',
    'category': 'Sales/Point of Sale',
    'author': 'Flous Flow',
    'website': 'https://flousflow.com',
    'support': 'support@flousflow.com',
    'license': 'LGPL-3',
    'depends': ['sale', 'point_of_sale', 'ff_pos_stock_availability'],
    'data': [
        'views/res_config_settings_views.xml',
        'views/sale_order_views.xml',
    ],
    'assets': {'point_of_sale._assets_pos': [
        'ff_sale_cost_control/static/src/cost_policy.js',
        'ff_sale_cost_control/static/src/pos_cost_control.js',
        'ff_sale_cost_control/static/src/pos_minimum_cost.js',
        'ff_sale_cost_control/static/src/pos_minimum_cost.xml',
    ]},
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
}
