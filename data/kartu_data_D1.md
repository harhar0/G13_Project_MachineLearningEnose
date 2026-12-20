# Kartu Data D1 — Gas Sensor Array Under Flow Modulation

## K1. Identitas & Sumber Resmi
- **Nama resmi:** Gas Sensor Array Under Flow Modulation
- **Tautan resmi:** https://archive.ics.uci.edu/ml/datasets/Gas+sensor+array+under+flow+modulation
- **DOI:** `10.24432/C5BG7G`
- **Lisensi:** CC BY 4.0 (metadata UCI)
- **Tanggal unduh:** 2026-12-20

## K2. Berkas & Integritas (SHA-256)
Seluruh hash SHA-256 berkas arsip `.zip` dan isi `data/raw/d1/` (`features.csv` dan `rawdata.csv.gz`) tersimpan di `data/checksums.sha256` (dibangkitkan dengan `Get-FileHash -Algorithm SHA256`).

## K3. Jumlah Baris & Dimensi Hasil Hitungan Sendiri
- **Berkas fitur (`features.csv`):** **58 baris × 439 kolom** (7 kolom metadata + **432 fitur numerik**).
- **Rincian per hari:** `day-1` (19), `day-2` (20), `day-3` (11), `day-4` (8).

## K4. Kolom, Satuan, dan Peran
- **Metadata (7 kolom):** `exp`, `batch`, `ace_conc`, `eth_conc`, `gas`, `lab`, `col`.
- **Masukan (`X`):** 432 fitur numerik (`S1_max` s.d. `S16_r13_Ahf`) hasil normalisasi relatif terhadap garis dasar, *median filter*, dan tapis Butterworth orde 3 (0,01–0,07 Hz) dari 13 siklus pernapasan pertama.
- **Target (`y`):**
  - `lab` (12 kelas kombinasi gas dan konsentrasi), atau
  - `gas` (4 kategori: `acetone`, `air`, `ethanol`, `mixture`).
- **Pengenal kelompok:** hari pengambilan (`day-1` s.d. `day-4`) yang diekstrak dari kolom `batch`.

## K5. Distribusi Kelas (`lab`) per Hari
| Kelas (`lab`) | Kategori (`gas`) | `ace_conc` | `eth_conc` | `day-1` | `day-2` | `day-3` | `day-4` | **Total** |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ace-0.1` | `acetone` | 0.1 | 0.0 | 2 | 2 | 1 | 1 | **6** |
| `ace-0.1-eth-0.1` | `mixture` | 0.1 | 0.1 | 1 | 2 | 1 | 0 | **4** |
| `ace-0.1-eth-0.3` | `mixture` | 0.1 | 0.3 | 1 | 2 | 1 | 1 | **5** |
| `ace-0.1-eth-1` | `mixture` | 0.1 | 1.0 | 0 | 1 | 0 | 2 | **3** |
| `ace-0.3` | `acetone` | 0.3 | 0.0 | 3 | 1 | 1 | 1 | **6** |
| `ace-0.3-eth-0.1` | `mixture` | 0.3 | 0.1 | 2 | 2 | 1 | 0 | **5** |
| `ace-1` | `acetone` | 1.0 | 0.0 | 1 | 1 | 1 | 0 | **3** |
| `ace-1-eth-0.1` | `mixture` | 1.0 | 0.1 | 0 | 0 | 1 | 2 | **3** |
| `air` | `air` | 0.0 | 0.0 | 3 | 4 | 1 | 0 | **8** |
| `eth-0.1` | `ethanol` | 0.0 | 0.1 | 2 | 2 | 1 | 1 | **6** |
| `eth-0.3` | `ethanol` | 0.0 | 0.3 | 2 | 1 | 1 | 0 | **4** |
| `eth-1` | `ethanol` | 0.0 | 1.0 | 2 | 2 | 1 | 0 | **5** |
| **Total** | | | | **19** | **20** | **11** | **8** | **58** |

Catatan penting:
- **Kelas paling jarang:** `ace-0.1-eth-1`, `ace-1`, dan `ace-1-eth-0.1` (masing-masing **3 sampel**).
- **Kelas paling banyak:** `air` (**8 sampel**).
- **Kelas absen pada hari tertentu:** `ace-1-eth-0.1` absen di `day-1` & `day-2`; `ace-0.1-eth-1` absen di `day-1` & `day-3`; `day-4` tidak memiliki 7 dari 12 kelas.

## K6. Nilai Hilang, Di Luar Rentang, dan Baris Dibuang
Perlu dicatat dari baris `NaN / Inf` keluaran `src/muat.py` (verifikasi: semua 58 baris terbaca utuh tanpa dibuang).

## K7. Variabel Pengelompokan Pembagian Data
Pembagian data menggunakan **Leave-One-Day-Out Cross-Validation (4 lipatan)** berdasarkan hari (`day-1`, `day-2`, `day-3`, `day-4`):
- **Lipatan 1:** latih `{day-2, day-3, day-4}`, uji `{day-1}` (19 sampel)
- **Lipatan 2:** latih `{day-1, day-3, day-4}`, uji `{day-2}` (20 sampel)
- **Lipatan 3:** latih `{day-1, day-2, day-4}`, uji `{day-3}` (11 sampel)
- **Lipatan 4:** latih `{day-1, day-2, day-3}`, uji `{day-4}` (8 sampel)
Alasan: pembagian acak per baris akan mencampur pengukuran dari hari yang sama di sisi latih dan uji sehingga angka kinerja terlalu optimis.

## K8. Selisih Terhadap Metadata Laman UCI / Panduan
- Metadata panduan: 58 seri waktu, 12 kelas (`lab`), `air` memiliki 8 sampel, diambil pada 4 hari berbeda.
- Hitungan sendiri: 58 baris, 12 kelas (`lab`), `air` memiliki 8 sampel, 4 hari berbeda.
- **Selisih: 0** (cocok penuh).