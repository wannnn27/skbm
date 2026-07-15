"""Halaman Audit Model – transparansi AHP dan TOPSIS."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
import numpy as np

from data.dosen import KRITERIA_LABEL, AHP_MATRIX
from models.recommender import DosenRecommender
from utils.style import inject_css, page_header, sec_head, divider
from utils.charts import criteria_weight_donut

inject_css()

@st.cache_resource
def get_rec():
    return DosenRecommender()

rec = get_rec()

page_header("Audit Model AHP-TOPSIS", "Transparansi dan verifikasi proses pengambilan keputusan")

# ── AHP Stats ─────────────────────────────────────────────────────────────────
ahp = rec.ahp_stats
c1, c2, c3, c4 = st.columns(4)
c1.metric("Consistency Ratio (CR)",  f"{ahp['cr']:.4f}")
c2.metric("Consistency Index (CI)",  f"{ahp['ci']:.4f}")
c3.metric("λ-max",                   f"{ahp['lambda_max']:.4f}")
c4.metric("Status Konsistensi",      "Konsisten" if ahp["is_consistent"] else "Perlu Ditinjau")

if ahp["is_consistent"]:
    st.success("Matriks perbandingan berpasangan AHP konsisten (CR ≤ 0.10). Bobot kriteria dapat diterima.")
else:
    st.error("CR > 0.10. Matriks perbandingan berpasangan perlu direvisi agar menghasilkan bobot yang valid.")

divider()

# ── Bobot & Donut ─────────────────────────────────────────────────────────────
col_donut, col_table = st.columns([1, 1.3])
with col_donut:
    sec_head("Distribusi Bobot Kriteria")
    st.plotly_chart(criteria_weight_donut(rec.weights, KRITERIA_LABEL), use_container_width=True)

with col_table:
    sec_head("Tabel Bobot Hasil AHP")
    w_rows = [{"Kriteria": KRITERIA_LABEL[k], "Kode": k, "Bobot (%)": round(v*100, 2)} for k, v in rec.weights.items()]
    st.dataframe(pd.DataFrame(w_rows), hide_index=True, use_container_width=True)
    st.caption(
        "Bobot dihitung dari matriks perbandingan berpasangan menggunakan metode normalisasi kolom "
        "(eigenvector approximation). CR = CI / RI, dengan RI = 1.12 untuk n=5."
    )

divider()

# ── Matriks AHP ───────────────────────────────────────────────────────────────
with st.expander("Matriks Perbandingan Berpasangan AHP"):
    crit_names = [KRITERIA_LABEL[k] for k in rec.weights.keys()]
    ahp_df = pd.DataFrame(AHP_MATRIX, index=crit_names, columns=crit_names)
    st.dataframe(ahp_df.round(3), use_container_width=True)
    st.markdown("""
    **Keterangan Skala Saaty:**  
    1 = sama penting · 3 = sedikit lebih penting · 5 = lebih penting  
    7 = sangat lebih penting · 9 = mutlak lebih penting  
    (nilai kebalikan untuk perbandingan arah sebaliknya)
    """)

# ── Metode Scoring ────────────────────────────────────────────────────────────
with st.expander("Penjelasan Metode Scoring per Kriteria"):
    st.markdown("""
| Kriteria | Metode Penghitungan |
|----------|----------------------|
| **C1 – Kesesuaian Topik** | Cosine similarity + keyword overlap antara topik utama dengan daftar keahlian dosen |
| **C2 – Kesesuaian Sub-Topik** | Keyword overlap antara sub-topik yang dipilih dengan keahlian dosen, diperkuat sinonim |
| **C3 – Relevansi Keahlian** | Overlap antara semua keyword (topik + sub-topik + ekspansi sinonim) dengan keahlian dosen |
| **C4 – Kesesuaian Metode** | Pemetaan metode penelitian ke bidang keahlian terkait, lalu overlap |
| **C5 – Ketersediaan Kuota** | Rasio sisa slot bimbingan terhadap kuota maksimal (data real dari CSV) |

Seluruh skor dinormalisasi ke rentang 0.0–1.0 sebelum dimasukkan ke TOPSIS.
    """)

# ── Penjelasan TOPSIS ─────────────────────────────────────────────────────────
with st.expander("Penjelasan Algoritma TOPSIS"):
    st.markdown("""
**TOPSIS** (Technique for Order of Preference by Similarity to Ideal Solution):

1. **Normalisasi** — matriks keputusan dinormalisasi secara Euclidean per kolom
2. **Pembobotan** — nilai ternormalisasi dikalikan bobot AHP
3. **Solusi Ideal** — tentukan solusi ideal positif (A⁺) dan negatif (A⁻)
4. **Jarak** — hitung jarak Euclidean setiap alternatif ke A⁺ dan A⁻
5. **Skor Preferensi** — `CC = d⁻ / (d⁺ + d⁻)`, makin tinggi makin baik
6. **Ranking** — alternatif diurutkan berdasarkan skor CC secara menurun

Seluruh kriteria bersifat **benefit** (semakin tinggi semakin baik).
    """)

divider()

# ── Data Dosen ────────────────────────────────────────────────────────────────
sec_head("Data Dosen (Sumber: dosen_pembimbing.csv)")
rows = []
for d in rec.dosen_list:
    rows.append({
        "ID": d["id"], "Nama Dosen": d["nama_dosen"],
        "Bidang Keahlian": " · ".join(d["keahlian"]),
        "Kuota Maks": d["kuota_maksimal"],
        "Bimbingan Aktif": d["jumlah_bimbingan"],
        "Sisa Slot": d["sisa_kuota"],
    })
st.dataframe(
    pd.DataFrame(rows), hide_index=True, use_container_width=True,
    column_config={
        "Sisa Slot": st.column_config.ProgressColumn("Sisa Slot", format="%d", min_value=0, max_value=10),
    }
)

# ── Riwayat debug ──────────────────────────────────────────────────────────────
res = st.session_state.get("form_result")
if res:
    with st.expander("Debug: Proses Rekomendasi Terakhir"):
        debug = res.get("debug", {})
        st.markdown("**Keyword yang digunakan dalam scoring:**")
        tags = " ".join(
            f"<span style='background:#EFF6FF;border:1px solid #BFDBFE;color:#1D4ED8;"
            f"font-size:.7rem;padding:2px 9px;border-radius:99px;margin:2px;display:inline-block'>{kw}</span>"
            for kw in sorted(set(debug.get("all_keywords", [])))
        )
        st.markdown(tags or "—", unsafe_allow_html=True)
        st.markdown("**Keahlian terkait topik yang dicocokkan:**")
        st.write(debug.get("topic_keahlian", []))
