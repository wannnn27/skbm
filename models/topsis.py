"""
TOPSIS – Technique for Order of Preference by Similarity to Ideal Solution.
"""

import numpy as np
import pandas as pd
from typing import Any


def _normalize(matrix: np.ndarray) -> np.ndarray:
    """Normalisasi Euclidean per kolom."""
    norms = np.sqrt((matrix ** 2).sum(axis=0))
    norms[norms == 0] = 1e-12
    return matrix / norms


def topsis(
    matrix: np.ndarray,        # (n_alt, n_crit)
    weights: np.ndarray,       # (n_crit,) sudah ternormalisasi
    benefit: list[bool],       # True=benefit, False=cost
) -> np.ndarray:
    """
    Hitung skor preferensi TOPSIS (0–1).
    Makin tinggi skor → makin dekat ke solusi ideal positif.
    """
    normalized = _normalize(matrix)
    weighted   = normalized * weights

    ideal_pos = np.where(benefit, weighted.max(axis=0), weighted.min(axis=0))
    ideal_neg = np.where(benefit, weighted.min(axis=0), weighted.max(axis=0))

    d_pos = np.sqrt(((weighted - ideal_pos) ** 2).sum(axis=1))
    d_neg = np.sqrt(((weighted - ideal_neg) ** 2).sum(axis=1))

    denom = d_pos + d_neg
    denom[denom == 0] = 1e-12
    return d_neg / denom


def rank_dosen(
    scores_per_dosen: dict[str, dict[str, float]],
    weights: dict[str, float],
    criteria_keys: list[str],
) -> pd.DataFrame:
    """
    Buat DataFrame ranking dosen dengan TOPSIS.

    Parameters
    ----------
    scores_per_dosen : {dosen_id: {criterion_key: value 0-1}}
    weights          : {criterion_key: weight}
    criteria_keys    : urutan kriteria

    Returns
    -------
    DataFrame kolom: rank, dosen_id, skor_topsis, *criteria_keys
    """
    dosen_ids = list(scores_per_dosen.keys())
    if not dosen_ids:
        return pd.DataFrame()

    matrix = np.array(
        [[scores_per_dosen[d].get(k, 0.0) for k in criteria_keys] for d in dosen_ids],
        dtype=float,
    )

    w = np.array([weights.get(k, 0.0) for k in criteria_keys], dtype=float)
    if w.sum() > 0:
        w = w / w.sum()

    # Semua kriteria bersifat benefit (semakin tinggi semakin baik)
    benefit = [True] * len(criteria_keys)
    scores  = topsis(matrix, w, benefit)

    rows: list[dict[str, Any]] = []
    for i, d_id in enumerate(dosen_ids):
        row: dict[str, Any] = {
            "dosen_id":    d_id,
            "skor_topsis": round(float(scores[i]) * 100, 3),
        }
        for k in criteria_keys:
            row[k] = round(scores_per_dosen[d_id].get(k, 0.0) * 100, 2)
        rows.append(row)

    df = (
        pd.DataFrame(rows)
        .sort_values("skor_topsis", ascending=False)
        .reset_index(drop=True)
    )
    df.insert(0, "rank", range(1, len(df) + 1))
    return df
