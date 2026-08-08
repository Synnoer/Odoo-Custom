# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class BarcodeScanWizard(models.TransientModel):
    """
    Central barcode scanning wizard.

    Used for both Stock Picking and Inventory Adjustment modes.
    A USB / keyboard barcode reader fires keydown events that the JS
    barcode_handler collects into a string and submits by clicking the
    hidden 'Scan' trigger button.
    """
    _name = 'barcode.scan.wizard'
    _description = 'Barcode Scan Wizard'

    # ── Header ───────────────────────────────────────────────────────────────
    # ── Header ───────────────────────────────────────────────────────────────
    scan_mode = fields.Selection(
        selection=[
            ('picking', 'Stock Picking'),
            ('inventory', 'Inventory Adjustment'),
            ('product', 'Product Barcode Assignment'),
        ],
        string='Mode',
        required=True,
        default='picking',
    )
    picking_id = fields.Many2one(
        'stock.picking',
        string='Stock Picking',
        ondelete='cascade',
    )
    product_tmpl_id = fields.Many2one(
        'product.template',
        string='Product Template',
        ondelete='cascade',
    )
    product_variant_id = fields.Many2one(
        'product.product',
        string='Product Variant',
        ondelete='cascade',
    )
    location_id = fields.Many2one(
        'stock.location',
        string='Location',
        domain=[('usage', '=', 'internal')],
    )
    location_dest_id = fields.Many2one(
        'stock.location',
        string='Destination Location',
    )

    # ── Scan input ───────────────────────────────────────────────────────────
    barcode_input = fields.Char(
        string='Barcode',
        help='Scan or type a barcode then press Enter / click Scan.',
    )

    # ── Result feedback ───────────────────────────────────────────────────────
    last_product_id = fields.Many2one(
        'product.product',
        string='Last Scanned Product',
        readonly=True,
    )
    last_message = fields.Char(string='Result', readonly=True)
    last_success = fields.Boolean(string='Success', readonly=True, default=True)

    # ── Scanned lines (transient summary) ────────────────────────────────────
    scan_line_ids = fields.One2many(
        'barcode.scan.wizard.line',
        'wizard_id',
        string='Scanned Items',
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Computed / display
    # ─────────────────────────────────────────────────────────────────────────

    picking_name = fields.Char(related='picking_id.name', string='Picking', readonly=True)
    picking_state = fields.Selection(related='picking_id.state', string='Picking State', readonly=True)
    product_name_display = fields.Char(compute='_compute_product_name_display', string='Target Product')

    @api.depends('product_tmpl_id', 'product_variant_id')
    def _compute_product_name_display(self):
        for record in self:
            if record.product_variant_id:
                record.product_name_display = record.product_variant_id.display_name
            elif record.product_tmpl_id:
                record.product_name_display = record.product_tmpl_id.name
            else:
                record.product_name_display = ''

    # ─────────────────────────────────────────────────────────────────────────
    # Main scan action
    # ─────────────────────────────────────────────────────────────────────────

    def action_process_barcode(self):
        """Dispatch barcode to the correct handler, update feedback, reload."""
        self.ensure_one()
        barcode = (self.barcode_input or '').strip()

        if not barcode:
            self.write({
                'last_message': _('Please scan or enter a barcode.'),
                'last_success': False,
            })
            return self._wizard_reload()

        # --- dispatch -------------------------------------------------------
        if self.scan_mode == 'picking':
            if not self.picking_id:
                return self._set_result(False, _('No stock picking selected.'))
            result = self.picking_id.action_scan_barcode(barcode)
        elif self.scan_mode == 'inventory':
            result = self.env['stock.quant'].action_scan_barcode_inventory(
                barcode,
                self.location_id.id if self.location_id else None,
            )
        elif self.scan_mode == 'product':
            result = self._action_assign_product_barcode(barcode)
        else:
            result = {'success': False, 'message': _('Invalid scan mode.')}

        # --- update feedback ------------------------------------------------
        success = result.get('success', False)
        message = result.get('message', '')
        product_id = result.get('product_id', False)

        write_vals = {
            'last_success': success,
            'last_message': message,
            'barcode_input': '',   # clear input field after scan
        }
        if product_id:
            write_vals['last_product_id'] = product_id
        self.write(write_vals)

        # --- update wizard scan lines ---------------------------------------
        if success and product_id:
            qty_key = 'inventory_quantity' if self.scan_mode == 'inventory' else 'qty_done'
            new_qty = result.get(qty_key, 1.0)
            existing = self.scan_line_ids.filtered(
                lambda l: l.product_id.id == product_id
            )
            if existing:
                existing[0].qty_done = new_qty
            else:
                self.env['barcode.scan.wizard.line'].create({
                    'wizard_id': self.id,
                    'product_id': product_id,
                    'qty_done': new_qty,
                })

        return self._wizard_reload()

    def _action_assign_product_barcode(self, barcode):
        """Assign scanned barcode to the selected product template or variant."""
        if not barcode:
            return {'success': False, 'message': _('Empty barcode.')}

        # Check if barcode is already used by another product
        existing = self.env['product.product'].search([('barcode', '=', barcode)], limit=1)
        if existing and (not self.product_variant_id or existing.id != self.product_variant_id.id):
            return {
                'success': False,
                'message': _('Barcode "%s" is already assigned to %s!') % (barcode, existing.display_name),
            }

        target_variant = self.product_variant_id or (
            self.product_tmpl_id.product_variant_ids[:1] if self.product_tmpl_id else False
        )

        if target_variant:
            target_variant.barcode = barcode
            return {
                'success': True,
                'message': _('Barcode assigned: %s  ➜  %s') % (barcode, target_variant.display_name),
                'product_id': target_variant.id,
                'product_name': target_variant.display_name,
            }
        elif self.product_tmpl_id:
            self.product_tmpl_id.barcode = barcode
            return {
                'success': True,
                'message': _('Barcode assigned: %s  ➜  %s') % (barcode, self.product_tmpl_id.name),
            }
        else:
            return {'success': False, 'message': _('No product selected for barcode assignment.')}

    # ─────────────────────────────────────────────────────────────────────────
    # Picking actions
    # ─────────────────────────────────────────────────────────────────────────

    def action_validate_picking(self):
        """Immediately validate the linked picking and close the wizard."""
        self.ensure_one()
        if self.picking_id and self.picking_id.state not in ('done', 'cancel'):
            self.picking_id.with_context(skip_backorder=True).button_validate()
        return {'type': 'ir.actions.act_window_close'}

    def action_apply_inventory(self):
        """Apply all pending inventory adjustments and close."""
        quants = self.env['stock.quant'].search([('inventory_quantity_set', '=', True)])
        if quants:
            quants.action_apply_inventory()
        return {'type': 'ir.actions.act_window_close'}

    def action_close(self):
        return {'type': 'ir.actions.act_window_close'}

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _wizard_reload(self):
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'barcode.scan.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def _set_result(self, success, message):
        self.write({'last_success': success, 'last_message': message, 'barcode_input': ''})
        return self._wizard_reload()


class BarcodeScanWizardLine(models.TransientModel):
    """Summary of products scanned during the current wizard session."""
    _name = 'barcode.scan.wizard.line'
    _description = 'Barcode Scan Wizard Line'

    wizard_id = fields.Many2one('barcode.scan.wizard', string='Wizard', ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Product', readonly=True)
    product_barcode = fields.Char(
        related='product_id.barcode',
        string='Barcode',
        readonly=True,
    )
    uom_id = fields.Many2one(
        related='product_id.uom_id',
        string='Unit',
        readonly=True,
    )
    qty_done = fields.Float(
        string='Qty Scanned',
        digits='Product Unit of Measure',
        default=1.0,
    )
