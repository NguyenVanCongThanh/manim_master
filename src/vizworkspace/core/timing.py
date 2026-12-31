from math import isfinite


def sample_times(events, duration):
    times = set()
    for name, bounds in events.items():
        start, end = bounds
        if not (isfinite(start) and isfinite(end) and 0 <= start < end < duration):
            raise ValueError(f"Invalid movement interval: {name}")
        times.update([start, (start + end) / 2, end])
    return times
