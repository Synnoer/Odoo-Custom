# -*- coding: utf-8 -*-
{
    'name': 'Custom Printout (Indonesian)',
    'version': '19.0.1.0.0',
    'category': 'Customization',
    'summary': 'Custom printout layout, design, smaller logo, POS receipt & Indonesian wording for Odoo',
    'description': """
Custom Printout Module (Indonesian Localization)
================================================
Customizes Odoo QWeb PDF & POS Receipts with Indonesian terminology:
- Keeps standard Odoo data bindings intact (docs, line items, totals)
- Translated document headers (Faktur Penjualan, Surat Jalan, Penawaran Harga, Pesanan Penjualan)
- POS Receipt customization: reduced logo size & "Terima kasih telah berbelanja! / Thank you for buying" footer note
- Enhanced clean grid/table layout and typography
- Asset bundles for reports & POS receipt
    """,
    'author': 'Synnoer',
    'website': '',
    'depends': [
        'base',
        'web',
        'account',
        'sale',
        'stock',
        'point_of_sale',
    ],
    'data': [
        'views/print_out_views.xml',
    ],
    'assets': {
        'web.report_assets_common': [
            'custom_printout/static/src/css/report_style.css',
        ],
        'point_of_sale._assets_pos': [
            'custom_printout/static/src/css/pos_receipt_style.css',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
