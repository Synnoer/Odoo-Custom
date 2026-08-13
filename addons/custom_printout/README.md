# Modul Custom Printout (Indonesian Localization)

Modul ini digunakan untuk mengkustomisasi seluruh dokumen cetakan Odoo (QWeb PDF & POS Thermal Receipt) dalam Bahasa Indonesia.

## 🌟 Fitur Utama
- **Indonesian Document Titles**:
  - Commercial Invoice: `FAKTUR PENJUALAN`
  - Delivery Slip: `SURAT JALAN`
  - Quotation / Sales Order: `SURAT PENAWARAN HARGA` / `PESANAN PENJUALAN`
- **POS Sale Receipt Customization**:
  - Ukuran logo diperkecil (`max-height: 45px; max-width: 120px`) agar pas dan tidak terpotong pada kertas thermal.
  - Catatan "Terima kasih telah berbelanja! / Thank you for buying" di bagian paling bawah struk.
- **Konsistensi Data**: Seluruh variabel data bawaan Odoo (`o`, `docs`, `line_ids`, `tax_totals`) dipertahankan sepenuhnya.
- **Aset CSS Terpisah**: Dipisah antara cetakan dokumen PDF (`report_style.css`) dan struk POS (`pos_receipt_style.css`).

## 🔄 Pembaruan Modul
Gunakan perintah berikut setelah mengubah file XML atau CSS:
```bash
docker-compose exec web odoo -u custom_printout -d postgres
```
