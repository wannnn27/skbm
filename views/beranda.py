"""Halaman Beranda – Dashboard Program Studi."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd

from models.recommender import DosenRecommender
from utils.style import inject_css, page_header, sec_head, divider, kuota_tag, kuota_bar_html
from utils.charts import bimbingan_chart

inject_css()

@st.cache_resource
def get_rec():
    return DosenRecommender()

rec = get_rec()

page_header(
    "SPK Rekomendasi Dosen Pembimbing",
    "Sistem Pendukung Keputusan · Program Studi Sistem Informasi UAD",
    badge="AHP + TOPSIS · Multi-Criteria Decision Making",
)

# ── Stat cards ────────────────────────────────────────────────────────────────
dosen_list  = rec.dosen_list
total_dosen = len(dosen_list)
total_sisa  = sum(d["sisa_kuota"] for d in dosen_list)
penuh       = sum(1 for d in dosen_list if d["sisa_kuota"] <= 0)
hampir      = sum(1 for d in dosen_list if 0 < d["sisa_kuota"] <= 2)
n_riwayat   = len(st.session_state.riwayat)

c1, c2, c3, c4, c5 = st.columns(5)
for col, cls, val, lbl, sub in [
    (c1, "blue",  total_dosen, "Total Dosen", "pembimbing aktif"),
    (c2, "green", total_sisa,  "Slot Tersedia", "dari seluruh dosen"),
    (c3, "amber", hampir,      "Hampir Penuh", "sisa ≤ 2 slot"),
    (c4, "red",   penuh,       "Kuota Penuh",  "tidak menerima"),
    (c5, "blue",  n_riwayat,   "Riwayat Sesi", "rekomendasi tersimpan"),
]:
    col.markdown(
        f"<div class='stat-card {cls}'>"
        f"<div class='val'>{val}</div>"
        f"<div class='lbl'>{lbl}</div>"
        f"<div class='sub'>{sub}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

divider()

# ── Chart distribusi ──────────────────────────────────────────────────────────
col_chart, col_tbl = st.columns([1.4, 1])

with col_chart:
    sec_head("Distribusi Bimbingan Dosen", "Jumlah bimbingan aktif vs kuota maksimal")
    st.plotly_chart(bimbingan_chart(dosen_list), use_container_width=True)

with col_tbl:
    sec_head("Status Kuota Bimbingan")
    rows = []
    for d in dosen_list:
        sisa = d["sisa_kuota"]
        status = "Penuh" if sisa <= 0 else ("Hampir Penuh" if sisa <= 2 else "Tersedia")
        rows.append({
            "Nama Dosen":  d["nama_dosen"],
            "Bimbingan":   d["jumlah_bimbingan"],
            "Kuota":       d["kuota_maksimal"],
            "Sisa":        sisa,
            "Status":      status,
        })
    df_status = pd.DataFrame(rows)
    st.dataframe(
        df_status, hide_index=True, use_container_width=True, height=340,
        column_config={
            "Sisa": st.column_config.ProgressColumn("Sisa", format="%d", min_value=0, max_value=10),
            "Status": st.column_config.TextColumn("Status"),
        }
    )

divider()

# ── Akses Cepat ───────────────────────────────────────────────────────────────
sec_head("Akses Cepat")
q1, q2, q3, q4 = st.columns(4)
cards = [
    ("Form Rekomendasi",     "Proses rekomendasi dosen untuk mahasiswa baru",    "views/form.py"),
    ("Distribusi Bimbingan", "Pantau beban bimbingan seluruh dosen",             "views/distribusi.py"),
    ("Riwayat Rekomendasi",  f"{n_riwayat} rekomendasi tersimpan dalam sesi ini","views/riwayat.py"),
    ("Audit Model",          "Transparansi perhitungan AHP-TOPSIS",              "views/audit.py"),
]
for col, (title, desc, _) in zip([q1, q2, q3, q4], cards):
    col.markdown(
        f"<div style='background:#fff;border:1px solid #E2E8F0;border-radius:10px;"
        f"padding:16px;box-shadow:0 1px 4px rgba(0,0,0,.05);height:100%'>"
        f"<strong style='color:#0F172A'>{title}</strong><br>"
        f"<span style='color:#64748B;font-size:.78rem'>{desc}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )

# ── Peringatan dosen hampir penuh ─────────────────────────────────────────────
warn_dosen = [d for d in dosen_list if 0 < d["sisa_kuota"] <= 2]
full_dosen  = [d for d in dosen_list if d["sisa_kuota"] <= 0]

if full_dosen or warn_dosen:
    divider()
    sec_head("Perhatian Kuota")
    for d in full_dosen:
        st.error(f"**{d['nama_dosen']}** — kuota bimbingan penuh ({d['jumlah_bimbingan']}/{d['kuota_maksimal']})")
    for d in warn_dosen:
        st.warning(f"**{d['nama_dosen']}** — sisa {d['sisa_kuota']} slot bimbingan")
