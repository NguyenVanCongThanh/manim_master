from itertools import combinations

from vizworkspace.design.layout import SafeFrame


def audit(objects):
    """Compare peer groups only. Keep intentional overlays in one group."""
    issues = [
        f"Outside safe frame: {key}"
        for key, obj in objects.items()
        if not SafeFrame().contains(obj)
    ]
    for (a, x), (b, y) in combinations(objects.items(), 2):
        if all(
            abs(x.get_center()[i] - y.get_center()[i]) + 0.02 < span
            for i, span in enumerate(((x.width + y.width) / 2, (x.height + y.height) / 2))
        ):
            issues.append(f"Possible overlap: {a}, {b}")
    return issues
