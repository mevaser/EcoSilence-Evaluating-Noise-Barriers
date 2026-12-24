"""Paired channel analysis. Comparisons are exploratory for dependent windows."""

from itertools import combinations
import numpy as np
from scipy.stats import friedmanchisquare, rankdata


def signed_rank(delta):
    """Exact two-sided sign distribution. Drop zeros and double midranks for ties."""
    d = np.round(np.asarray(delta, dtype=float), 10)
    d = d[d != 0]
    weights = (2 * rankdata(abs(d))).astype(int)
    sums = {0: 1}
    for weight in weights:
        nxt = {}
        for total, n in sums.items():
            for v in [total + int(weight), total - int(weight)]:
                nxt[v] = nxt.get(v, 0) + n
        sums = nxt
    observed = abs(int(np.sign(d) @ weights))
    return sum(n for v, n in sums.items() if abs(v) >= observed) / (2 ** len(d))


def holm(values):
    adjusted = [0.0] * len(values)
    floor = 0
    for idx, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        floor = max(floor, min(1.0, values[i] * (len(values) - idx)))
        adjusted[i] = floor
    return adjusted


def analyze(rows):
    a = np.asarray(rows, dtype=float)
    if (
        a.ndim != 2
        or a.shape[1] != 4
        or not 2 <= len(a) <= 64
        or not np.all((0 <= a) & (a <= 1023))
    ):
        raise ValueError("expected 2–64 paired windows of four ADC values")
    q = p = None
    if np.ptp(a, axis=1).any():
        q, p = map(float, friedmanchisquare(*a.T))
    pairs = []
    if p is not None and p < 0.05:
        for i, j in combinations(range(4), 2):
            d = a[:, i] - a[:, j]
            pairs.append(
                dict(
                    channels=[i, j], p=signed_rank(d), median_delta=float(np.median(d))
                )
            )
        for pair, adjusted in zip(pairs, holm([r["p"] for r in pairs])):
            pair.update(holm=adjusted, significant=adjusted < 0.05)
    return dict(means=a.mean(axis=0).tolist(), statistic=q, p=p, pairs=pairs)
