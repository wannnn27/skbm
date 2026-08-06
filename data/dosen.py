"""
Loader data dosen dari CSV dan taksonomi topik penelitian.
Data diambil langsung dari dosen_pembimbing.csv.
"""

import os
import csv
from pathlib import Path

# ── Path CSV ──────────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "dosen_pembimbing.csv"


def load_dosen_csv() -> list[dict]:
    """
    Muat data dosen dari CSV.
    Returns list of dicts dengan key:
        id, nama_dosen, keahlian (list), kuota_maksimal (int),
        jumlah_bimbingan (int), sisa_kuota (int)
    """
    dosen_list = []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                nama = row["nama_dosen"].strip()
                if not nama:
                    continue
                keahlian_raw = row.get("bidang_keahlian", "").strip()
                keahlian = [k.strip() for k in keahlian_raw.split(";") if k.strip()]
                kuota = int(row["kuota_maksimal"])
                bimbingan = int(row["jumlah_bimbingan"])
                d_id = row["id"].strip()
            except (KeyError, ValueError):
                # Fallback jika baris CSV tidak menggunakan tanda petik untuk koma dalam nama
                raw_line = ",".join([v for v in row.values() if v is not None])
                parts = [p.strip() for p in raw_line.split(",")]
                if len(parts) < 5:
                    continue
                d_id = parts[0]
                bimbingan = int(parts[-1])
                kuota = int(parts[-2])
                keahlian_raw = parts[-3]
                keahlian = [k.strip() for k in keahlian_raw.split(";") if k.strip()]
                nama = ", ".join(parts[1:-3])

            dosen_list.append({
                "id": d_id,
                "nama_dosen": nama,
                "keahlian": keahlian,
                "kuota_maksimal": kuota,
                "jumlah_bimbingan": bimbingan,
                "sisa_kuota": kuota - bimbingan,
            })
    return dosen_list



# ── Sinonim / Alias Keahlian (normalisasi keyword pencarian) ─────────────────
# Memetakan kata kunci umum ke istilah di CSV agar matching lebih akurat.

SINONIM_KEAHLIAN: dict[str, list[str]] = {
    # Deep Learning & AI
    "deep learning":       ["Deep Learning", "Machine Learning", "Neural Network"],
    "machine learning":    ["Deep Learning", "Business Intelligence"],
    "kecerdasan buatan":   ["Deep Learning", "LLM"],
    "artificial intelligence": ["Deep Learning", "LLM"],
    "computer vision":     ["Deep Learning"],
    "nlp":                 ["LLM"],
    "natural language processing": ["LLM"],
    "llm":                 ["LLM"],
    "large language model": ["LLM"],
    "generative ai":       ["LLM", "Deep Learning"],

    # Data & Analitik
    "data mining":         ["Data Mining"],
    "process mining":      ["Process Mining"],
    "business intelligence": ["Business Intelligence"],
    "social media":        ["Social Media Analysis"],
    "analisis media sosial": ["Social Media Analysis"],
    "statistik":           ["Statistik PLS"],
    "pls":                 ["Statistik PLS"],
    "sem":                 ["Statistik PLS"],
    "visualisasi":         ["Visualisasi Informasi"],
    "dashboard":           ["Visualisasi Informasi", "Business Intelligence"],

    # Sistem Informasi & Manajemen
    "enterprise system":   ["Enterprise System"],
    "erp":                 ["Enterprise System"],
    "spk":                 ["Sistem Pendukung Keputusan"],
    "dss":                 ["Sistem Pendukung Keputusan"],
    "sistem pendukung":    ["Sistem Pendukung Keputusan"],
    "pengembangan sistem": ["Pengembangan Sistem Informasi"],
    "it governance":       ["IT Governance", "Tata Kelola TI"],
    "tata kelola":         ["Tata Kelola TI", "IT Governance"],
    "audit":               ["Audit SI"],
    "audit si":            ["Audit SI"],
    "supply chain":        ["Manajemen Rantai Pasok"],
    "rantai pasok":        ["Manajemen Rantai Pasok"],
    "scm":                 ["Manajemen Rantai Pasok"],

    # Proses Bisnis & Adopsi
    "analisis proses bisnis": ["Analisis Proses Bisnis"],
    "bpa":                 ["Analisis Proses Bisnis"],
    "adopsi teknologi":    ["Adopsi TI"],
    "adopsi ti":           ["Adopsi TI"],
    "tam":                 ["Adopsi TI"],
    "technology adoption": ["Adopsi TI"],
    "transformasi digital": ["Adopsi TI", "Analisis Proses Bisnis"],

    # Bisnis Digital & E-Commerce
    "e-commerce":          ["Business Intelligence", "Analisis Proses Bisnis"],
    "ecommerce":           ["Business Intelligence", "Analisis Proses Bisnis"],
    "marketplace":         ["Business Intelligence", "Analisis Proses Bisnis"],
    "bisnis digital":      ["Business Intelligence", "Adopsi TI"],
    "digital marketing":   ["Business Intelligence", "Social Media Analysis"],
    "pemasaran digital":   ["Business Intelligence", "Social Media Analysis"],
    "crm":                 ["Business Intelligence", "Enterprise System"],
    "customer relationship": ["Business Intelligence", "Enterprise System"],
    "supply chain digital": ["Manajemen Rantai Pasok", "Business Intelligence"],
    "startup":             ["Adopsi TI", "Business Intelligence"],
    "kewirausahaan":       ["Adopsi TI", "Business Intelligence"],
    "fintech":             ["Business Intelligence", "Keamanan Informasi"],
    "pembayaran digital":  ["Business Intelligence", "Keamanan Informasi"],
    "loyalitas pelanggan": ["Business Intelligence", "Statistik PLS"],
    "kepuasan pelanggan":  ["Statistik PLS", "Business Intelligence"],

    # Keamanan
    "keamanan informasi":  ["Keamanan Informasi", "Manajemen Risiko"],
    "cybersecurity":       ["Keamanan Informasi", "Manajemen Risiko"],
    "keamanan siber":      ["Keamanan Informasi", "Manajemen Risiko"],
    "keamanan":            ["Keamanan Informasi", "Manajemen Risiko"],
    "siber":               ["Keamanan Informasi"],
    "intrusi":             ["Keamanan Informasi", "Manajemen Risiko"],
    "serangan":            ["Keamanan Informasi"],
    "malware":             ["Keamanan Informasi"],
    "enkripsi":            ["Keamanan Informasi"],
    "kriptografi":         ["Keamanan Informasi"],
    "manajemen risiko":    ["Manajemen Risiko", "Keamanan Informasi"],
    "digital forensik":    ["Keamanan Informasi"],
    "forensik":            ["Keamanan Informasi"],

    # HCI & UX
    "hci":                 ["HCI", "Human Centered Computing", "Usability Testing"],
    "human computer interaction": ["HCI", "Human Centered Computing"],
    "user experience":     ["Usability Testing", "User Studies", "HCI"],
    "ux":                  ["Usability Testing", "HCI"],
    "usability":           ["Usability Testing"],
    "user study":          ["User Studies"],
    "ubiquitous":          ["Ubiquitous Computing"],
    "iot":                 ["Ubiquitous Computing"],
    "mobile":              ["Mobile Computing", "Mobile Development"],
    "mobile development":  ["Mobile Development"],

    # Web & Jaringan
    "web":                 ["Web Development"],
    "web development":     ["Web Development"],
    "jaringan":            ["Sistem Jaringan"],
    "network":             ["Sistem Jaringan"],
    "infrastruktur":       ["Sistem Jaringan"],

    # Multimedia & Gamifikasi
    "multimedia":          ["Multimedia"],
    "gamifikasi":          ["Gamifikasi"],
    "gamification":        ["Gamifikasi"],
    "edutainment":         ["Edutainment"],
    "e-learning":          ["Edutainment", "Multimedia"],
    "elearning":           ["Edutainment", "Multimedia"],
}


# ── Taksonomi Topik (selaras dengan keahlian di CSV) ─────────────────────────

TOPICS: dict[str, dict] = {
    "Kecerdasan Buatan & Machine Learning": {
        "deskripsi": "Deep Learning, Machine Learning, dan penerapannya",
        "keahlian_terkait": ["Deep Learning", "Business Intelligence", "LLM"],
        "subtopik": [
            "Deep Learning",
            "Machine Learning",
            "Computer Vision",
            "Natural Language Processing (NLP)",
            "Large Language Model (LLM)",
            "Sistem Rekomendasi",
            "Klasifikasi & Prediksi",
            "Pengolahan Citra",
        ],
    },
    "Analitik Data & Business Intelligence": {
        "deskripsi": "Data Mining, Process Mining, dan Analitik Bisnis",
        "keahlian_terkait": [
            "Data Mining", "Process Mining", "Business Intelligence",
            "Social Media Analysis", "Statistik PLS", "Visualisasi Informasi",
        ],
        "subtopik": [
            "Data Mining",
            "Process Mining",
            "Business Intelligence & Dashboard",
            "Social Media Analysis",
            "Sentiment Analysis",
            "Statistik & PLS-SEM",
            "Visualisasi Informasi",
            "Big Data Analytics",
        ],
    },
    "Sistem Pendukung Keputusan": {
        "deskripsi": "DSS, MCDM, dan Pengembangan Sistem Informasi",
        "keahlian_terkait": [
            "Sistem Pendukung Keputusan", "Pengembangan Sistem Informasi",
        ],
        "subtopik": [
            "Sistem Pendukung Keputusan (SPK/DSS)",
            "AHP (Analytic Hierarchy Process)",
            "TOPSIS",
            "SAW (Simple Additive Weighting)",
            "Profile Matching",
            "Pengembangan Sistem Informasi",
            "Sistem Informasi Manajemen",
        ],
    },
    "Sistem Informasi Perusahaan & Tata Kelola": {
        "deskripsi": "Enterprise System, IT Governance, Audit SI, dan Supply Chain",
        "keahlian_terkait": [
            "Enterprise System", "IT Governance", "Tata Kelola TI",
            "Audit SI", "Manajemen Rantai Pasok", "Analisis Proses Bisnis",
        ],
        "subtopik": [
            "Enterprise System (ERP/SAP)",
            "IT Governance (COBIT/ITIL)",
            "Audit Sistem Informasi",
            "Tata Kelola TI",
            "Analisis Proses Bisnis (BPA/BPM)",
            "Manajemen Rantai Pasok (SCM)",
            "Sistem Informasi Akuntansi",
        ],
    },
    "Keamanan Informasi": {
        "deskripsi": "Keamanan Siber, Digital Forensik, dan Manajemen Risiko",
        "keahlian_terkait": ["Keamanan Informasi", "Manajemen Risiko"],
        "subtopik": [
            "Keamanan Informasi & Siber",
            "Manajemen Risiko Keamanan",
            "Digital Forensik",
            "Kriptografi",
            "Network Security",
            "ISO 27001",
            "Keamanan Aplikasi Web",
        ],
    },
    "Human-Computer Interaction & UX": {
        "deskripsi": "HCI, Usability, UX, dan Mobile Computing",
        "keahlian_terkait": [
            "HCI", "Human Centered Computing", "Ubiquitous Computing",
            "Mobile Computing", "Usability Testing", "User Studies",
        ],
        "subtopik": [
            "Human-Computer Interaction (HCI)",
            "Usability Testing & Evaluasi",
            "User Experience (UX) Design",
            "Mobile Computing",
            "Ubiquitous Computing / IoT",
            "User Studies & Penelitian Pengguna",
            "Aksesibilitas Sistem",
        ],
    },
    "Pengembangan Aplikasi & Jaringan": {
        "deskripsi": "Web, Mobile, Multimedia, Jaringan, dan Edutainment",
        "keahlian_terkait": [
            "Web Development", "Mobile Development", "Multimedia",
            "Sistem Jaringan", "Edutainment",
        ],
        "subtopik": [
            "Web Development",
            "Mobile Development (Android/iOS)",
            "Sistem Jaringan & Infrastruktur",
            "Multimedia & Animasi",
            "Edutainment & E-Learning",
            "Cloud Computing",
            "Keamanan Jaringan",
        ],
    },
    "Gamifikasi & Visualisasi": {
        "deskripsi": "Gamifikasi, Visualisasi Informasi, dan Desain Interaktif",
        "keahlian_terkait": ["Gamifikasi", "Visualisasi Informasi"],
        "subtopik": [
            "Gamifikasi dalam Sistem Informasi",
            "Visualisasi Data & Informasi",
            "Desain Antarmuka Interaktif",
            "Serious Games",
            "Infografis",
        ],
    },
    "Adopsi Teknologi & Transformasi Digital": {
        "deskripsi": "Technology Adoption, TAM, dan Transformasi Digital",
        "keahlian_terkait": ["Adopsi TI"],
        "subtopik": [
            "Adopsi Teknologi Informasi",
            "Technology Acceptance Model (TAM)",
            "Transformasi Digital",
            "Difusi Inovasi",
            "Digital Literacy",
            "Change Management",
        ],
    },
    "Bisnis Digital & E-Commerce": {
        "deskripsi": "E-Commerce, Digital Marketing, CRM, dan Kewirausahaan Digital",
        "keahlian_terkait": [
            "Business Intelligence", "Analisis Proses Bisnis",
            "Adopsi TI", "Social Media Analysis",
            "Manajemen Rantai Pasok", "Statistik PLS",
        ],
        "subtopik": [
            "E-Commerce & Marketplace",
            "Digital Marketing & Media Sosial",
            "Customer Relationship Management (CRM)",
            "Supply Chain Digital",
            "Kewirausahaan Digital & Startup",
            "Fintech & Pembayaran Digital",
            "Loyalitas & Kepuasan Pelanggan",
            "Analitik Bisnis & BI Dashboard",
        ],
    },
    "Lainnya / Topik Bebas": {
        "deskripsi": "Topik di luar kategori yang tersedia – gunakan deskripsi minat penelitian di bawah",
        "keahlian_terkait": [],
        "subtopik": [],
    },
}

# ── Metode Penelitian ─────────────────────────────────────────────────────────

METODE_PENELITIAN: list[str] = [
    "Kuantitatif",
    "Kualitatif",
    "Mixed Method",
    "Studi Kasus",
    "Eksperimen",
    "Action Research",
    "Design Science Research (DSR)",
    "Survey",
]

# ── Peta Metode ke Bidang Keahlian ────────────────────────────────────────────

METODE_KEAHLIAN_MAP: dict[str, list[str]] = {
    "Kuantitatif":                 ["Statistik PLS", "Business Intelligence", "Data Mining", "Adopsi TI"],
    "Kualitatif":                  ["Analisis Proses Bisnis", "User Studies", "Adopsi TI"],
    "Mixed Method":                ["Analisis Proses Bisnis", "Adopsi TI", "HCI"],
    "Studi Kasus":                 ["Enterprise System", "IT Governance", "Pengembangan Sistem Informasi"],
    "Eksperimen":                  ["Deep Learning", "Usability Testing", "Keamanan Informasi"],
    "Action Research":             ["Analisis Proses Bisnis", "Pengembangan Sistem Informasi"],
    "Design Science Research (DSR)": ["Pengembangan Sistem Informasi", "Sistem Pendukung Keputusan", "Web Development"],
    "Survey":                      ["Adopsi TI", "Statistik PLS", "Social Media Analysis", "HCI"],
}

# ── Nama Kriteria & Bobot AHP ─────────────────────────────────────────────────

KRITERIA_LABEL: dict[str, str] = {
    "kesesuaian_topik":      "Kesesuaian Topik",
    "kesesuaian_subtopik":   "Kesesuaian Sub-Topik",
    "relevansi_keahlian":    "Relevansi Keahlian",
    "kesesuaian_metode":     "Kesesuaian Metode",
    "ketersediaan_kuota":    "Ketersediaan Kuota",
}

# ── Matriks Perbandingan Berpasangan AHP (5 kriteria, skala Saaty) ───────────
# Urutan: topik, subtopik, keahlian, metode, kuota

AHP_MATRIX: list[list[float]] = [
    [1,    3,    5,    7,    5   ],   # kesesuaian_topik
    [1/3,  1,    3,    5,    4   ],   # kesesuaian_subtopik
    [1/5,  1/3,  1,    3,    2   ],   # relevansi_keahlian
    [1/7,  1/5,  1/3,  1,    1/2 ],   # kesesuaian_metode
    [1/5,  1/4,  1/2,  2,    1   ],   # ketersediaan_kuota
]
