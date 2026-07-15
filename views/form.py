"""Halaman Form Rekomendasi – input mahasiswa & tampilan hasil."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from datetime import datetime

from data.dosen import TOPICS, METODE_PENELITIAN, KRITERIA_LABEL
from models.recommender import DosenRecommender
from utils.style import inject_css, page_header, sec_head, divider, kuota_tag, kuota_bar_html
from utils.charts import radar_chart, ranking_bar_chart, criteria_comparison_bar

inject_css()

@st.cache_resource
def get_rec():
    return DosenRecommender()

rec = get_rec()
page_header("Form Rekomendasi Dosen Pembimbing", "Isi data mahasiswa dan topik penelitian untuk mendapatkan rekomendasi")

# ════════════════════════════════════════════════════════════════════════════════
# FORM INPUT
# ════════════════════════════════════════════════════════════════════════════════

with st.form("form_rekomendasi", clear_on_submit=False):
    # ── Identitas ──────────────────────────────────────────────────────────────
    sec_head("Data Mahasiswa")
    c1, c2, c3 = st.columns([2, 1.5, 1.5])
    nama = c1.text_input("Nama Lengkap *", placeholder="Masukkan nama lengkap")
    nim  = c2.text_input("NIM *", placeholder="Contoh: 2200018001")
    angkatan = c3.selectbox("Angkatan", [str(y) for y in range(2025, 2018, -1)])

    divider()

    # ── Topik ──────────────────────────────────────────────────────────────────
    sec_head("Topik & Minat Penelitian")
    st.markdown("<div class='step'><span class='step-n'>1</span> <strong>Topik Utama</strong></div>", unsafe_allow_html=True)
    topic_opts = list(TOPICS.keys())
    sel_topic  = st.selectbox("Topik Penelitian", ["— Pilih Topik —"] + topic_opts, label_visibility="collapsed")

    is_other   = sel_topic == "Lainnya / Topik Bebas"
    is_chosen  = not sel_topic.startswith("—")

    # Tampilkan deskripsi topik (kecuali topik Lainnya)
    if is_chosen and not is_other:
        st.caption(TOPICS[sel_topic]["deskripsi"])

    st.markdown(
        "<div class='step'><span class='step-n'>2</span> <strong>Sub-Topik</strong> "
        "<em style='font-weight:400;color:#64748B'>– mempersempit matching ke keahlian dosen "
        "(pilih satu atau lebih)</em></div>",
        unsafe_allow_html=True,
    )

    if is_other:
        # Topik bebas: tidak ada subtopik, arahkan ke kolom deskripsi
        st.info(
            "🗒️ **Topik Bebas dipilih** – subtopik tidak tersedia untuk kategori ini. "
            "Tuliskan topik penelitianmu secara detail di kolom **Deskripsi Minat Penelitian** "
            "di bawah agar sistem dapat mencocokkan dosen yang paling relevan.",
        )
        sel_subs = []
    else:
        sub_opts = TOPICS.get(sel_topic, {}).get("subtopik", []) if is_chosen else []
        if sub_opts:
            sel_subs = st.multiselect(
                "Sub-topik", sub_opts,
                label_visibility="collapsed",
                placeholder="Pilih sub-topik yang relevan...",
            )
        else:
            st.caption("⬆️ Pilih topik utama terlebih dahulu untuk melihat daftar sub-topik.")
            sel_subs = []

    st.markdown("<div class='step'><span class='step-n'>3</span> <strong>Metode Penelitian</strong> <em style='font-weight:400;color:#64748B'>(opsional)</em></div>", unsafe_allow_html=True)
    sel_method = st.selectbox("Metode", ["— Belum ditentukan —"] + METODE_PENELITIAN, label_visibility="collapsed")
    method = None if sel_method.startswith("—") else sel_method

    st.markdown(
        "<div class='step'><span class='step-n'>4</span> <strong>Deskripsi Minat Penelitian</strong> "
        "<em style='font-weight:400;color:#64748B'>(opsional – wajib jika pilih Lainnya)</em></div>",
        unsafe_allow_html=True,
    )
    free_text = st.text_area(
        "Deskripsi",
        label_visibility="collapsed",
        placeholder="Contoh: Saya ingin mengembangkan sistem klasifikasi penyakit berbasis deep learning menggunakan data citra medis...",
        height=90,
    )

    divider()
    submitted = st.form_submit_button("Proses Rekomendasi", type="primary", use_container_width=True)

# ── Validasi & proses ─────────────────────────────────────────────────────────

if submitted:
    errors = []
    if not nama.strip():
        errors.append("Nama lengkap wajib diisi.")
    if not nim.strip():
        errors.append("NIM wajib diisi.")
    # Topik "Lainnya" diperlakukan sebagai kosong → rekomendasi sepenuhnya dari free_text
    topic_val = "" if (sel_topic.startswith("—") or sel_topic == "Lainnya / Topik Bebas") else sel_topic
    # Untuk topik "Lainnya", wajib isi deskripsi
    if sel_topic == "Lainnya / Topik Bebas" and not free_text.strip():
        errors.append("Pilih topik 'Lainnya' wajib mengisi Deskripsi Minat Penelitian.")
    elif not topic_val and not free_text.strip():
        errors.append("Pilih topik penelitian atau isi deskripsi minat penelitian.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        tk = TOPICS.get(topic_val, {}).get("keahlian_terkait", [])
        with st.spinner("Memproses rekomendasi..."):
            ranking_df, debug = rec.recommend(
                topic=topic_val,
                subtopics=sel_subs,
                method=method,
                free_text=free_text.strip(),
                topic_keahlian=tk,
            )
        st.session_state.form_result = {
            "ranking":   ranking_df,
            "debug":     debug,
            "nama":      nama.strip(),
            "nim":       nim.strip(),
            "angkatan":  angkatan,
            "topic":     topic_val,
            "subtopics": sel_subs,
            "method":    method,
            "free_text": free_text.strip(),
            "all_kw":    debug["all_keywords"],
            "timestamp": datetime.now(),
            "saved":     False,
        }

# ════════════════════════════════════════════════════════════════════════════════
# HASIL REKOMENDASI
# ════════════════════════════════════════════════════════════════════════════════

res = st.session_state.get("form_result")
if not res:
    st.markdown("<div class='info'>Isi form di atas dan klik <strong>Proses Rekomendasi</strong> untuk melihat hasil.</div>", unsafe_allow_html=True)
    st.stop()

df: pd.DataFrame = res["ranking"]
all_kw     = res["all_kw"]
crit_keys  = list(rec.weights.keys())
top3       = df.head(3)

divider()
st.markdown("<div class='sec'><h3>Hasil Rekomendasi Dosen Pembimbing</h3></div>", unsafe_allow_html=True)

# Ringkasan identitas
parts = [
    f"<span style='margin-right:28px'><span style='font-size:.7rem;color:#64748B;font-weight:600'>NAMA</span><br><strong>{res['nama']}</strong></span>",
    f"<span style='margin-right:28px'><span style='font-size:.7rem;color:#64748B;font-weight:600'>NIM</span><br><strong>{res['nim']}</strong></span>",
    f"<span style='margin-right:28px'><span style='font-size:.7rem;color:#64748B;font-weight:600'>ANGKATAN</span><br><strong>{res['angkatan']}</strong></span>",
]
if res["topic"]:
    parts.append(f"<span style='margin-right:28px'><span style='font-size:.7rem;color:#64748B;font-weight:600'>TOPIK</span><br><strong>{res['topic']}</strong></span>")
if res["method"]:
    parts.append(f"<span><span style='font-size:.7rem;color:#64748B;font-weight:600'>METODE</span><br><strong>{res['method']}</strong></span>")
st.markdown(
    f"<div style='background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:14px 20px;"
    f"display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px'>{''.join(parts)}</div>",
    unsafe_allow_html=True,
)

# ── Top 3 cards ───────────────────────────────────────────────────────────────
rank_cls = ["r1", "r2", "r3"]
medals   = ["Peringkat 1", "Peringkat 2", "Peringkat 3"]
cols3    = st.columns(3)

for i, (_, row) in enumerate(top3.iterrows()):
    with cols3[i]:
        keahlian = row["keahlian"] if isinstance(row["keahlian"], list) else []
        matched  = rec.matched_expertise(keahlian, all_kw)
        m_tags   = "".join(f"<span class='tag tag-m'>{k}</span>" for k in matched[:4])
        o_tags   = "".join(f"<span class='tag'>{k}</span>" for k in keahlian if k not in matched)

        sisa     = int(row["sisa_kuota"])
        kuota    = int(row["kuota_maksimal"])
        bimb     = int(row["jumlah_bimbingan"])

        st.markdown(f"""
<div class='rcard {rank_cls[i]}'>
  <div style='font-size:.68rem;font-weight:700;color:#94A3B8;letter-spacing:.6px;margin-bottom:6px'>{medals[i]}</div>
  <div class='rname'>{row['nama_dosen']}</div>
  <div class='rscore'>{row['skor_topsis']:.1f}</div>
  <div class='rlbl'>Skor TOPSIS</div>
  <div style='margin-bottom:6px'>{kuota_tag(sisa)}&nbsp;<span style='color:#94A3B8;font-size:.7rem'>{bimb}/{kuota} mahasiswa</span></div>
  {kuota_bar_html(sisa, kuota)}
  <div style='margin-top:12px;line-height:2'>{m_tags}</div>
  <div style='line-height:2'>{o_tags}</div>
</div>""", unsafe_allow_html=True)
        st.markdown("")
        crit_scores = {KRITERIA_LABEL[k]: row.get(k, 0) for k in crit_keys}
        st.plotly_chart(radar_chart(crit_scores, row["nama_dosen"]), use_container_width=True, key=f"radar_{i}")

divider()

# ── Ranking bar + perbandingan ────────────────────────────────────────────────
col_bar, col_cmp = st.columns([1, 1.3])
with col_bar:
    sec_head("Ranking Semua Dosen")
    st.plotly_chart(ranking_bar_chart(df), use_container_width=True)
with col_cmp:
    sec_head("Perbandingan Kriteria – Top 3")
    st.plotly_chart(criteria_comparison_bar(top3, crit_keys, KRITERIA_LABEL), use_container_width=True)

# ── Tabel lengkap ──────────────────────────────────────────────────────────────
with st.expander("Tabel Lengkap Skor Semua Dosen"):
    disp = df[["rank", "nama_dosen", "skor_topsis", "sisa_kuota"] + crit_keys].copy()
    disp.columns = ["Rank","Nama Dosen","Skor TOPSIS","Sisa Kuota"] + [KRITERIA_LABEL[k] for k in crit_keys]
    st.dataframe(
        disp, hide_index=True, use_container_width=True,
        column_config={
            "Skor TOPSIS": st.column_config.ProgressColumn(format="%.1f", min_value=0, max_value=100),
            **{KRITERIA_LABEL[k]: st.column_config.ProgressColumn(format="%.1f", min_value=0, max_value=100) for k in crit_keys},
        }
    )

divider()

# ── Simpan ke riwayat ─────────────────────────────────────────────────────────
already_saved = res.get("saved", False)

if already_saved:
    st.success("Rekomendasi ini sudah disimpan ke riwayat program studi.")
else:
    col_save, col_reset = st.columns([2, 1])
    with col_save:
        if st.button("Simpan ke Riwayat Program Studi", type="primary", use_container_width=True):
            entry = dict(res)
            entry["saved"] = True
            st.session_state.riwayat.append(entry)
            st.session_state.form_result["saved"] = True
            st.success(f"Rekomendasi untuk **{res['nama']}** ({res['nim']}) berhasil disimpan.")
            st.rerun()
    with col_reset:
        if st.button("Buat Rekomendasi Baru", use_container_width=True):
            st.session_state.form_result = None
            st.rerun()

# ── Ekspor ─────────────────────────────────────────────────────────────────────
with st.expander("Ekspor Hasil"):
    top3_display = top3[["rank","nama_dosen","skor_topsis","sisa_kuota"] + crit_keys].copy()
    top3_display.columns = ["Rank","Nama Dosen","Skor TOPSIS","Sisa Kuota"] + [KRITERIA_LABEL[k] for k in crit_keys]
    csv_bytes = top3_display.to_csv(index=False).encode("utf-8")
    fn = f"rekomendasi_{res['nim']}_{res['timestamp'].strftime('%Y%m%d_%H%M')}.csv"
    st.download_button("Unduh CSV (Top 3)", data=csv_bytes, file_name=fn, mime="text/csv")

    # Laporan teks
    lines = [
        "REKOMENDASI DOSEN PEMBIMBING SKRIPSI",
        "Program Studi Sistem Informasi – Universitas Ahmad Dahlan",
        "="*55,
        f"Nama     : {res['nama']}",
        f"NIM      : {res['nim']}",
        f"Angkatan : {res['angkatan']}",
        f"Topik    : {res['topic'] or '-'}",
        f"Metode   : {res['method'] or '-'}",
        f"Tanggal  : {res['timestamp'].strftime('%d %B %Y %H:%M')}",
        "="*55,
    ]
    for _, row in top3.iterrows():
        lines += [
            f"\nPeringkat {int(row['rank'])} – {row['nama_dosen']}",
            f"  Skor TOPSIS  : {row['skor_topsis']:.2f}",
            f"  Sisa Kuota   : {int(row['sisa_kuota'])} slot",
            f"  Keahlian     : {'; '.join(row['keahlian'])}",
        ]
    lines.append("\n" + "="*55)
    txt = "\n".join(lines)
    st.download_button(
        "Unduh Laporan TXT",
        data=txt.encode("utf-8"),
        file_name=fn.replace(".csv", ".txt"),
        mime="text/plain",
    )
