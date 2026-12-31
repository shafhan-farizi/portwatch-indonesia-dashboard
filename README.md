# Dashboard Aktivitas Ekspor-Impor Pelabuhan Indonesia (2019–2026 YTD)

Versi web interaktif berbasis **Streamlit** sebagai pendamping publikasi online untuk proyek *Business Intelligence* Kelompok 5 — STT Terpadu Nurul Fikri.

- **Sumber Data:** IMF PortWatch — *Indonesia Daily Port Activity Data and Shipment Estimates* (101 pelabuhan, 1 Januari 2019 – 20 November 2026; 265.092 baris fakta aktif).
- **Fitur Utama:**
  - **Hal. 1 — Ringkasan:** 6 KPI utama, tren ekspor vs impor dengan *drill-down* tahun/kuartal/bulan, proporsi ekspor-impor, Top 5 provinsi, dan tren kunjungan kapal vs rata-rata bulanan.
  - **Hal. 2 — Muatan:** Perbandingan 5 kategori jenis muatan (*Dry Bulk*, *Tanker*, *Container*, *General Cargo*, *Ro-Ro*), *scatter* volume vs kunjungan kapal, tren proporsi tahunan, dan tabel ringkasan dengan penandaan defisit merah/surplus hijau toska.
  - **Hal. 3 — Wilayah:** *Treemap* hierarkis 34 provinsi darat + *Offshore*, Top 10 pelabuhan, perbandingan ekspor-impor antarwilayah pulau, serta tabel rincian 101 pelabuhan lengkap dengan **kotak pencarian** dan **unduh CSV**.
- **Sinkronisasi Global:** 4 filter (*Periode Tahun*, *Jenis Muatan*, *Tipe Lokasi*, *Provinsi / Wilayah*) tersinkronisasi di seluruh halaman.

## Menjalankan Secara Lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud

1. *Push* repository ini ke GitHub.
2. Buka [share.streamlit.io](https://share.streamlit.io/), login dengan GitHub, klik **New app**, pilih repository ini, branch `main`, dan main file `app.py`, lalu klik **Deploy**.
