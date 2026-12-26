"""Khoang tin cay Wilson - tu viet (khong co scipy trong moi truong, spec 007 Global Constraint 8)."""
from math import sqrt


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n < 0 or not 0 <= k <= n:
        raise ValueError(f"k={k}, n={n} không hợp lệ")
    if n == 0:
        return 0.0, 1.0
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def ty_le(k: int, n: int) -> dict:
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "ty_le": k / n if n else None, "ci95": [round(lo, 4), round(hi, 4)]}
