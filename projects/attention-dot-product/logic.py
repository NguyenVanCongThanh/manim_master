import numpy as np

Q = np.array([[1, 0], [0, 1], [1, 1]])
K = np.array([[1, 1], [0, 1], [1, 2]])


def products(q, k, i, j):
    return tuple(int(a) * int(b) for a, b in zip(q[i], k[j], strict=True))
