"""Gradient-boosted regression trees stored as plain arrays.

The models were trained with scikit-learn (HistGradientBoostingRegressor) and exported to arrays, so
that predictions need only NumPy, do not depend on the scikit-learn version, and no pickle file is
loaded. The predictions agree with those of scikit-learn to rounding error (see tests).

Layout of one ensemble with R regressors, T trees per regressor, and at most M nodes per tree:

    feature       int8    (R, T, M)   index of the split feature; -1 marks a leaf
    thr_idx       uint16  (R, T, M)   index of the split threshold in thr_values
    thr_values    float64 (V,)        the distinct thresholds
    left, right   uint8   (R, T, M)   child nodes
    missing_left  bool    (R, T, M)   a missing value (NaN) goes to the left child
    value         float64 (R, T, M)   value of a leaf
    baseline      float64 (R,)        initial prediction

A sample goes to the left child if its feature value is not larger than the threshold. The prediction
is the baseline plus the leaf values of all trees.
"""
from __future__ import annotations

import numpy as np

_KEYS = ("feature", "thr_idx", "thr_values", "left", "right", "missing_left", "value", "baseline")


class Ensemble:
    def __init__(self, feature, thr_idx, thr_values, left, right, missing_left, value, baseline):
        self.shape = feature.shape
        R, T, M = feature.shape
        self.n_regressors, self.n_trees = R, T
        feature = feature.reshape(R * T, M).astype(np.intp)
        leaf = feature < 0
        base = (np.arange(R * T) * M)[:, None]                       # index of the root of each tree in the flat arrays
        self._internal = ~leaf.ravel()
        self._feature = np.where(leaf, 0, feature).ravel()
        self._threshold = np.asarray(thr_values, float)[thr_idx.reshape(R * T, M).astype(np.intp)].ravel()
        self._missing_right = ~missing_left.reshape(R * T, M).astype(bool).ravel()
        # flat index of the child: element 2 * node for the left child, 2 * node + 1 for the right child
        self._child = np.stack([base + left.reshape(R * T, M), base + right.reshape(R * T, M)], axis=2).astype(np.intp).ravel()
        self._value = np.asarray(value, float).ravel()
        self._baseline = np.asarray(baseline, float)
        self._root = base.ravel()

    @classmethod
    def from_arrays(cls, arrays, prefix=""):
        return cls(*(arrays[prefix + k] for k in _KEYS))

    def predict(self, X, chunk=32):
        """Predictions of all regressors. X: (n, F) array, NaN marks a missing value. Returns (n, R)."""
        X = np.atleast_2d(np.asarray(X, float))
        n, F = X.shape
        R, T = self.n_regressors, self.n_trees
        out = np.empty((n, R))
        has_nan = bool(np.isnan(X).any())
        for s in range(0, n, chunk):
            x = X[s:s + chunk].ravel()
            c = len(x) // F
            node = np.tile(self._root, c)                            # current node of each tree, for each sample
            offset = np.repeat(np.arange(c) * F, R * T)              # start of the sample of each element in x
            active = np.nonzero(self._internal[node])[0]             # elements that have not reached a leaf
            while active.size:
                nd = node[active]
                xv = x[offset[active] + self._feature[nd]]
                go_right = xv > self._threshold[nd]
                if has_nan:
                    go_right = np.where(np.isnan(xv), self._missing_right[nd], go_right)
                nd = self._child[2 * nd + go_right]
                node[active] = nd
                active = active[self._internal[nd]]
            v = self._value[node].reshape(c, R, T)
            # baseline first, then the trees in order: the summation order of scikit-learn
            b = np.broadcast_to(self._baseline[None, :, None], (c, R, 1))
            out[s:s + c] = np.cumsum(np.concatenate([b, v], axis=2), axis=2)[:, :, -1]
        return out


def export_sklearn(regressors):
    """Arrays of an Ensemble from a list of fitted HistGradientBoostingRegressor objects (training only)."""
    R = len(regressors)
    T = max(len(m._predictors) for m in regressors)
    M = max(p[0].nodes.shape[0] for m in regressors for p in m._predictors)
    if M > 256:
        raise ValueError("trees with more than 256 nodes are not supported by the uint8 child indices")
    feature = -np.ones((R, T, M), np.int8)
    thr = np.zeros((R, T, M))
    left = np.zeros((R, T, M), np.uint8)
    right = np.zeros((R, T, M), np.uint8)
    miss = np.zeros((R, T, M), bool)
    value = np.zeros((R, T, M))
    baseline = np.zeros(R)
    for r, m in enumerate(regressors):
        if len(m._predictors) != T:
            raise ValueError("all regressors of an ensemble must have the same number of trees")
        if m.is_categorical_ is not None and np.any(m.is_categorical_):
            raise ValueError("categorical features are not supported")
        baseline[r] = float(np.ravel(m._baseline_prediction)[0])
        for t, pred in enumerate(m._predictors):
            nd = pred[0].nodes
            k = nd.shape[0]
            leaf = nd["is_leaf"].astype(bool)
            feature[r, t, :k] = np.where(leaf, -1, nd["feature_idx"])
            thr[r, t, :k] = np.where(leaf, 0.0, nd["num_threshold"])
            left[r, t, :k] = np.where(leaf, 0, nd["left"])
            right[r, t, :k] = np.where(leaf, 0, nd["right"])
            miss[r, t, :k] = np.where(leaf, False, nd["missing_go_to_left"].astype(bool))
            value[r, t, :k] = np.where(leaf, nd["value"], 0.0)
    internal = feature >= 0
    thr_values = np.unique(thr[internal])
    if len(thr_values) >= 65536:
        raise ValueError("more than 65535 distinct thresholds")
    thr_idx = np.zeros((R, T, M), np.uint16)
    thr_idx[internal] = np.searchsorted(thr_values, thr[internal])
    assert np.array_equal(thr_values[thr_idx[internal]], thr[internal])
    return dict(feature=feature, thr_idx=thr_idx, thr_values=thr_values, left=left, right=right,
                missing_left=miss, value=value, baseline=baseline)
