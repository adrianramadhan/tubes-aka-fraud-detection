# Deteksi Fraud Transaksi Perbankan Berbasis Pohon Aturan Boolean: Perbandingan Tree-Walk Rekursif dan Iteratif (Explicit Stack)

Proyek Tugas Besar Mata Kuliah **Analisis Kompleksitas Algoritma (CAK2BAB2)** — Semester Ganjil 2026/2027.

- **Nama:** Adrian Putra Ramadhan
- **NIM:** `103042680012`
- **Seed Data Uji (`SEED`):** `103042680012`

---

## Deskripsi Singkat

Sistem deteksi *fraud* perbankan memodelkan aturan transaksi sebagai pohon ekspresi boolean (`AND`/`OR` pada node dalam dan predikat atribut `nominal`, `perangkat`, `negara`, `jam_transaksi` pada node daun) dengan evaluasi *short-circuit*. Proyek ini membandingkan algoritma *tree-walk* **rekursif** dan **iteratif dengan explicit stack** pada pohon **seimbang (*balanced*)** dan **miring (*skewed*)** untuk skenario *best*, *average*, dan *worst case*.

---

## Kebutuhan Lingkungan & Pustaka

- **Python:** 3.14.2 (kompatibel dengan Python 3.9+)
- **Pustaka standar:** `unittest`, `random`, `time`, `csv`, `json`, `statistics`, `dataclasses`, `argparse`
- **Pustaka eksternal (untuk visualisasi grafik):**
  - `matplotlib >= 3.8.0`
  - `numpy >= 1.26.0`

---

## Struktur Direktori

```text
tubes_AKA_project/
├── config.py                   # Konstanta SEED (103042680012), ukuran N, dan jumlah ulangan
├── main.py                     # CLI utama (test, benchmark, plot, file)
├── requirements.txt            # Dependensi eksternal untuk plotting
├── src/
│   ├── models.py               # Transaction, Predicate, RuleNode, EvalResult
│   ├── generator.py            # Generator pohon (balanced & skewed) & transaksi
│   ├── io_loader.py            # Parser opsional input JSON
│   ├── evaluator_recursive.py  # Tree-walk rekursif + short-circuit + metrik
│   └── evaluator_iterative.py  # Tree-walk iteratif (explicit stack) + metrik
├── tests/
│   └── test_equivalence.py     # Uji kebenaran, tabel kebenaran, ekuivalensi, & batas rekursi
├── scripts/
│   ├── run_benchmark.py        # Pengukuran empiris -> ekspor CSV mentah
│   └── generate_plots.py       # Pembuat 3 grafik perbandingan & kurva teoretis
├── data/
│   └── sample_rules.json       # Contoh masukan berkas JSON (opsional)
└── results/
    ├── raw/                    # Data mentah benchmark_raw.csv, benchmark_summary.csv, env_info.json
    └── plots/                  # Grafik PNG resolusi 300 DPI
```

---

## Cara Menjalankan (Reproduksi Penuh)

### 1. Instalasi Pustaka (jika belum tersedia)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Menjalankan Uji Kebenaran & Kasus Tepi
Memverifikasi kesamaan hasil versi rekursif dan iteratif (termasuk *short-circuit* dan uji batas kedalaman rekursi Python):
```bash
python3 main.py --mode test
```

### 3. Menjalankan Benchmark (Menghasilkan CSV Mentah)
Mengukur waktu eksekusi (`time.perf_counter_ns`), jumlah operasi dasar, dan kedalaman maksimum untuk 11 ukuran *balanced* ($15 \dots 16383$) dan 10 ukuran *skewed* ($51 \dots 5001$), masing-masing diulang 5 kali:
```bash
python3 main.py --mode benchmark
```
Hasil tersimpan di `results/raw/benchmark_raw.csv`, `results/raw/benchmark_summary.csv`, dan `results/raw/env_info.json`.

### 4. Membuat Grafik Analisis
```bash
.venv/bin/python main.py --mode plot
```
Grafik tersimpan di `results/plots/`:
1. `1_running_time_comparison.png` — Perbandingan *running time* Rekursif vs Iteratif (*balanced* & *skewed*).
2. `2_loglog_theoretical_comparison.png` — Grafik skala logaritmik vs kurva teoretis $\Theta(N)$.
3. `3_ops_and_depth_metrics.png` — Jumlah operasi dasar & kedalaman rekursi/stack maksimum.

### 5. Mode Input Berkas JSON (Opsional)
```bash
python3 main.py --mode file --input data/sample_rules.json
```
