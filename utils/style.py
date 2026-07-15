"""CSS bersama untuk semua halaman."""

SHARED_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family:'Inter',sans-serif; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #0F172A !important;
}
section[data-testid="stSidebar"] * { color: #E2E8F0 !important; }
section[data-testid="stSidebar"] .stRadio label { color: #CBD5E1 !important; }
section[data-testid="stSidebar"] hr { border-color: #334155 !important; }

/* ── Page header ── */
.page-header {
    background: linear-gradient(130deg, #1E3A5F 0%, #1D4ED8 60%, #1E40AF 100%);
    border-radius: 12px; padding: 24px 32px; margin-bottom: 24px;
    border-bottom: 3px solid #1D4ED8;
}
.page-header h1 { color:#fff!important; font-size:1.5rem!important; font-weight:800!important; margin:0 0 4px!important; letter-spacing:-.3px; }
.page-header p  { color:#BFDBFE; font-size:.88rem; margin:0; }
.page-header .badge {
    display:inline-block; margin-top:10px;
    background:rgba(255,255,255,.15); border:1px solid rgba(255,255,255,.25);
    color:#DBEAFE; font-size:.7rem; font-weight:600;
    padding:3px 12px; border-radius:99px; letter-spacing:.4px;
}

/* ── Stat card ── */
.stat-card {
    background:#fff; border-radius:10px; padding:18px 20px;
    border:1px solid #E2E8F0; border-left:4px solid #1D4ED8;
    box-shadow:0 1px 4px rgba(0,0,0,.06);
}
.stat-card.green  { border-left-color:#059669; }
.stat-card.amber  { border-left-color:#D97706; }
.stat-card.red    { border-left-color:#DC2626; }
.stat-card .val   { font-size:1.8rem; font-weight:800; color:#0F172A; line-height:1; }
.stat-card .lbl   { font-size:.75rem; color:#64748B; margin-top:4px; font-weight:500; }
.stat-card .sub   { font-size:.7rem; color:#94A3B8; margin-top:2px; }

/* ── Section heading ── */
.sec {margin:20px 0 8px;}
.sec h3 {font-size:.95rem!important;font-weight:700!important;color:#1E293B!important;margin:0!important;}
.sec p  {font-size:.78rem;color:#64748B;margin:2px 0 0;}

/* ── Divider ── */
.div { height:1px; background:#E2E8F0; margin:20px 0; }

/* ── Step box ── */
.step {background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:12px 16px;margin-bottom:10px;}
.step-n {
    background:#1D4ED8; color:#fff; border-radius:50%;
    width:22px; height:22px; font-size:.72rem; font-weight:700;
    display:inline-flex; align-items:center; justify-content:center;
    margin-right:8px; vertical-align:middle;
}

/* ── Rank cards ── */
.rcard {background:#fff;border-radius:12px;padding:18px 20px;border:1px solid #E2E8F0;
        box-shadow:0 2px 8px rgba(0,0,0,.07);position:relative;height:100%;}
.rcard.r1 {border-top:3px solid #D97706;}
.rcard.r2 {border-top:3px solid #6B7280;}
.rcard.r3 {border-top:3px solid #92400E;}
.rcard .rname  {font-size:1rem;font-weight:700;color:#0F172A;margin-bottom:2px;}
.rcard .rscore {font-size:2rem;font-weight:800;color:#1D4ED8;line-height:1;}
.rcard .rlbl   {font-size:.68rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.5px;margin-bottom:10px;}

/* ── Tags ── */
.tag {display:inline-block;background:#EFF6FF;border:1px solid #BFDBFE;color:#1D4ED8;
      font-size:.7rem;padding:2px 9px;border-radius:99px;margin:2px;}
.tag-m {background:#ECFDF5;border-color:#A7F3D0;color:#065F46;}
.tag-a {background:#FEF3C7;border-color:#FDE68A;color:#92400E;}
.tag-r {background:#FEF2F2;border-color:#FECACA;color:#991B1B;}

/* ── Kuota bar ── */
.qbar-bg {background:#E2E8F0;border-radius:99px;height:6px;overflow:hidden;margin-top:6px;}
.qbar-f  {height:6px;border-radius:99px;}

/* ── Info box ── */
.info {background:#EFF6FF;border:1px solid #BFDBFE;border-radius:10px;
       padding:14px 18px;color:#1E40AF;font-size:.84rem;line-height:1.6;}

/* ── Print ── */
@media print {
    section[data-testid="stSidebar"], .stButton, [data-testid="stHeader"] { display:none!important; }
    .rcard { break-inside:avoid; }
}
</style>
"""


def inject_css():
    import streamlit as st
    st.markdown(SHARED_CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str, badge: str = ""):
    import streamlit as st
    badge_html = f"<span class='badge'>{badge}</span>" if badge else ""
    st.markdown(
        f"<div class='page-header'><h1>{title}</h1><p>{subtitle}</p>{badge_html}</div>",
        unsafe_allow_html=True,
    )


def sec_head(title: str, desc: str = ""):
    import streamlit as st
    st.markdown(
        f"<div class='sec'><h3>{title}</h3>" + (f"<p>{desc}</p>" if desc else "") + "</div>",
        unsafe_allow_html=True,
    )


def divider():
    import streamlit as st
    st.markdown("<div class='div'></div>", unsafe_allow_html=True)


def kuota_tag(sisa: int) -> str:
    if sisa <= 0:
        return "<span class='tag tag-r'>Kuota Penuh</span>"
    elif sisa <= 2:
        return f"<span class='tag tag-a'>Sisa {sisa} Slot</span>"
    return f"<span class='tag tag-m'>Tersedia · {sisa} Slot</span>"


def kuota_bar_html(sisa: int, kuota_max: int) -> str:
    pct = max(0, min(100, int(sisa / kuota_max * 100))) if kuota_max else 0
    color = "#059669" if sisa >= 3 else ("#D97706" if sisa > 0 else "#DC2626")
    return (
        f"<div class='qbar-bg'>"
        f"<div class='qbar-f' style='width:{pct}%;background:{color}'></div>"
        f"</div>"
    )
