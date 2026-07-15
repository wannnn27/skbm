"""Halaman Riwayat Rekomendasi – histori seluruh rekomendasi dalam sesi."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from io import StringIO

from utils.style import inject_css, page_header, sec_head, divider

inject_css()
page_header("Riwayat Rekomendasi", "Seluruh rekomendasi yang telah disimpan dalam sesi ini")

riwayat: list[dict] = st.session_state.get("riwayat", [])

if not riwayat:
    st.markdown(
        "<div class='info'>Belum ada rekomendasi yang disimpan. "
        "Proses rekomendasi melalui <strong>Form Rekomendasi</strong> dan klik "
        "<strong>Simpan ke Riwayat Program Studi</strong>.</div>",
        unsafe_allow_html=True,
    )
    st.stop()

# ── Stat ringkas ──────────────────────────────────────────────────────────────
st.caption(f"Total tersimpan: **{len(riwayat)}** rekomendasi")

# ── Filter ─────────────────────────────────────────────────────────────────────
col_f1, col_f2 = st.columns([2, 2])
angkatan_list = sorted({r["angkatan"] for r in riwayat}, reverse=True)
filter_ak = col_f1.selectbox("Filter Angkatan", ["Semua"] + angkatan_list)
dosen_all = sorted({r["ranking"]["nama_dosen"].iloc[0] for r in riwayat})
filter_dosen = col_f2.selectbox("Filter Dosen Terekomendasi (#1)", ["Semua"] + dosen_all)

filtered = riwayat
if filter_ak != "Semua":
    filtered = [r for r in filtered if r["angkatan"] == filter_ak]
if filter_dosen != "Semua":
    filtered = [r for r in filtered if r["ranking"]["nama_dosen"].iloc[0] == filter_dosen]

st.caption(f"Menampilkan {len(filtered)} dari {len(riwayat)}")
divider()

# ── Tabel ringkasan ────────────────────────────────────────────────────────────
sec_head("Tabel Ringkasan")
rows = []
for r in filtered:
    top3 = r["ranking"].head(3)
    rows.append({
        "Waktu":      r["timestamp"].strftime("%d/%m/%Y %H:%M"),
        "Nama":       r["nama"],
        "NIM":        r["nim"],
        "Angkatan":   r["angkatan"],
        "Topik":      r["topic"] or "(teks bebas)",
        "Metode":     r["method"] or "-",
        "Dosen #1":   top3.iloc[0]["nama_dosen"] if len(top3) > 0 else "-",
        "Skor #1":    f"{top3.iloc[0]['skor_topsis']:.1f}" if len(top3) > 0 else "-",
        "Dosen #2":   top3.iloc[1]["nama_dosen"] if len(top3) > 1 else "-",
        "Dosen #3":   top3.iloc[2]["nama_dosen"] if len(top3) > 2 else "-",
    })

df_table = pd.DataFrame(rows)
st.dataframe(df_table, hide_index=True, use_container_width=True, height=min(40 + len(rows) * 38, 500))

# ── Ekspor ─────────────────────────────────────────────────────────────────────
divider()
sec_head("Ekspor Data")
col_e1, col_e2 = st.columns(2)
with col_e1:
    csv = df_table.to_csv(index=False).encode("utf-8")
    st.download_button("Unduh Riwayat CSV", data=csv, file_name="riwayat_rekomendasi.csv", mime="text/csv", use_container_width=True)

with col_e2:
    if st.button("Hapus Semua Riwayat", use_container_width=True, type="secondary"):
        st.session_state.riwayat = []
        st.rerun()

divider()

# ── Detail per entri ──────────────────────────────────────────────────────────
sec_head("Detail Rekomendasi")
for idx, r in enumerate(reversed(filtered)):
    top1 = r["ranking"].iloc[0]
    with st.expander(
        f"[{r['timestamp'].strftime('%d/%m %H:%M')}] {r['nama']} ({r['nim']}) "
        f"→ {top1['nama_dosen']} ({top1['skor_topsis']:.1f})"
    ):
        c1, c2 = st.columns([1.2, 1])
        with c1:
            st.markdown(f"**Nama:** {r['nama']}")
            st.markdown(f"**NIM:** {r['nim']} &nbsp;|&nbsp; **Angkatan:** {r['angkatan']}")
            st.markdown(f"**Topik:** {r['topic'] or '—'}")
            if r.get("subtopics"):
                st.markdown(f"**Sub-topik:** {', '.join(r['subtopics'])}")
            st.markdown(f"**Metode:** {r['method'] or '—'}")
            if r.get("free_text"):
                st.markdown(f"**Deskripsi Bebas:** _{r['free_text']}_")
        with c2:
            from data.dosen import KRITERIA_LABEL
            crit_keys = list(KRITERIA_LABEL.keys())
            top3_r = r["ranking"].head(3)
            for _, row in top3_r.iterrows():
                sisa = int(row["sisa_kuota"])
                color = "#059669" if sisa >= 3 else ("#D97706" if sisa > 0 else "#DC2626")
                st.markdown(
                    f"**#{int(row['rank'])}** {row['nama_dosen']} — "
                    f"Skor: **{row['skor_topsis']:.1f}** &nbsp;"
                    f"<span style='color:{color};font-size:.8rem'>({sisa} slot)</span>",
                    unsafe_allow_html=True,
                )
