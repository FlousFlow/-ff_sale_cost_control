from odoo import api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    ff_sale_cost_guard = fields.Boolean(string='Prevent Sales below cost', default=True)
    ff_pos_cost_guard = fields.Boolean(string='Prevent POS sales below cost', default=True)


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    ff_sale_cost_guard = fields.Boolean(related='company_id.ff_sale_cost_guard', readonly=False)
    ff_pos_cost_guard = fields.Boolean(related='company_id.ff_pos_cost_guard', readonly=False)


class PosConfig(models.Model):
    _inherit = 'pos.config'

    ff_pos_cost_guard = fields.Boolean(related='company_id.ff_pos_cost_guard')

    @api.model
    def _load_pos_data_fields(self, config):
        result = super()._load_pos_data_fields(config)
        return list(dict.fromkeys([*result, 'ff_pos_cost_guard'])) if result else result
