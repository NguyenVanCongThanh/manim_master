import numpy as np

CHANNELS = np.array([6, 3, 2])
WEIGHTS = np.array([1, -1, 2])
PRODUCTS = CHANNELS * WEIGHTS
TOTAL = int(CHANNELS @ WEIGHTS)
