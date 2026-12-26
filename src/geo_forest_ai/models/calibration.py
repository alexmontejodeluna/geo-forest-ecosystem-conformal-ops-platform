"""Damped Platt scaling, PAVA isotonic calibration, and uniform reliability bins."""

from __future__ import annotations

import numpy as np


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -35.0, 35.0)))


def _logit(p: np.ndarray) -> np.ndarray:
    pc = np.clip(p, 1e-6, 1.0 - 1e-6)
    return np.log(pc / (1.0 - pc))


class PlattCalibrator:
    def __init__(self, l2: float = 1e-2, max_iter: int = 50, min_a: float = 0.05) -> None:
        self.l2 = float(l2)
        self.max_iter = int(max_iter)
        self.min_a = float(min_a)
        self.a_: float = 1.0
        self.b_: float = 0.0

    def _loss(self, s: np.ndarray, y: np.ndarray, a: float, b: float) -> float:
        z = np.clip(a * s + b, -35.0, 35.0)
        return float(np.sum(np.logaddexp(0.0, z) - y * z)) + 0.5 * self.l2 * ((a - 1.0) ** 2 + b * b)

    def fit(self, probs: np.ndarray, y: np.ndarray) -> "PlattCalibrator":
        s = _logit(probs)
        yf = y.astype(np.float64)
        a, b = 1.0, 0.0
        cur = self._loss(s, yf, a, b)
        for _ in range(self.max_iter):
            p = _sigmoid(a * s + b)
            diff = p - yf
            wt = np.maximum(p * (1.0 - p), 1e-6)
            ga = float(np.sum(diff * s) + self.l2 * (a - 1.0))
            gb = float(np.sum(diff) + self.l2 * b)
            Haa = float(np.sum(wt * s * s) + self.l2)
            Hab = float(np.sum(wt * s))
            Hbb = float(np.sum(wt) + self.l2)
            det = Haa * Hbb - Hab * Hab
            if abs(det) < 1e-12:
                break
            da = (Hbb * ga - Hab * gb) / det
            db = (-Hab * ga + Haa * gb) / det
            alpha = 1.0
            accepted = False
            while alpha >= 1e-4:
                na = max(self.min_a, a - alpha * da)
                nb = b - alpha * db
                nl = self._loss(s, yf, na, nb)
                if nl < cur - 1e-9:
                    a, b, cur = na, nb, nl
                    accepted = True
                    break
                alpha *= 0.5
            if not accepted or (abs(alpha * da) + abs(alpha * db) < 1e-6):
                break
        self.a_ = float(a)
        self.b_ = float(b)
        return self

    def predict_proba(self, probs: np.ndarray) -> np.ndarray:
        return _sigmoid(self.a_ * _logit(probs) + self.b_)

    def to_dict(self) -> dict[str, float]:
        return {"a": self.a_, "b": self.b_}


class IsotonicPAVACalibrator:
    def __init__(self) -> None:
        self.x_: np.ndarray | None = None
        self.y_: np.ndarray | None = None

    def fit(self, probs: np.ndarray, y: np.ndarray) -> "IsotonicPAVACalibrator":
        # Subsample deterministically if massive so PAVA runs in milliseconds
        n = len(probs)
        if n > 40_000:
            step = max(1, n // 40_000)
            probs = probs[::step]
            y = y[::step]
        order = np.argsort(probs)
        ps = probs[order].astype(np.float64)
        ys = y[order].astype(np.float64)
        bs, bc, bx = [], [], []
        for xv, yv in zip(ps, ys):
            bs.append(float(yv))
            bc.append(1.0)
            bx.append(float(xv))
            while len(bs) >= 2 and (bs[-2] / bc[-2]) > (bs[-1] / bc[-1]):
                bs[-2] += bs[-1]
                bc[-2] += bc[-1]
                bx[-2] = bx[-1]
                bs.pop()
                bc.pop()
                bx.pop()
        self.x_ = np.asarray(bx, dtype=np.float64)
        self.y_ = np.asarray([s / c for s, c in zip(bs, bc)], dtype=np.float64)
        return self

    def predict_proba(self, probs: np.ndarray) -> np.ndarray:
        assert self.x_ is not None and self.y_ is not None
        idx = np.clip(np.searchsorted(self.x_, probs, side="left"), 0, len(self.y_) - 1)
        return np.clip(self.y_[idx], 0.0, 1.0)


def expected_calibration_error(y: np.ndarray, probs: np.ndarray, n_bins: int = 10) -> float:
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y)
    for lo, hi in zip(bins[:-1], bins[1:]):
        mask = (probs >= lo) & (probs < hi if hi < 1.0 else probs <= hi)
        cnt = int(np.sum(mask))
        if cnt == 0:
            continue
        ece += (cnt / n) * abs(float(np.mean(probs[mask])) - float(np.mean(y[mask])))
    return float(ece)


def reliability_bins(y: np.ndarray, probs: np.ndarray, n_bins: int = 10, min_count: int = 5) -> list[dict[str, float]]:
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    out: list[dict[str, float]] = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        mask = (probs >= lo) & (probs < hi if hi < 1.0 else probs <= hi)
        cnt = int(np.sum(mask))
        if cnt < min_count:
            continue
        out.append({"mean_pred": round(float(np.mean(probs[mask])), 4), "empirical_rate": round(float(np.mean(y[mask])), 4), "count": cnt})
    return out
