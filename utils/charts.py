"""
Tambahan chart untuk distribusi bimbingan dosen.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np


# ── Warna institusi ───────────────────────────────────────────────────────────

C_OK    = "#059669"
C_WARN  = "#D97706"
C_FULL  = "#DC2626"
C_BLUE  = "#1D4ED8"
C_LIGHT = "#BFDBFE"
C_GRAY  = "#94A3B8"


def bimbingan_chart(dosen_list: list[dict]) -> go.Figure:
    """
    Grouped bar chart: jumlah_bimbingan vs kuota_maksimal per dosen.
    """
    names     = [d["nama_dosen"].split()[-1] for d in dosen_list]  # nama belakang
    full_names= [d["nama_dosen"] for d in dosen_list]
    bimbingan = [d["jumlah_bimbingan"] for d in dosen_list]
    kuota     = [d["kuota_maksimal"] for d in dosen_list]
    sisa      = [d["sisa_kuota"] for d in dosen_list]

    bar_colors = [
        C_FULL if s <= 0 else (C_WARN if s <= 2 else C_OK)
        for s in sisa
    ]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Bimbingan Aktif",
        x=full_names,
        y=bimbingan,
        marker_color=bar_colors,
        text=bimbingan,
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Bimbingan: %{y}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        name="Kuota Maks",
        x=full_names,
        y=kuota,
        mode="markers+lines",
        marker=dict(size=8, color=C_BLUE, symbol="diamond"),
        line=dict(color=C_BLUE, width=1.5, dash="dot"),
        hovertemplate="<b>%{x}</b><br>Kuota: %{y}<extra></extra>",
    ))
    fig.update_layout(
        xaxis=dict(tickfont=dict(size=10), tickangle=-20),
        yaxis=dict(title="Jumlah", gridcolor="#F1F5F9"),
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        legend=dict(orientation="h", y=1.1),
        margin=dict(l=10, r=10, t=30, b=60),
        height=340,
        bargap=0.35,
    )
    return fig


def radar_chart(criteria_scores: dict[str, float], name: str) -> go.Figure:
    labels = list(criteria_scores.keys())
    vals   = list(criteria_scores.values())
    vals_c = vals + [vals[0]]
    lbl_c  = labels + [labels[0]]

    fig = go.Figure(go.Scatterpolar(
        r=vals_c, theta=lbl_c, fill="toself",
        fillcolor="rgba(29,78,216,0.12)",
        line=dict(color=C_BLUE, width=2), name=name,
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="#F8FAFC",
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(size=9, color=C_GRAY), gridcolor="#E2E8F0"),
            angularaxis=dict(tickfont=dict(size=10, color="#334155"), gridcolor="#E2E8F0"),
        ),
        showlegend=False, paper_bgcolor="#fff", plot_bgcolor="#fff",
        margin=dict(l=40, r=40, t=30, b=30), height=260,
    )
    return fig


def ranking_bar_chart(ranking_df: pd.DataFrame) -> go.Figure:
    df     = ranking_df.sort_values("skor_topsis", ascending=True).copy()
    colors = []
    for _, r in df.iterrows():
        rk = r["rank"]
        colors.append(C_WARN if rk == 1 else (C_GRAY if rk == 2 else ("#92400E" if rk == 3 else "#CBD5E1")))

    fig = go.Figure(go.Bar(
        x=df["skor_topsis"], y=df["nama_dosen"], orientation="h",
        marker=dict(color=colors),
        text=[f"{v:.1f}" for v in df["skor_topsis"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Skor: %{x:.2f}<extra></extra>",
    ))
    fig.update_layout(
        xaxis=dict(range=[0, 110], gridcolor="#F1F5F9"),
        yaxis=dict(tickfont=dict(size=11)),
        plot_bgcolor="#fff", paper_bgcolor="#fff",
        margin=dict(l=10, r=50, t=10, b=10),
        height=380, bargap=0.3,
    )
    return fig


def criteria_weight_donut(weights: dict[str, float], labels: dict[str, str]) -> go.Figure:
    keys  = list(weights.keys())
    vals  = [weights[k] * 100 for k in keys]
    lbs   = [labels.get(k, k) for k in keys]
    colors = [C_BLUE, "#6D28D9", "#0EA5E9", C_OK, C_WARN]

    fig = go.Figure(go.Pie(
        labels=lbs, values=vals, hole=0.55,
        marker=dict(colors=colors, line=dict(color="#fff", width=2)),
        textinfo="label+percent", textfont=dict(size=10),
        hovertemplate="<b>%{label}</b><br>%{value:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        showlegend=False, paper_bgcolor="#fff",
        margin=dict(l=10, r=10, t=10, b=10), height=240,
    )
    return fig


def criteria_comparison_bar(
    top3_df: pd.DataFrame,
    criteria_keys: list[str],
    criteria_labels: dict[str, str],
) -> go.Figure:
    colors = [C_WARN, C_GRAY, "#92400E"]
    lbs    = [criteria_labels.get(k, k) for k in criteria_keys]
    fig    = go.Figure()
    for i, (_, row) in enumerate(top3_df.iterrows()):
        fig.add_trace(go.Bar(
            name=row["nama_dosen"],
            x=lbs,
            y=[row.get(k, 0) for k in criteria_keys],
            marker=dict(color=colors[i] if i < 3 else C_GRAY, opacity=.85),
            hovertemplate=f"<b>{row['nama_dosen']}</b><br>%{{x}}: %{{y:.1f}}<extra></extra>",
        ))
    fig.update_layout(
        barmode="group",
        xaxis=dict(tickfont=dict(size=10)),
        yaxis=dict(range=[0, 110], gridcolor="#F1F5F9"),
        plot_bgcolor="#fff", paper_bgcolor="#fff",
        legend=dict(orientation="h", y=-0.2, font=dict(size=10)),
        margin=dict(l=10, r=10, t=10, b=60), height=280, bargap=0.15,
    )
    return fig
