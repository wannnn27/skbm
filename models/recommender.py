"""
Mesin rekomendasi dosen pembimbing – AHP + TOPSIS.
Data dosen dibaca langsung dari CSV (data real).
Matching berbasis keyword Bahasa Indonesia + sinonim.
"""

from __future__ import annotations

import re
import math
from typing import Optional
from collections import Counter

import numpy as np
import pandas as pd

from data.dosen import (
    load_dosen_csv,
    SINONIM_KEAHLIAN,
    METODE_KEAHLIAN_MAP,
    KRITERIA_LABEL,
    AHP_MATRIX,
)
from models.ahp import ahp_result
from models.topsis import rank_dosen


# ── Utilitas teks ─────────────────────────────────────────────────────────────

def _tokens(text: str) -> list[str]:
    """Tokenisasi teks → kata lowercase."""
    return re.findall(r"[a-zA-Z0-9]+", text.lower())


def _cosine(a: str, b: str) -> float:
    """Cosine similarity berbasis term-frequency dua teks."""
    ca, cb = Counter(_tokens(a)), Counter(_tokens(b))
    vocab  = set(ca) | set(cb)
    if not vocab:
        return 0.0
    dot  = sum(ca[w] * cb[w] for w in vocab)
    mag  = math.sqrt(sum(v**2 for v in ca.values())) * math.sqrt(sum(v**2 for v in cb.values()))
    return dot / mag if mag else 0.0


def _expand_via_sinonim(keywords: list[str]) -> list[str]:
    """
    Perluas keyword dengan sinonim/alias dari SINONIM_KEAHLIAN.
    Hasilkan list bidang keahlian CSV yang relevan.
    """
    expanded: set[str] = set()
    for kw in keywords:
        kw_lower = kw.lower().strip()
        # Tambahkan aslinya
        expanded.add(kw)
        # Cari di sinonim
        for alias, targets in SINONIM_KEAHLIAN.items():
            if alias in kw_lower or kw_lower in alias:
                expanded.update(targets)
    return list(expanded)


def _overlap(query: list[str], target: list[str]) -> float:
    """
    Hitung overlap score antara query keywords dan target keahlian.
    Menggunakan exact match + partial match + cosine per pasangan.
    Skor 0.0–1.0.
    """
    if not query or not target:
        return 0.0

    q_lower = [q.lower() for q in query]
    t_lower = [t.lower() for t in target]

    score = 0.0
    hits  = 0.0

    for q in q_lower:
        best = 0.0
        for t in t_lower:
            if q == t:
                best = max(best, 1.0)
            elif q in t or t in q:
                best = max(best, 0.7)
            else:
                best = max(best, _cosine(q, t) * 0.6)
        score += best
        hits  += 1.0

    return min(score / hits, 1.0) if hits else 0.0


# ── Kelas utama ───────────────────────────────────────────────────────────────

class DosenRecommender:
    """
    Sistem rekomendasi dosen pembimbing berbasis AHP-TOPSIS.
    Data diambil dari dosen_pembimbing.csv secara real-time.
    """

    CRITERIA = list(KRITERIA_LABEL.keys())

    def __init__(self) -> None:
        self._dosen: list[dict] = load_dosen_csv()
        self._ahp   = ahp_result(AHP_MATRIX, self.CRITERIA)

    # ── Properti ─────────────────────────────────────────────────────────────

    @property
    def dosen_list(self) -> list[dict]:
        return self._dosen

    @property
    def weights(self) -> dict[str, float]:
        return self._ahp["weights"]

    @property
    def ahp_stats(self) -> dict:
        return {k: v for k, v in self._ahp.items() if k != "weights"}

    @property
    def criteria_labels(self) -> dict[str, str]:
        return KRITERIA_LABEL

    # ── Scoring individual ────────────────────────────────────────────────────

    def _c1_topik(self, dosen: dict, topic: str, topic_keahlian: list[str]) -> float:
        """C1: Kesesuaian Topik Utama."""
        if not topic:
            return 0.4
        # Cocokkan keahlian terkait topik dengan keahlian dosen
        exp = _expand_via_sinonim(topic_keahlian or [topic])
        base = _overlap(exp, dosen["keahlian"])
        # Boost via cosine antara nama topik dan joined keahlian dosen
        cos  = _cosine(topic, " ".join(dosen["keahlian"]))
        return min(base * 0.7 + cos * 0.3, 1.0)

    def _c2_subtopik(self, dosen: dict, subtopics: list[str]) -> float:
        """C2: Kesesuaian Sub-Topik."""
        if not subtopics:
            return 0.3
        expanded = _expand_via_sinonim(subtopics)
        return _overlap(expanded, dosen["keahlian"])

    def _c3_keahlian(self, dosen: dict, all_kw: list[str]) -> float:
        """C3: Relevansi Keahlian (semua keyword gabungan)."""
        if not all_kw:
            return 0.2
        return _overlap(all_kw, dosen["keahlian"])

    def _c4_metode(self, dosen: dict, method: Optional[str]) -> float:
        """C4: Kesesuaian Metode Penelitian."""
        if not method:
            return 0.5  # netral
        target = METODE_KEAHLIAN_MAP.get(method, [])
        if not target:
            return 0.5
        base = _overlap(target, dosen["keahlian"])
        return base * 0.8 + 0.2  # minimal 0.2

    def _c5_kuota(self, dosen: dict) -> float:
        """C5: Ketersediaan Kuota Bimbingan."""
        kuota_max = dosen["kuota_maksimal"]
        sisa      = dosen["sisa_kuota"]
        if kuota_max <= 0:
            return 0.0
        ratio = sisa / kuota_max
        # Dosen penuh = 0, sisa banyak = 1; threshold: sisa < 2 dianggap hampir penuh
        if sisa <= 0:
            return 0.0
        elif sisa == 1:
            return 0.25
        elif sisa == 2:
            return 0.55
        else:
            return min(ratio * 1.2, 1.0)

    # ── Rekomendasi utama ─────────────────────────────────────────────────────

    def recommend(
        self,
        topic: str,
        subtopics: list[str],
        method: Optional[str],
        free_text: str = "",
        topic_keahlian: list[str] | None = None,
    ) -> tuple[pd.DataFrame, dict]:
        """
        Hasilkan ranking rekomendasi dosen.

        Returns
        -------
        ranking_df : DataFrame dengan rank, nama, skor_topsis, per-kriteria
        debug_info : dict informasi proses
        """
        from data.dosen import TOPICS as TOPIC_MAP

        # Keahlian terkait topik utama
        tk = topic_keahlian or []
        if not tk and topic in TOPIC_MAP:
            tk = TOPIC_MAP[topic].get("keahlian_terkait", [])

        # Gabungkan semua keyword untuk C3
        all_kw: list[str] = list(set(
            ([topic] if topic else [])
            + subtopics
            + tk
            + _expand_via_sinonim(([topic] if topic else []) + subtopics)
        ))

        # Tambahkan kata kunci dari teks bebas
        if free_text:
            tokens_bebas = [w for w in _tokens(free_text) if len(w) > 3]
            all_kw += tokens_bebas
            # Cari sinonim dari teks bebas
            all_kw += _expand_via_sinonim(tokens_bebas)

        scores_per_dosen: dict[str, dict[str, float]] = {}
        for dosen in self._dosen:
            d_id = dosen["id"]
            scores_per_dosen[d_id] = {
                "kesesuaian_topik":    self._c1_topik(dosen, topic, tk),
                "kesesuaian_subtopik": self._c2_subtopik(dosen, subtopics),
                "relevansi_keahlian":  self._c3_keahlian(dosen, all_kw),
                "kesesuaian_metode":   self._c4_metode(dosen, method),
                "ketersediaan_kuota":  self._c5_kuota(dosen),
            }

        ranking_df = rank_dosen(scores_per_dosen, self.weights, self.CRITERIA)

        # Gabungkan info dosen
        dosen_map  = {d["id"]: d for d in self._dosen}
        ranking_df["nama_dosen"]       = ranking_df["dosen_id"].map(lambda x: dosen_map[x]["nama_dosen"])
        ranking_df["keahlian"]         = ranking_df["dosen_id"].map(lambda x: dosen_map[x]["keahlian"])
        ranking_df["sisa_kuota"]       = ranking_df["dosen_id"].map(lambda x: dosen_map[x]["sisa_kuota"])
        ranking_df["kuota_maksimal"]   = ranking_df["dosen_id"].map(lambda x: dosen_map[x]["kuota_maksimal"])
        ranking_df["jumlah_bimbingan"] = ranking_df["dosen_id"].map(lambda x: dosen_map[x]["jumlah_bimbingan"])

        debug_info = {
            "all_keywords":   list(set(all_kw)),
            "topic_keahlian": tk,
            "weights_used":   self.weights,
            "ahp_stats":      self.ahp_stats,
        }

        return ranking_df, debug_info

    def matched_expertise(
        self, keahlian_dosen: list[str], all_kw: list[str]
    ) -> list[str]:
        """Kembalikan keahlian dosen yang cocok dengan keyword mahasiswa."""
        if not all_kw:
            return keahlian_dosen[:3]
        q = [w.lower() for w in all_kw]
        matched = [
            k for k in keahlian_dosen
            if any(w in k.lower() or k.lower() in w for w in q)
        ]
        return matched if matched else keahlian_dosen[:2]
