BOXES = ((0, 0, 4, 2), (1, 0, 5, 2))
SCORES = (0.94, 0.81)
THRESHOLD = 0.5


def area(box):
    x, y, u, v = box
    return max(0, u - x) * max(0, v - y)


a, b = BOXES
OVERLAP = (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))
COMMON = area(OVERLAP)
UNION = area(a) + area(b) - COMMON
IOU = COMMON / UNION
KEEP = [0] if IOU > THRESHOLD else [0, 1]
