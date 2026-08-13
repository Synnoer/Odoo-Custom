# Odoo Indonesian Customization Suite

Modul kustom Odoo 19: **Indonesian Localization**, **Custom Printouts & POS Receipts**, dan **Stock Barcode Scanning**.

---

## 📌 Modul Kustom (Custom Addons)

| Modul                                                                                               | Versi        | Deskripsi                                                                                                                           |
| :-------------------------------------------------------------------------------------------------- | :----------- | :---------------------------------------------------------------------------------------------------------------------------------- |
| [`custom_printout`](file:///d:/Data%20Dimas/Coding/Odoo/POS/addons/custom_printout)                 | `19.0.1.0.0` | Kustomisasi cetakan (QWeb PDF & POS Thermal Receipt) dalam Bahasa Indonesia, ukuran logo kecil, dan catatan "Thank you for buying". |
| [`custom_barcode`](file:///d:/Data%20Dimas/Coding/Odoo/POS/addons/custom_barcode)                   | `19.0.1.0.0` | Pemindai barcode produk untuk Stock Picking (Receipt, Delivery) & Inventory Adjustments (pengganti `stock_barcode` Community).      |
| [`indonesian_localization`](file:///d:/Data%20Dimas/Coding/Odoo/POS/addons/indonesian_localization) | `1.0.0`      | Penyesuaian penerjemahan Bahasa Indonesia untuk modul standar Odoo.                                                                 |

---

## 📄 Modul `custom_printout` (Printout Bahasa Indonesia)

### Mengapa Menggunakan Modul Kustom dibanding Odoo Printout Editor / Studio?

1. **Preservasi Data Model**: Menggunakan data standar Odoo (`o`, `docs`, `line_ids`, `amount_total`) tanpa menghapus atau merusak struktur bawaan.
2. **Aman dari Reset Database**: Perubahan tersimpan di berkas XML & CSS dalam repositori Git, tidak akan hilang jika database di-reset.
3. **Asset Styling Terpusat**: Menggunakan SCSS/CSS bundle (`web.report_assets_common` & `point_of_sale._assets_pos`) untuk kontrol penuh atas tata letak tabel, margin, dan ukuran logo.

---

### 🇮🇩 Pemetaan Wording Cetakan (Indonesian Document Mapping)

#### 1. Faktur Penjualan (Invoice) — `account.report_invoice_document`

- **Faktur Resmi (Posted)**: `FAKTUR PENJUALAN`
- **Draft Faktur**: `DRAFT FAKTUR PENJUALAN`
- **Nota Kredit Penjualan**: `NOTA KREDIT PENJUALAN`
- **Nota Kredit Pembelian**: `NOTA KREDIT PEMBELIAN`
- **Tagihan Vendor**: `FAKTUR PEMBELIAN`

#### 2. Surat Jalan (Delivery Slip) — `stock.report_delivery_document`

- Judul Dokumen: `SURAT JALAN`

#### 3. Penawaran & Pesanan Penjualan (Sales Order) — `sale.report_saleorder_document`

- **Quotation**: `SURAT PENAWARAN HARGA`
- **Sales Order**: `PESANAN PENJUALAN`
- **Pro-Forma**: `FAKTUR PRO-FORMA`

#### 4. Struk Kasir POS (Point of Sale Receipt) — `point_of_sale.OrderReceipt`

- **Ukuran Logo**: Diperkecil (`max-height: 45px; max-width: 120px`) agar rapi di printer thermal.
- **Catatan Akhir Struk**: Menambahkan footer note:
  > **Terima kasih telah berbelanja!**  
  > _Thank you for buying_

---

## 🚀 Panduan Instalasi & Penggunaan

### 1. Menjalankan Odoo dengan Docker Compose

```bash
docker-compose up -d
```

### 2. Menginstal / Mengidentifikasi Modul di Odoo

1. Masuk ke **Odoo Apps** (`http://localhost:8069`).
2. Aktifkan **Developer Mode**.
3. Klik **Update Apps List**.
4. Cari modul `Custom Printout`, `Custom Barcode`, atau `Indonesian Translation Overrides` lalu klik **Activate / Install**.

### 3. Memperbarui Modul via Terminal (CLI)

Jika membuat perubahan pada XML atau CSS printout, perbarui modul dengan perintah:

```bash
docker-compose exec web odoo -u custom_printout -d postgres
```

---

## 🛠️ Struktur Berkas `custom_printout`

```
addons/custom_printout/
├── __init__.py
├── __manifest__.py
├── README.md
├── static/
│   └── src/
│       └── css/
│           ├── pos_receipt_style.css  # Styling khusus Struk POS (Ukuran Logo & Footer Note)
│           └── report_style.css       # Styling umum PDF Reports (Tabel, Header, Font)
└── views/
    └── print_out_views.xml            # Templat QWeb Inheritance (Invoice, Surat Jalan, SO, POS)
```
