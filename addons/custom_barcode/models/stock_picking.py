# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    # ─────────────────────────────────────────────────────────────────────────
    # Actions
    # ─────────────────────────────────────────────────────────────────────────

    def action_open_barcode_scan(self):
        """Open the barcode scan wizard for this picking."""
        self.ensure_one()
        return {
            'name': _('Scan Barcodes — %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'barcode.scan.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_picking_id': self.id,
                'default_scan_mode': 'picking',
                'default_location_id': self.location_id.id,
                'default_location_dest_id': self.location_dest_id.id,
            },
        }

    # ─────────────────────────────────────────────────────────────────────────
    # Barcode scan RPC method (called from JS and from wizard)
    # ─────────────────────────────────────────────────────────────────────────

    def action_scan_barcode(self, barcode):
        """
        Process a scanned barcode for this picking.

        Resolution order:
        1. product.product.barcode  (variant level)
        2. product.template.barcode (template level → first variant)

        Returns a dict with keys:
            success (bool), message (str), product_id (int|False),
            product_name (str), qty_done (float), action ('created'|'updated')
        """
        self.ensure_one()

        if not barcode:
            return {'success': False, 'message': _('Empty barcode.')}

        # --- locate product ------------------------------------------------
        product = self._find_product_by_barcode(barcode)
        if not product:
            return {
                'success': False,
                'message': _('No product found for barcode: %s') % barcode,
                'barcode': barcode,
            }

        # --- find or create move line --------------------------------------
        existing_line = self.move_line_ids.filtered(
            lambda l: l.product_id == product and not l.lot_id
        )

        if existing_line:
            line = existing_line[0]
            line.quantity += 1
            return {
                'success': True,
                'message': _('Updated: %s  ✕  %.0f') % (product.display_name, line.quantity),
                'product_id': product.id,
                'product_name': product.display_name,
                'qty_done': line.quantity,
                'action': 'updated',
            }

        # No existing line → create one, linking to a matching move if found
        move = self.move_ids.filtered(
            lambda m: m.product_id == product and m.state not in ('done', 'cancel')
        )
        vals = {
            'picking_id': self.id,
            'product_id': product.id,
            'product_uom_id': product.uom_id.id,
            'quantity': 1.0,
            'location_id': self.location_id.id,
            'location_dest_id': self.location_dest_id.id,
        }
        if move:
            vals['move_id'] = move[0].id

        self.env['stock.move.line'].create(vals)
        return {
            'success': True,
            'message': _('Added: %s') % product.display_name,
            'product_id': product.id,
            'product_name': product.display_name,
            'qty_done': 1.0,
            'action': 'created',
        }

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    @api.model
    def _find_product_by_barcode(self, barcode):
        """Return the first product.product matching *barcode*, or False."""
        product = self.env['product.product'].search(
            [('barcode', '=', barcode)], limit=1
        )
        if not product:
            tmpl = self.env['product.template'].search(
                [('barcode', '=', barcode)], limit=1
            )
            if tmpl:
                product = tmpl.product_variant_ids[:1]
        return product or False
