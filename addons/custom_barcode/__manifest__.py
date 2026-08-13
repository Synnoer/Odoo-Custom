# -*- coding: utf-8 -*-
{
    'name': 'Custom Barcode',
    'version': '19.0.1.0.0',
    'category': 'Inventory',
    'summary': 'Barcode scanning for Stock Picking and Inventory Adjustments (Community replacement for stock_barcode)',
    'description': """
Custom Barcode Module
=====================
A community-compatible replacement for the enterprise stock_barcode module.

Features:
- Scan product barcodes in Stock Picking (Receipts, Deliveries, Transfers)
- Scan product barcodes in Inventory Adjustments
- Auto-create or increment move lines / quant quantities on scan
- USB / keyboard barcode scanner support (detects rapid keypress + Enter)
- Clean scan wizard with real-time feedback
    """,
    'author': 'Synnoer',
    'website': '',
    'depends': ['stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/stock_picking_views.xml',
        'views/stock_inventory_views.xml',
        'views/product_views.xml',
        'wizard/barcode_scan_wizard_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'custom_barcode/static/src/css/barcode.css',
            'custom_barcode/static/src/js/barcode_handler.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
