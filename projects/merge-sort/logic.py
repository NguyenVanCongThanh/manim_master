"""Pure-Python deterministic trace generator for top-down Merge Sort.

Tracks every recursive call, split, base case, auxiliary copy, comparison,
write, and tail copy so the Manim scene and tests share one source of truth.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TaggedValue:
    """Array element carrying a unique identity tag for stability tracking."""

    value: int
    uid: str
    label: str

    def __repr__(self) -> str:
        return self.label


@dataclass(frozen=True)
class Event:
    """Single observable step emitted during top-down merge sort."""

    kind: str  # "call" | "base" | "split" | "merge_start" | "compare" | "take" | "tail" | "merge_done"
    line: int  # 0-based index into CODE_LINES
    lo: int
    hi: int
    depth: int
    mid: int | None = None
    i: int | None = None
    j: int | None = None
    k: int | None = None
    side: str | None = None  # "L" or "R"
    left: tuple[TaggedValue, ...] = ()
    right: tuple[TaggedValue, ...] = ()
    array: tuple[TaggedValue, ...] = ()
    comparisons: int = 0
    writes: int = 0
    note: str = ""


CODE_LINES: tuple[str, ...] = (
    "def merge_sort(a, lo, hi):",
    "    if lo >= hi: return",
    "    mid = (lo + hi) // 2",
    "    merge_sort(a, lo, mid)",
    "    merge_sort(a, mid + 1, hi)",
    "    merge(a, lo, mid, hi)",
    "",
    "def merge(a, lo, mid, hi):",
    "    L = a[lo:mid+1]; R = a[mid+1:hi+1]",
    "    i = j = 0; k = lo",
    "    while i < len(L) and j < len(R):",
    "        if L[i] <= R[j]:",
    "            a[k] = L[i]; i += 1",
    "        else:",
    "            a[k] = R[j]; j += 1",
    "        k += 1",
    "    # copy remaining L or R -> a[k:]",
)

DEMO_VALUES: tuple[TaggedValue, ...] = (
    TaggedValue(27, "27a", "27a"),
    TaggedValue(10, "10", "10"),
    TaggedValue(38, "38", "38"),
    TaggedValue(27, "27b", "27b"),
    TaggedValue(3, "3", "3"),
    TaggedValue(19, "19", "19"),
)


def trace_merge_sort(
    items: tuple[TaggedValue, ...] = DEMO_VALUES,
) -> tuple[list[Event], list[TaggedValue]]:
    """Run top-down merge sort on `items` and return `(events, sorted_items)`."""
    a = list(items)
    events: list[Event] = []
    comparisons = 0
    writes = 0

    def snap() -> tuple[TaggedValue, ...]:
        return tuple(a)

    def _merge(lo: int, mid: int, hi: int, depth: int) -> None:
        nonlocal comparisons, writes
        L = tuple(a[lo : mid + 1])
        R = tuple(a[mid + 1 : hi + 1])
        events.append(
            Event(
                kind="merge_start",
                line=8,
                lo=lo,
                hi=hi,
                mid=mid,
                depth=depth,
                i=0,
                j=0,
                k=lo,
                left=L,
                right=R,
                array=snap(),
                comparisons=comparisons,
                writes=writes,
                note=f"Copy a[{lo}..{mid}] -> L and a[{mid + 1}..{hi}] -> R",
            )
        )
        i = 0
        j = 0
        k = lo
        while i < len(L) and j < len(R):
            comparisons += 1
            lv, rv = L[i], R[j]
            is_tie = lv.value == rv.value
            take_left = lv.value <= rv.value
            cmp_text = (
                f"{lv.label} == {rv.label} (take L, stable)"
                if is_tie
                else (f"{lv.label} < {rv.label}" if take_left else f"{rv.label} < {lv.label}")
            )
            events.append(
                Event(
                    kind="compare",
                    line=11,
                    lo=lo,
                    hi=hi,
                    mid=mid,
                    depth=depth,
                    i=i,
                    j=j,
                    k=k,
                    side="L" if take_left else "R",
                    left=L,
                    right=R,
                    array=snap(),
                    comparisons=comparisons,
                    writes=writes,
                    note=cmp_text,
                )
            )
            if take_left:
                a[k] = lv
                writes += 1
                events.append(
                    Event(
                        kind="take",
                        line=12,
                        lo=lo,
                        hi=hi,
                        mid=mid,
                        depth=depth,
                        i=i,
                        j=j,
                        k=k,
                        side="L",
                        left=L,
                        right=R,
                        array=snap(),
                        comparisons=comparisons,
                        writes=writes,
                        note=f"a[{k}] = L[{i}] ({lv.label})",
                    )
                )
                i += 1
            else:
                a[k] = rv
                writes += 1
                events.append(
                    Event(
                        kind="take",
                        line=14,
                        lo=lo,
                        hi=hi,
                        mid=mid,
                        depth=depth,
                        i=i,
                        j=j,
                        k=k,
                        side="R",
                        left=L,
                        right=R,
                        array=snap(),
                        comparisons=comparisons,
                        writes=writes,
                        note=f"a[{k}] = R[{j}] ({rv.label})",
                    )
                )
                j += 1
            k += 1

        while i < len(L):
            lv = L[i]
            a[k] = lv
            writes += 1
            events.append(
                Event(
                    kind="tail",
                    line=16,
                    lo=lo,
                    hi=hi,
                    mid=mid,
                    depth=depth,
                    i=i,
                    j=j,
                    k=k,
                    side="L",
                    left=L,
                    right=R,
                    array=snap(),
                    comparisons=comparisons,
                    writes=writes,
                    note=f"Copy leftover L[{i}] ({lv.label}) -> a[{k}]",
                )
            )
            i += 1
            k += 1

        while j < len(R):
            rv = R[j]
            a[k] = rv
            writes += 1
            events.append(
                Event(
                    kind="tail",
                    line=16,
                    lo=lo,
                    hi=hi,
                    mid=mid,
                    depth=depth,
                    i=i,
                    j=j,
                    k=k,
                    side="R",
                    left=L,
                    right=R,
                    array=snap(),
                    comparisons=comparisons,
                    writes=writes,
                    note=f"Copy leftover R[{j}] ({rv.label}) -> a[{k}]",
                )
            )
            j += 1
            k += 1

        events.append(
            Event(
                kind="merge_done",
                line=5,
                lo=lo,
                hi=hi,
                mid=mid,
                depth=depth,
                left=L,
                right=R,
                array=snap(),
                comparisons=comparisons,
                writes=writes,
                note=f"Merged sorted range a[{lo}..{hi}]",
            )
        )

    def _sort(lo: int, hi: int, depth: int) -> None:
        events.append(
            Event(
                kind="call",
                line=0,
                lo=lo,
                hi=hi,
                depth=depth,
                array=snap(),
                comparisons=comparisons,
                writes=writes,
                note=f"merge_sort(a, {lo}, {hi})",
            )
        )
        if lo >= hi:
            events.append(
                Event(
                    kind="base",
                    line=1,
                    lo=lo,
                    hi=hi,
                    depth=depth,
                    array=snap(),
                    comparisons=comparisons,
                    writes=writes,
                    note=f"Base case: [{lo}] has length 1",
                )
            )
            return
        mid = (lo + hi) // 2
        events.append(
            Event(
                kind="split",
                line=2,
                lo=lo,
                hi=hi,
                mid=mid,
                depth=depth,
                array=snap(),
                comparisons=comparisons,
                writes=writes,
                note=f"Split [{lo}..{hi}] at mid = {mid}",
            )
        )
        _sort(lo, mid, depth + 1)
        _sort(mid + 1, hi, depth + 1)
        _merge(lo, mid, hi, depth)

    _sort(0, len(a) - 1, 0)
    return events, a


def verify_stability(items: tuple[TaggedValue, ...] = DEMO_VALUES) -> bool:
    """Verify sorted output matches Python's stable Timsort key-by-key and uid-by-uid."""
    _, result = trace_merge_sort(items)
    expected = sorted(items, key=lambda x: x.value)
    return [x.uid for x in result] == [x.uid for x in expected]


if __name__ == "__main__":
    ev, out = trace_merge_sort()
    print(f"Events: {len(ev)}, Output: {[x.label for x in out]}")
    print(f"Comparisons: {ev[-1].comparisons}, Writes: {ev[-1].writes}")
    assert verify_stability(), "Stability check failed!"
    print("Stability verified.")
