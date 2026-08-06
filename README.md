# Sistem Pendukung Keputusan (SPK) Rekomendasi Dosen Pembimbing

Sistem Pendukung Keputusan (SPK) berbasis web untuk merekomendasikan dosen pembimbing skripsi/tugas akhir bagi mahasiswa Program Studi Sistem Informasi, Universitas Ahmad Dahlan (UAD). Sistem ini menggunakan integrasi metode **Analytic Hierarchy Process (AHP)** untuk penentuan bobot kriteria dan **Technique for Order of Preference by Similarity to Ideal Solution (TOPSIS)** untuk penentuan ranking rekomendasi.

---

## Daftar Isi

1. Latar Belakang
2. Kriteria Penilaian
3. Arsitektur dan Metode
4. Struktur Direktori Proyek
5. Fitur Utama Aplikasi
6. Panduan Instalasi dan Penggunaan
7. Pengujian dan Validasi
8. Lisensi dan Kontribusi

---

## 1. Latar Belakang

Penentuan dosen pembimbing skripsi yang tepat merupakan faktor krusial dalam keberhasilan penyelesaian tugas akhir mahasiswa. Kerap terjadi ketidaksesuaian antara topik penelitian mahasiswa dengan bidang keahlian dosen, atau alokasi beban bimbingan dosen yang tidak merata (overload). 

Sistem ini dibangun untuk memberikan rekomendasi yang objektif, rasional, dan transparan berbasis data real-time keahlian dan kuota dosen.

---

## 2. Kriteria Penilaian

Sistem rekomendasi menggunakan 5 kriteria utama yang dievaluasi secara dinamis:

| Kode | Nama Kriteria | Deskripsi Kriteria |
|---|---|---|
| **C1** | Kesesuaian Topik Utama | Tingkat kesesuaian antara kategori topik skripsi dengan keahlian utama dosen. |
| **C2** | Kesesuaian Sub-Topik | Relevansi domain spesifik/sub-topik yang dipilih mahasiswa terhadap keahlian dosen. |
| **C3** | Relevansi Keahlian | Matched score gabungan seluruh keyword judul/minat penelitian dengan taksonomi keahlian dosen. |
| **C4** | Kesesuaian Metode | Relevansi metode penelitian (Kuantitatif, Kualitatif, DSR, Eksperimen, dll) terhadap keahlian dosen. |
| **C5** | Ketersediaan Kuota | Sisa slot alokasi bimbingan dosen (Dosen penuh = skor 0, sisa slot terbanyak = skor optimal). |

---

## 3. Arsitektur dan Metode

### A. Analytic Hierarchy Process (AHP)
Metode AHP digunakan untuk menghitung bobot relatif setiap kriteria melalui matriks perbandingan berpasangan (Pairwise Comparison Matrix) dengan skala Saaty 1-9. 

- **Konsistensi Matriks**: Diuji dengan menghitung Consistency Index (CI) dan Consistency Ratio (CR).
- **Syarat Konsistensi**: Nilai CR harus < 0.10 (10%) untuk memastikan pembobotan valid dan bebas dari kontradiksi logis.

### B. TOPSIS (Technique for Order of Preference by Similarity to Ideal Solution)
Metode TOPSIS digunakan untuk meranking alternatif dosen berdasarkan jarak terpendek dari Solusi Ideal Positif (A+) dan jarak terjauh dari Solusi Ideal Negatif (A-).

1. Normalisasi Matriks Keputusan (R).
2. Pembobotan Matriks Normalisasi (V = R x W).
3. Menentukan Solusi Ideal Positif (A+) dan Negatif (A-).
4. Menhitung Jarak Solusi Ideal (D+ dan D-).
5. Menghitung Skor Preferensi Ci = D- / (D+ + D-).
6. Pengurutan Alternatif berdasarkan nilai Ci tertinggi ke terendah.

---

## 4. Struktur Direktori Proyek

```text
skbm_decision_system/
├── app.py                      # Entrypoint utama aplikasi Streamlit (st.navigation)
├── dosen_pembimbing.csv        # Dataset utama data dosen, keahlian, dan kuota
├── generate_data.py            # Script pembantu pemrosesan & validasi data
├── pyproject.toml              # Konfigurasi dependensi dan linter proyek
├── pyrightconfig.json          # Konfigurasi bahasa dan penelusuran modul IDE
├── requirements.txt            # Daftar pustaka Python yang dibutuhkan
│
├── data/
│   └── dosen.py                # Data loader, taksonomi topik, sinonim & matriks AHP
│
├── models/
│   ├── ahp.py                  # Algoritma perhitungan nilai eigen & Consistency Ratio (CR)
│   ├── topsis.py               # Algoritma perhitungan matriks TOPSIS & ranking
│   └── recommender.py          # Engine integrasi scoring kriteria & rekomendasi
│
├── views/
│   ├── beranda.py              # Dashboard overview & statistik kuota dosen
│   ├── form.py                 # Form pencarian & rekomendasi dosen pembimbing
│   ├── distribusi.py           # Grafik distribusi & alokasi beban bimbingan
│   ├── riwayat.py              # Riwayat hasil rekomendasi dalam sesi
│   └── audit.py                # Transparansi kalkulasi AHP-TOPSIS (Auditability)
│
├── utils/
│   ├── charts.py               # Visualisasi grafik interaktif Plotly
│   ├── helper.py               # Utility logger & penanganan file
│   └── style.py                # Custom CSS styling UI Streamlit
│
└── tests/
    └── test_decision_models.py # Pengujian unit test AHP, TOPSIS, & Recommender
```

---

## 5. Fitur Utama Aplikasi

- **Dashboard Beranda**: Menyajikan statistik total dosen, kuota tersedia, dosen hampir penuh, dan grafik distribusi bimbingan.
- **Form Rekomendasi Interaktif**: Pengisian topik utama, sub-topik, metode penelitian, serta pencarian berbasis teks bebas (free-text NLP matching via sinonim keahlian).
- **Visualisasi Beban Dosen**: Grafik interaktif menggunakan Plotly untuk memantau status kuota dosen secara riil.
- **Transparansi & Audit Model**: Menyediakan perincian perhitungan matematis matriks AHP, pengujian nilai CR, pembobotan TOPSIS, hingga matriks jarak ideal.
- **Riwayat Rekomendasi Sesi**: Menyimpan hasil kalkulasi rekomendasi dan dapat diunduh dalam format laporan data.

---

## 6. Panduan Instalasi dan Penggunaan

### Prasyarat
- Python 3.10 atau versi yang lebih baru
- Git

### Langkah Instalasi

1. Clone repositori ke komputer lokal Anda:
   ```bash
   git clone https://github.com/wannnn27/skbm.git
   cd skbm
   ```

2. Buat dan aktifkan Virtual Environment:
   - **Linux / macOS / Git Bash:**
     ```bash
     python -m venv .venv
     source .venv/bin/activate
     ```
   - **Windows PowerShell:**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```

3. Install dependensi proyek:
   ```bash
   pip install -r requirements.txt
   ```

4. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run app.py
   ```
   Aplikasi akan terbuka otomatis di browser pada alamat `http://localhost:8501`.

---

## 7. Pengujian dan Validasi

Untuk menjalankan pengujian unit (unit testing) pada logika algoritma AHP, TOPSIS, dan engine rekomendasi:

```bash
pytest
```

---

## 8. Lisensi dan Kontribusi

Dikembangkan oleh Tim Program Studi Sistem Informasi, Universitas Ahmad Dahlan (UAD). Proyek ini ditujukan untuk peningkatan efisiensi operasional akademis dan penjaminan mutu bimbingan tugas akhir.
