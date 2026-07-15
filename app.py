"""
Entrypoint aplikasi SPK Dosen Pembimbing.
Multi-page menggunakan st.navigation() (Streamlit ≥ 1.36).
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st

st.set_page_config(
    page_title="SPK Dosen Pembimbing – SI UAD",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inisialisasi session state global
if "riwayat" not in st.session_state:
    st.session_state.riwayat = []          # daftar rekomendasi yang tersimpan
if "form_result" not in st.session_state:
    st.session_state.form_result = None    # hasil form terakhir (belum disimpan)

# Sidebar branding
with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 8px'>
        <div style='font-size:.65rem;color:#64748B;font-weight:600;letter-spacing:.8px;
                    text-transform:uppercase;margin-bottom:4px'>Program Studi</div>
        <div style='font-size:.95rem;font-weight:700;color:#F1F5F9;line-height:1.3'>
            Sistem Informasi<br>
            <span style='font-size:.75rem;font-weight:400;color:#94A3B8'>
            Universitas Ahmad Dahlan
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    n_riwayat = len(st.session_state.riwayat)
    if n_riwayat > 0:
        st.caption(f"Riwayat sesi: **{n_riwayat}** rekomendasi")

pages = {
    "Beranda": [
        st.Page("views/beranda.py", title="Beranda", icon=":material/home:"),
    ],
    "Rekomendasi": [
        st.Page("views/form.py",    title="Form Rekomendasi",    icon=":material/edit_note:"),
    ],
    "Program Studi": [
        st.Page("views/distribusi.py", title="Distribusi Bimbingan", icon=":material/bar_chart:"),
        st.Page("views/riwayat.py",    title="Riwayat Rekomendasi",  icon=":material/history:"),
    ],
    "Sistem": [
        st.Page("views/audit.py", title="Audit Model", icon=":material/fact_check:"),
    ],
}

pg = st.navigation(pages)
pg.run()
