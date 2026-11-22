import numpy as np

from isompd.trees import Ensemble


def small_ensemble():
    """Two regressors with two trees each. Tree layout: node 0 splits, nodes 1 and 2 are leaves."""
    feature = -np.ones((2, 2, 3), np.int8)
    feature[:, :, 0] = [[0, 1], [1, 0]]
    thr_values = np.array([0.5, 2.0])
    thr_idx = np.zeros((2, 2, 3), np.uint16)
    thr_idx[:, :, 0] = [[0, 1], [1, 0]]
    left = np.zeros((2, 2, 3), np.uint8); left[:, :, 0] = 1
    right = np.zeros((2, 2, 3), np.uint8); right[:, :, 0] = 2
    missing_left = np.zeros((2, 2, 3), bool); missing_left[0, 0, 0] = True
    value = np.zeros((2, 2, 3))
    value[0, 0, 1:], value[0, 1, 1:], value[1, 0, 1:], value[1, 1, 1:] = [1.0, 2.0], [10.0, 20.0], [100.0, 200.0], [1000.0, 2000.0]
    return Ensemble(feature, thr_idx, thr_values, left, right, missing_left, value, np.array([0.5, -0.5]))


def test_predict():
    e = small_ensemble()
    X = np.array([[0.5, 2.0], [0.6, 2.1], [np.nan, np.nan]])
    # regressor 0: tree 0 splits feature 0 at 0.5 (NaN left), tree 1 splits feature 1 at 2.0 (NaN right)
    # regressor 1: tree 0 splits feature 1 at 2.0 (NaN right), tree 1 splits feature 0 at 0.5 (NaN right)
    expected = np.array([[0.5 + 1 + 10, -0.5 + 100 + 1000], [0.5 + 2 + 20, -0.5 + 200 + 2000], [0.5 + 1 + 20, -0.5 + 200 + 2000]])
    assert np.array_equal(e.predict(X), expected)
    assert np.array_equal(e.predict(X, chunk=1), expected)
    assert e.predict(X[0]).shape == (1, 2)
