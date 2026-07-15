"""Halaman Distribusi Bimbingan – tampilan admin program studi."""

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
    "Distribusi Bimbingan Dosen",
    "Pantau beban bimbingan dan ketersediaan kuota seluruh dosen pembimbing",
)

dosen_list = rec.dosen_list

# ── Filter & sort ─────────────────────────────────────────────────────────────
fc1, fc2 = st.columns([2, 1])
filter_status = fc1.selectbox(
    "Filter Status",
    ["Semua Dosen", "Tersedia (> 2 slot)", "Hampir Penuh (1–2 slot)", "Kuota Penuh"],
)
sort_by = fc2.selectbox("Urutkan berdasarkan", ["Sisa Kuota (naik)", "Sisa Kuota (turun)", "Nama Dosen"])

# Apply filter
filtered = dosen_list
if filter_status == "Tersedia (> 2 slot)":
    filtered = [d for d in dosen_list if d["sisa_kuota"] > 2]
elif filter_status == "Hampir Penuh (1–2 slot)":
    filtered = [d for d in dosen_list if 0 < d["sisa_kuota"] <= 2]
elif filter_status == "Kuota Penuh":
    filtered = [d for d in dosen_list if d["sisa_kuota"] <= 0]

# Apply sort
if sort_by == "Sisa Kuota (naik)":
    filtered = sorted(filtered, key=lambda d: d["sisa_kuota"])
elif sort_by == "Sisa Kuota (turun)":
    filtered = sorted(filtered, key=lambda d: -d["sisa_kuota"])
else:
    filtered = sorted(filtered, key=lambda d: d["nama_dosen"])

st.caption(f"Menampilkan {len(filtered)} dari {len(dosen_list)} dosen")

# ── Chart ─────────────────────────────────────────────────────────────────────
sec_head("Grafik Distribusi Bimbingan")
st.plotly_chart(bimbingan_chart(dosen_list), use_container_width=True)

divider()

# ── Kartu per dosen ───────────────────────────────────────────────────────────
sec_head("Detail Per Dosen")

for d in filtered:
    sisa  = d["sisa_kuota"]
    kuota = d["kuota_maksimal"]
    bimb  = d["jumlah_bimbingan"]
    pct   = int(bimb / kuota * 100) if kuota else 0

    if sisa <= 0:
        border = "#DC2626"
    elif sisa <= 2:
        border = "#D97706"
    else:
        border = "#059669"

    with st.container():
        st.markdown(
            f"<div style='background:#fff;border:1px solid #E2E8F0;border-left:4px solid {border};"
            f"border-radius:10px;padding:14px 20px;margin-bottom:10px;box-shadow:0 1px 3px rgba(0,0,0,.05)'>"
            f"<div style='display:flex;justify-content:space-between;align-items:flex-start'>"
            f"  <div>"
            f"    <strong style='color:#0F172A;font-size:.95rem'>{d['nama_dosen']}</strong><br>"
            f"    <span style='color:#64748B;font-size:.78rem'>{' &middot; '.join(d['keahlian'])}</span>"
            f"  </div>"
            f"  <div style='text-align:right'>"
            f"    {kuota_tag(sisa)}<br>"
            f"    <span style='font-size:.72rem;color:#94A3B8'>{bimb} / {kuota} mahasiswa</span>"
            f"  </div>"
            f"</div>"
            f"{kuota_bar_html(sisa, kuota)}"
            f"<div style='font-size:.7rem;color:#94A3B8;margin-top:4px'>Kapasitas terpakai: {pct}%</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

divider()

# ── Tabel ringkas ──────────────────────────────────────────────────────────────
with st.expander("Tabel Ringkas Seluruh Dosen"):
    rows = []
    for d in dosen_list:
        s = d["sisa_kuota"]
        rows.append({
            "ID": d["id"], "Nama Dosen": d["nama_dosen"],
            "Bidang Keahlian": " · ".join(d["keahlian"]),
            "Kuota": d["kuota_maksimal"],
            "Bimbingan": d["jumlah_bimbingan"],
            "Sisa": s,
            "Status": "Penuh" if s <= 0 else ("Hampir Penuh" if s <= 2 else "Tersedia"),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True,
        column_config={"Sisa": st.column_config.ProgressColumn("Sisa", format="%d", min_value=0, max_value=10)}
    )
    csv = pd.DataFrame(rows).to_csv(index=False).encode("utf-8")
    st.download_button("Unduh CSV", data=csv, file_name="distribusi_bimbingan.csv", mime="text/csv")
