from vizworkspace.components.operators import SlidingWindowSpec

FIRST = SlidingWindowSpec((5, 5), (3, 3))
SECOND = SlidingWindowSpec(FIRST.out_shape, (3, 3))
MIDDLE = [p for p, _, _ in SECOND.taps(0, 0)]
WINDOWS = [[p for p, _, _ in FIRST.taps(*pos)] for pos in MIDDLE]
SUPPORT = set().union(*WINDOWS)
