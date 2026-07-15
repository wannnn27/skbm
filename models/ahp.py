"""
Modul AHP – Analytic Hierarchy Process.
Menghitung bobot kriteria dari matriks perbandingan berpasangan.
"""

import numpy as np
from typing import Tuple

# Random Index Saaty (n=1..10)
RI_TABLE: dict[int, float] = {
    1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
    6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49,
}


def compute_ahp_weights(
    matrix: list[list[float]],
) -> Tuple[np.ndarray, float, float, bool]:
    """
    Hitung bobot via geometric mean normalization.

    Returns
    -------
    weights       : ndarray bobot ternormalisasi (sum=1)
    ci            : Consistency Index
    cr            : Consistency Ratio
    is_consistent : True jika CR ≤ 0.10
    """
    m = np.array(matrix, dtype=float)
    n = m.shape[0]

    # Normalisasi kolom lalu rata-rata baris
    col_sums = m.sum(axis=0)
    col_sums[col_sums == 0] = 1e-12
    m_norm = m / col_sums
    weights = m_norm.mean(axis=1)

    # λ_max, CI, CR
    lam_max = float(np.mean((m @ weights) / weights))
    ci = (lam_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI_TABLE.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0

    return weights, ci, cr, bool(cr <= 0.10)


def ahp_result(matrix: list[list[float]], key_order: list[str]) -> dict:
    """Kembalikan dict lengkap hasil AHP."""
    weights, ci, cr, consistent = compute_ahp_weights(matrix)
    return {
        "weights":       {key_order[i]: float(weights[i]) for i in range(len(key_order))},
        "ci":            round(ci, 4),
        "cr":            round(cr, 4),
        "is_consistent": consistent,
        "lambda_max":    round(float(np.mean(
            (np.array(matrix, dtype=float) @ weights) / weights
        )), 4),
    }
