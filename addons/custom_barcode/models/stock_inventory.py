# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class StockQuant(models.Model):
    """
    Extend stock.quant (the Inventory Adjustment model in Odoo 17+) with
    barcode scanning support.

    In Odoo 17 the old stock.inventory model was removed; physical counts
    are now done directly on stock.quant via the 'Inventory Adjustments' menu.
    """
    _inherit = 'stock.quant'

    # ─────────────────────────────────────────────────────────────────────────
    # Action — open wizard
    # ─────────────────────────────────────────────────────────────────────────

    def action_open_barcode_scan_inventory(self):
        """Open the barcode scan wizard in inventory mode."""
        ctx = dict(self._context, default_scan_mode='inventory')
        # Pre-fill location from current quant context when available
        if self._context.get('default_location_id'):
            ctx['default_location_id'] = self._context['default_location_id']
        return {
            'name': _('Scan Barcodes — Inventory Adjustment'),
            'type': 'ir.actions.act_window',
            'res_model': 'barcode.scan.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': ctx,
        }

    # ─────────────────────────────────────────────────────────────────────────
    # Barcode scan RPC method (called from wizard and JS)
    # ─────────────────────────────────────────────────────────────────────────

    @api.model
    def action_scan_barcode_inventory(self, barcode, location_id=None):
        """
        Process a scanned barcode for inventory adjustment.

        Finds or creates a stock.quant for the product at *location_id*.
        Increments inventory_quantity by 1 on each scan.

        Returns a dict with keys:
            success (bool), message (str), product_id (int|False),
            product_name (str), inventory_quantity (float),
            action ('created'|'updated')
        """
        if not barcode:
            return {'success': False, 'message': _('Empty barcode.')}

        # --- locate product -------------------------------------------------
        product = self._barcode_find_product(barcode)
        if not product:
            return {
                'success': False,
                'message': _('No product found for barcode: %s') % barcode,
                'barcode': barcode,
            }

        # --- resolve location -----------------------------------------------
        location = self._barcode_resolve_location(location_id)
        if not location:
            return {
                'success': False,
                'message': _('No internal stock location available. Please select a location.'),
            }

        # --- find or create quant ------------------------------------------
        quant = self.search([
            ('product_id', '=', product.id),
            ('location_id', '=', location.id),
            ('lot_id', '=', False),
        ], limit=1)

        if quant:
            new_qty = (quant.inventory_quantity or 0.0) + 1.0
            quant.write({
                'inventory_quantity': new_qty,
                'inventory_date': fields.Datetime.now(),
                'user_id': self.env.uid,
            })
            return {
                'success': True,
                'message': _('Updated: %s  ✕  %.0f  @ %s') % (
                    product.display_name, new_qty, location.display_name
                ),
                'product_id': product.id,
                'product_name': product.display_name,
                'inventory_quantity': new_qty,
                'action': 'updated',
            }

        # Quant doesn't exist yet → create
        new_quant = self.create({
            'product_id': product.id,
            'location_id': location.id,
            'inventory_quantity': 1.0,
            'inventory_date': fields.Datetime.now(),
            'user_id': self.env.uid,
        })
        return {
            'success': True,
            'message': _('Added: %s  @ %s') % (product.display_name, location.display_name),
            'product_id': product.id,
            'product_name': product.display_name,
            'inventory_quantity': 1.0,
            'action': 'created',
        }

    # ─────────────────────────────────────────────────────────────────────────
    # Private helpers
    # ─────────────────────────────────────────────────────────────────────────

    @api.model
    def _barcode_find_product(self, barcode):
        """Return product.product for *barcode*, checking variant then template."""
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

    @api.model
    def _barcode_resolve_location(self, location_id):
        """Resolve a location from an ID or fall back to first internal location."""
        if location_id:
            loc = self.env['stock.location'].browse(location_id)
            if loc.exists() and loc.usage == 'internal':
                return loc
        # Fallback: first active internal location
        return self.env['stock.location'].search(
            [('usage', '=', 'internal'), ('active', '=', True)], limit=1
        )
