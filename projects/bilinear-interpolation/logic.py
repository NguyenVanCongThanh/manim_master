import numpy as np

SAMPLES = np.array([[10, 50], [50, 90]])
X, Y = 0.25, 0.5
ROWS = SAMPLES @ np.array([1 - X, X])
VALUE = int(np.array([1 - Y, Y]) @ ROWS)
