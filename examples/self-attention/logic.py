import numpy as np

X = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
WQ = np.eye(2)
WK = np.array([[1.0, 1.0], [0.0, 1.0]])
WV = np.array([[1.0, 0.0], [1.0, 2.0]])


def attention(x=X):
    q, k, v = x @ WQ, x @ WK, x @ WV
    scores = q @ k.T
    scaled = scores / np.sqrt(k.shape[-1])
    exp = np.exp(scaled - scaled.max(axis=-1, keepdims=True))
    weights = exp / exp.sum(axis=-1, keepdims=True)
    return q, k, v, scores, scaled, weights, weights @ v
