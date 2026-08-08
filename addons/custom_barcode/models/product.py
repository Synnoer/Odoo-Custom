# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def action_open_barcode_scan_product(self):
        """Open barcode scanner wizard to scan and assign barcode to this product template."""
        self.ensure_one()
        return {
            'name': _('Scan Barcode — %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'barcode.scan.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_scan_mode': 'product',
                'default_product_tmpl_id': self.id,
            },
        }


class ProductProduct(models.Model):
    _inherit = 'product.product'

    def action_open_barcode_scan_product(self):
        """Open barcode scanner wizard to scan and assign barcode to this product variant."""
        self.ensure_one()
        return {
            'name': _('Scan Barcode — %s') % self.display_name,
            'type': 'ir.actions.act_window',
            'res_model': 'barcode.scan.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_scan_mode': 'product',
                'default_product_variant_id': self.id,
                'default_product_tmpl_id': self.product_tmpl_id.id,
            },
        }
