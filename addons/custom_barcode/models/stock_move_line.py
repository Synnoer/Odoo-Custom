# -*- coding: utf-8 -*-
from odoo import models, fields, api


class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    barcode_display_name = fields.Char(
        compute='_compute_barcode_display_name',
        string='Barcode Label',
        store=False,
    )

    @api.depends('product_id', 'lot_id')
    def _compute_barcode_display_name(self):
        for line in self:
            parts = [line.product_id.display_name or '']
            if line.lot_id:
                parts.append('[%s]' % line.lot_id.name)
            line.barcode_display_name = ' '.join(filter(None, parts))
