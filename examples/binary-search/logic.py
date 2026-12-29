def trace(values, target):
    """Yield inclusive intervals for an ascending sequence."""
    lo, hi = 0, len(values) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        yield lo, mid, hi
        if values[mid] == target:
            return
        if values[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
