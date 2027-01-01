# Storyboard — Merge Sort (Side-by-Side Code & Visualization)

## Goal & Audience
- **Audience**: CS students and developers learning divide-and-conquer sorting.
- **Prerequisites**: Arrays, indexing (`0..n-1`), basic recursion.
- **One Question**: How does `merge_sort` split an array recursively and merge sorted halves back together stably while executing line by line?
- **Observable Answer**: Every line highlight on the right drives a synchronized range bracket, recursion tree node, auxiliary copy (`L`, `R`), pointer comparison (`i`, `j`), and write (`k`) on the left.

## Visual Layout (16:9, `CLASSIC_3B1B`)
- **Left stage (`x ∈ [-6.6, +0.2]`)**:
  - Top: Main array `a[0..5]` with `6` square tiles (`27a, 10, 38, 27b, 3, 19`), index labels underneath, and active bracket `[lo..hi]`.
  - Middle: Switches cleanly between the **recursion tree** (during splits/calls) and the **auxiliary `L`/`R` merge tracks** (during `merge()`).
  - Bottom: Single-line concise caption explaining the current event.
- **Right stage (`x ∈ [+0.6, +6.6]`)**:
  - Clean `Latin Modern Mono` Python implementation (17 lines) with a moving yellow highlight bar.
  - Compact live-variable strip below the code (`lo`, `mid`, `hi`, `i`, `j`, `k`).
- **Header**: Title `Merge Sort — Divide & Conquer` on the left; live `Comparisons` and `Writes` counters on the right.

## Beats & Extreme Poses
1. **Intro (`0–3s`)**: Show unsorted array `[27a, 10, 38, 27b, 3, 19]` on the left and full Python code on the right. Highlight `27a` and `27b` tags to preview stability.
2. **First Descent (`3–9s`)**: Highlight `merge_sort`, `mid = (lo + hi) // 2`, and recursive calls as the tree grows `[0..5] -> [0..2] -> [0..1] -> [0], [1]`.
3. **First Merge (`9–15s`)**: Copy `[27a]` -> `L` and `[10]` -> `R`. Compare `27a <= 10` (false), move `10` up to `a[0]`, then copy leftover `27a` to `a[1]`.
4. **Left Half Complete (`15–21s`)**: Base case `[38]`, then merge `[10, 27a]` + `[38]` -> `[10, 27a, 38]`.
5. **Right Half (`21–30s`)**: Accelerated repetition on `[27b, 3, 19]` -> `[3, 27b]` + `[19]` -> `[3, 19, 27b]`.
6. **Final Hero Merge (`30–43s`)**: Merge `[10, 27a, 38]` and `[3, 19, 27b]`. Pause on the tie **`27a == 27b`**: `<=` selects `27a` from `L` first, proving stability visually.
7. **Summary (`43–49s`)**: Sorted array glows green; display `Time: O(n log n)`, `Space: O(n)`, `Stable: yes` and source citation (`CLRS Ch. 2 · Sedgewick & Wayne · VisuAlgo`).

## Sampling Times (for QA)
- Intro rest, first split tree density, first `L`/`R` merge copy, final merge tie (`27a <= 27b`), final sorted summary.
