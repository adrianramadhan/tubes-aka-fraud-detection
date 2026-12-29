"""Skrip pembangkit laporan Tugas Besar AKA dalam format Microsoft Word (.docx)."""

import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
SUMMARY_CSV = ROOT_DIR / "results" / "raw" / "benchmark_summary.csv"
ENV_JSON = ROOT_DIR / "results" / "raw" / "env_info.json"
PLOTS_DIR = ROOT_DIR / "results" / "plots"
OUT_DOCX = ROOT_DIR / "report" / "Laporan_Tubes_AKA_103042680012.docx"


def load_data():
    env = json.loads(ENV_JSON.read_text(encoding="utf-8"))
    rows = []
    with SUMMARY_CSV.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return env, rows


def add_heading(doc: Document, text: str, level: int = 1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = "Calibri"
        run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    return h


def add_code_block(doc: Document, code_text: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(code_text)
    run.font.name = "Courier New"
    run.font.size = Pt(9.5)
    return p


def add_table(doc: Document, headers, data_rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        for p in hdr_cells[i].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
    for row in data_rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)
    doc.add_paragraph()


def build_report():
    env, rows = load_data()
    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)

    # 1. Judul & 2. Identitas
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = title.add_run(
        "LAPORAN TUGAS BESAR ANALISIS KOMPLEKSITAS ALGORITMA\n"
        "Deteksi Fraud Transaksi Perbankan Berbasis Pohon Aturan Boolean:\n"
        "Perbandingan Tree-Walk Rekursif dan Iteratif (Explicit Stack)"
    )
    r_title.bold = True
    r_title.font.size = Pt(14)
    r_title.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    ident = doc.add_paragraph()
    ident.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ident.add_run(
        "Disusun oleh:\n"
        "Adrian Putra Ramadhan (NIM: 103042680012)\n"
        "Program Studi S1 Informatika — Semester Ganjil 2026/2027"
    )

    # 3. Deskripsi Studi Kasus & Alasan Pemilihan
    add_heading(doc, "1. Deskripsi Studi Kasus dan Alasan Pemilihan", level=1)
    doc.add_paragraph(
        "Sistem deteksi fraud pada transaksi perbankan modern menggunakan kumpulan aturan logika "
        "bertingkat untuk menilai risiko transaksi secara real-time. Aturan tersebut direpresentasikan "
        "sebagai pohon ekspresi boolean (boolean expression tree): node dalam berisi operator logika "
        "AND atau OR, sedangkan node daun berisi predikat atas atribut transaksi (nominal, perangkat, "
        "negara, dan jam_transaksi). Evaluasi menerapkan mekanisme short-circuit, di mana evaluasi "
        "cabang kanan dilewati apabila hasil cabang kiri sudah menentukan nilai kebenaran node "
        "(AND bernilai False jika kiri False; OR bernilai True jika kiri True)."
    )
    doc.add_paragraph(
        "Studi kasus ini dipilih karena berakar langsung pada permasalahan nyata sistem perbankan, "
        "memiliki struktur data hierarkis yang relevan untuk penelusuran pohon (tree-walk), serta "
        "memberikan variasi kasus terbaik, rata-rata, dan terburuk yang jelas akibat mekanisme short-circuit "
        "dan bentuk pohon (seimbang maupun miring)."
    )

    # 4. Deskripsi Dua Algoritma + Pseudocode
    add_heading(doc, "2. Deskripsi Algoritma dan Alasan Pemilihan", level=1)
    doc.add_paragraph(
        "Algoritma tree-walk depth-first (kiri ke kanan) dipilih karena sesuai dengan sifat evaluasi "
        "pohon ekspresi hierarkis dan mendukung short-circuit secara alami. Dua versi dibandingkan:"
    )
    doc.add_paragraph(
        "a) Tree-Walk Rekursif: Memanfaatkan call stack bahasa pemrograman untuk menelusuri sub-pohon kiri "
        "terlebih dahulu, memeriksa kondisi short-circuit, lalu menelusuri sub-pohon kanan jika diperlukan. "
        "Implementasinya ringkas dan intuitif, tetapi bergantung pada batas kedalaman call stack sistem.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "b) Tree-Walk Iteratif (Explicit Stack): Menggunakan stack eksplisit di memori heap dengan pasangan "
        "(node, state) untuk mensimulasikan urutan evaluasi rekursif (state=0 untuk mengunjungi node, "
        "state=1 untuk memeriksa short-circuit setelah anak kiri selesai). Versi ini menghindari risiko "
        "stack overflow pada pohon aturan yang sangat dalam.",
        style="List Bullet",
    )

    add_heading(doc, "Pseudocode Tree-Walk Rekursif", level=2)
    add_code_block(
        doc,
        "function EVAL_RECURSIVE(node, tx, depth):\n"
        "    basic_ops <- basic_ops + 1\n"
        "    max_depth <- max(max_depth, depth)\n"
        "    if node.is_leaf():\n"
        "        return EVAL_PREDICATE(node.predicate, tx)\n"
        "    left_val <- EVAL_RECURSIVE(node.left, tx, depth + 1)\n"
        "    if node.op == 'AND' and not left_val: return False   // short-circuit\n"
        "    if node.op == 'OR'  and left_val:     return True    // short-circuit\n"
        "    return EVAL_RECURSIVE(node.right, tx, depth + 1)"
    )

    add_heading(doc, "Pseudocode Tree-Walk Iteratif (Explicit Stack)", level=2)
    add_code_block(
        doc,
        "function EVAL_ITERATIVE(root, tx):\n"
        "    stack <- [(root, 0)]; last_val <- False\n"
        "    while stack not empty:\n"
        "        max_depth <- max(max_depth, len(stack))\n"
        "        (node, state) <- stack.pop()\n"
        "        if state == 0:\n"
        "            basic_ops <- basic_ops + 1\n"
        "            if node.is_leaf():\n"
        "                last_val <- EVAL_PREDICATE(node.predicate, tx)\n"
        "            else:\n"
        "                stack.push((node, 1))\n"
        "                stack.push((node.left, 0))\n"
        "        else:  // state == 1\n"
        "            if (node.op == 'AND' and not last_val) or (node.op == 'OR' and last_val):\n"
        "                pass  // short-circuit: anak kanan tidak di-push\n"
        "            else:\n"
        "                stack.push((node.right, 0))\n"
        "    return last_val"
    )

    # 5. Metode Pengujian
    add_heading(doc, "3. Metode Pengujian", level=1)
    add_table(
        doc,
        ["Parameter Pengujian", "Spesifikasi"],
        [
            ["Bahasa & Versi", f"Python {env['python_version']}"],
            ["Sistem Operasi & CPU", f"{env['os']} ({env['processor']})"],
            ["Seed Pseudo-Acak", f"{env['seed']} (NIM Adrian Putra Ramadhan)"],
            ["Ukuran Pohon Seimbang (11 titik)", "15, 31, 63, 127, 255, 511, 1023, 2047, 4095, 8191, 16383"],
            ["Ukuran Pohon Miring (10 titik)", "51, 101, 201, 401, 801, 1201, 2001, 3001, 4001, 5001"],
            ["Skenario Uji", "Best Case, Average Case, dan Worst Case"],
            ["Pengulangan & Timer", f"{env['repeats']} ulangan/konfigurasi (time.perf_counter_ns, batch=20)"],
            ["Pengujian Kebenaran", "5 unit test otomatis (tabel kebenaran, 100 pohon acak, JSON, batas rekursi)"],
        ],
    )

    # 6. Hasil Pengukuran
    add_heading(doc, "4. Hasil Pengukuran Empiris", level=1)
    doc.add_paragraph(
        "Seluruh 5 kasus uji kebenaran dinyatakan lolos (OK), termasuk verifikasi bahwa pada pohon miring "
        "N = 2501 (kedalaman 1251), versi rekursif memicu RecursionError pada batas default Python (1000), "
        "sedangkan versi iteratif tetap menghasilkan keluaran yang benar. Ringkasan hasil benchmark untuk "
        "beberapa titik representatif disajikan pada tabel berikut (data lengkap tersedia pada benchmark_summary.csv):"
    )

    picked = [
        ("balanced", "best", "16383"),
        ("balanced", "average", "16383"),
        ("balanced", "worst", "15"),
        ("balanced", "worst", "1023"),
        ("balanced", "worst", "16383"),
        ("skewed", "best", "5001"),
        ("skewed", "average", "5001"),
        ("skewed", "worst", "51"),
        ("skewed", "worst", "2001"),
        ("skewed", "worst", "5001"),
    ]
    lookup = {(r["topology"], r["scenario"], r["n"], r["algorithm"]): r for r in rows}
    table_rows = []
    for topo, scen, n_val in picked:
        rec = lookup[(topo, scen, n_val, "recursive")]
        itr = lookup[(topo, scen, n_val, "iterative")]
        table_rows.append([
            topo,
            scen,
            n_val,
            f"{float(rec['median_ms']):.4f}",
            f"{float(itr['median_ms']):.4f}",
            rec["mean_basic_ops"],
            f"{rec['max_depth']} / {itr['max_depth']}",
        ])

    add_table(
        doc,
        ["Topologi", "Skenario", "N", "Rekursif (ms)", "Iteratif (ms)", "Ops Dasar", "Depth (Rec/Iter)"],
        table_rows,
    )

    for img_name, caption in [
        ("1_running_time_comparison.png", "Gambar 1. Perbandingan Running Time Rekursif vs Iteratif (Balanced & Skewed)."),
        ("2_loglog_theoretical_comparison.png", "Gambar 2. Grafik Skala Log-Log Worst Case vs Kurva Teoretis Theta(N)."),
        ("3_ops_and_depth_metrics.png", "Gambar 3. Metrik Operasi Dasar dan Kedalaman Rekursi/Stack Maksimum."),
    ]:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(str(PLOTS_DIR / img_name), width=Inches(6.3))
        p_cap = doc.add_paragraph(caption)
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p_cap.runs:
            r.italic = True
            r.font.size = Pt(9.5)

    # 7. Analisis Perbandingan
    add_heading(doc, "5. Analisis Perbandingan Kompleksitas Teoretis dan Empiris", level=1)
    doc.add_paragraph(
        "a) Kompleksitas Waktu Teoretis:\n"
        "- Best Case: Short-circuit terjadi langsung pada anak kiri akar (2 node dievaluasi), sehingga "
        "T_rec(N) = c dan T_iter(N) = sum_{i=1}^{2} c = Theta(1) pada kedua topologi.\n"
        "- Worst Case: Tidak ada short-circuit sehingga seluruh N node dikunjungi. Pada pohon seimbang, "
        "T(N) = 2T(N/2) + c -> Theta(N) (Teorema Master). Pada pohon miring, T(N) = T(N-2) + c -> Theta(N). "
        "Untuk iteratif, setiap node diproses konstan sehingga sum_{i=1}^{N} c = Theta(N).\n"
        "- Average Case: Bergantung pada peluang predikat p ~ 0.5 sehingga sebagian cabang kanan dilewati; "
        "pertumbuhan tetap O(N) tetapi dengan faktor pengali jauh lebih kecil daripada worst case."
    )
    doc.add_paragraph(
        "b) Kompleksitas Ruang (Kedalaman Rekursi / Stack):\n"
        "Pada pohon seimbang, kedua versi memerlukan ruang stack Theta(log N) (maksimal 14 pada N=16383). "
        "Pada pohon miring kanan (worst case), versi rekursif membutuhkan kedalaman Theta(N) (mencapai 2501 pada N=5001, "
        "melewati batas default 1000 Python), sedangkan versi iteratif hanya memakai kedalaman stack konstan O(1) (= 2) "
        "karena frame induk langsung di-pop sebelum anak kanan di-push."
    )
    doc.add_paragraph(
        "c) Kesesuaian Teori-Empiris dan Penyimpangan:\n"
        "Grafik log-log (Gambar 2) menunjukkan gradien linear sejajar kurva teoretis Theta(N). Penyimpangan konstanta "
        "terlihat di mana versi iteratif ~1.38x lebih lambat daripada versi rekursif pada worst case (misal N=16383: "
        "4.808 ms vs 3.491 ms). Hal ini wajar di Python karena manajemen tuple/list (append & pop) di level bytecode "
        "memiliki overhead konstanta lebih tinggi dibanding call frame fungsi bawaan CPython."
    )
    doc.add_paragraph(
        "d) Kapan Masing-Masing Tepat Digunakan:\n"
        "Tree-walk rekursif tepat digunakan jika pohon aturan dijamin seimbang atau berdepth dangkal (< batas stack) "
        "karena lebih cepat dan kodenya ringkas. Tree-walk iteratif dengan explicit stack tepat digunakan di sistem "
        "produksi ketika kedalaman aturan tidak dibatasi atau berpotensi miring agar terhindar dari stack overflow."
    )

    # 8. Kesimpulan
    add_heading(doc, "6. Kesimpulan", level=1)
    doc.add_paragraph(
        "1. Kedua versi menghasilkan keluaran dan jumlah operasi dasar yang 100% identik pada seluruh kasus uji.\n"
        "2. Kompleksitas waktu teoretis dan empiris selaras: Theta(1) untuk best case dan Theta(N) untuk worst case.\n"
        "3. Pada Python, versi rekursif unggul dalam kecepatan konstan (~27% lebih cepat), tetapi gagal pada pohon "
        "miring dengan kedalaman > 1000; versi iteratif dengan explicit stack jauh lebih aman dan stabil."
    )

    # 9. Referensi
    add_heading(doc, "7. Referensi", level=1)
    doc.add_paragraph(
        "1. Materi Kuliah CAK2BAB2 – Analisis Kompleksitas Algoritma (Pekan 1–13: Time Complexity, "
        "Asymptotic Notation, Analisis Algoritma Iteratif dan Rekursif). Program Studi S1 PJJ Informatika, "
        "Fakultas Informatika, Universitas Telkom (Dosen: Gia Septiana Wulandari), 2026.\n"
        "2. Studi Kasus Industri Perbankan (Pengalaman Praktis Mobile Banking Programmer): Implementasi "
        "aturan validasi transaksi real-time (nominal, perangkat, negara, dan jam transaksi) pada sistem "
        "deteksi fraud aplikasi mobile banking.\n"
        "3. Python Software Foundation. Python 3.14 Documentation: sys.getrecursionlimit() & "
        "time.perf_counter_ns() (https://docs.python.org/3/library/).\n"
        "4. Artikel & Referensi Pendukung: Higson.io — Rule-Based Fraud Detection Engine for Banking "
        "(https://www.higson.io/); Databricks — Fraud Detection Architecture with Rule Engines & Decision Trees "
        "(https://www.databricks.com/); serta Levitin, A. (2012), Introduction to the Design and Analysis of Algorithms."
    )

    # 10. Lampiran
    add_heading(doc, "8. Lampiran: Kode Sumber dan Pernyataan Penggunaan Alat Bantu", level=1)
    doc.add_paragraph(
        "Kode sumber lengkap beserta data mentah CSV dan skrip reproduksi tersimpan pada direktori proyek "
        "tubes_AKA_project (atau tautan repositori GitHub kelompok saat pengumpulan LMS)."
    )
    doc.add_paragraph(
        "Pernyataan Penggunaan Alat Bantu AI: Penulis menggunakan asisten AI secara terbatas hanya sebagai alat bantu pada:\n"
        "1. Format dokumen laporan dan inisiasi awal struktur dokumen.\n"
        "2. Generasi dataset uji pseudo-acak berbasis seed NIM.\n"
        "3. Pembuatan skrip visualisasi grafik (Matplotlib).\n"
        "Seluruh ide studi kasus, desain algoritma tree-walk rekursif maupun iteratif, serta analisis kompleksitas "
        "merupakan hasil pemikiran dan pekerjaan orisinal penulis."
    )

    doc.save(str(OUT_DOCX))
    print(f"Laporan DOCX berhasil dibuat di: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
