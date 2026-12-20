# Kartu Data D2 — Gas Sensor Array Drift Dataset at Different Concentrations

## K1. Identitas & Sumber Resmi
- **Nama resmi:** Gas Sensor Array Drift Dataset at Different Concentrations
- **Tautan resmi:** https://archive.ics.uci.edu/dataset/270/gas+sensor+array+drift+dataset
- **DOI:** `10.24432/C5MK6M`
- **Donatur:** A. Vergara (tanggal donasi: 2013-10-22)
- **Lisensi:** CC BY 4.0 (metadata UCI)
- **Tanggal unduh:** 2026-12-20

## K2. Berkas & Integritas (SHA-256)
Seluruh hash SHA-256 berkas arsip `.zip` dan `batch1.dat`–`batch10.dat` tersimpan di `data/checksums.sha256` (dibangkitkan dengan `Get-FileHash -Algorithm SHA256`).

## K3. Jumlah Baris Hasil Hitungan Sendiri
- **Total terbaca (`src/muat.py`):** **13.910 baris × 128 fitur** (`skip = 0`, `sparse = 0`, `non_finite = 0`)
- **Rincian per batch:** B1 (445), B2 (1.244), B3 (1.586), B4 (161), B5 (197), B6 (2.300), B7 (3.613), B8 (294), B9 (470), B10 (3.600).

## K4. Kolom, Satuan, dan Peran
Format berkas *libsvm* modifikasi: `kelas;konsentrasi 1:nilai ... 128:nilai`.
- **Masukan (`X`):** 128 fitur numerik (8 fitur × 16 sensor gas: `DR`, `|DR|`, `EMAi0.001`, `EMAi0.01`, `EMAi0.1`, `EMAd0.001`, `EMAd0.01`, `EMAd0.1`).
- **Target (`y`):** ID kelas gas `1..6` (dipetakan ke `label_idx` `0..5` pada muatan MQTT). Kolom konsentrasi (ppmv) dicatat sebagai metadata.
- **Pengenal kelompok:** Nomor `batch` (1–10) berdasarkan bulan pengambilan data (Januari 2008 – Februari 2011).

## K5. Distribusi Kelas (Termasuk Kelas Paling Jarang)
| Batch | Bulan ke- | Total | Etanol (1) | Etilena (2) | Amonia (3) | Asetaldehida (4) | Aseton (5) | Toluena (6) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | 1–2 | 445 | 90 | 98 | 83 | 30 | 70 | 74 |
| B2 | 3, 4, 8, 9, 10 | 1.244 | 164 | 334 | 100 | 109 | 532 | 5 |
| B3 | 11–13 | 1.586 | 365 | 490 | 216 | 240 | 275 | 0 |
| B4 | 14–15 | 161 | 64 | 43 | 12 | 30 | 12 | 0 |
| B5 | 16 | 197 | 28 | 40 | 20 | 46 | 63 | 0 |
| B6 | 17–20 | 2.300 | 514 | 574 | 110 | 29 | 606 | 467 |
| B7 | 21 | 3.613 | 649 | 662 | 360 | 744 | 630 | 568 |
| B8 | 22–23 | 294 | 30 | 30 | 40 | 33 | 143 | 18 |
| B9 | 24, 30 | 470 | 61 | 55 | 100 | 75 | 78 | 101 |
| B10 | 36 | 3.600 | 600 | 600 | 600 | 600 | 600 | 600 |
| **Total** | **1–36** | **13.910** | **2.565** | **2.926** | **1.641** | **1.936** | **3.009** | **1.833** |

Catatan penting:
- **Kelas paling jarang secara keseluruhan:** Amonia (1.641 sampel), diikuti Toluena (1.833 sampel).
- **Kelas absen:** Toluena (kelas 6) tidak muncul sama sekali di B3, B4, dan B5; serta sangat jarang di B2 (5 sampel) dan B8 (18 sampel).

## K6. Nilai Hilang, Di Luar Rentang, dan Baris Dibuang
- Nilai hilang / *sparse* (< 128 fitur): **0 baris**.
- Nilai non-finit (`NaN`/`Inf`): **0 baris**.
- Baris dibuang (`skip`): **0 baris**.

## K7. Variabel Pengelompokan Pembagian Data
Pembagian data menggunakan **nomor batch secara arah maju (Leave-One-Batch-Out maju)** sesuai protokol D2 panduan:
- **Latih:** B1–B7 (9.546 baris; bulan ke-1 s.d. ke-21)
- **Uji akhir (dibekukan):** B8–B10 (4.364 baris; bulan ke-22 s.d. ke-36)
Alasan: pembagian acak per baris membocorkan kondisi sensor pada waktu yang berdekatan.

## K8. Selisih Terhadap Metadata Laman UCI
- Metadata laman UCI (Tabel 4.2 panduan): 13.910 instans, 128 fitur, 6 kelas, 10 batch.
- Hitungan sendiri: 13.910 baris, 128 fitur, 6 kelas, 10 batch.
- **Selisih: 0** (cocok penuh).