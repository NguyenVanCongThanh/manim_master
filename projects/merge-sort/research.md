# Research Notes — Merge Sort Visualization

## Primary References

1. **Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (CLRS).** *Introduction to Algorithms*, Chapter 2 ("Getting Started" — Divide and Conquer / `MERGE-SORT` and `MERGE`) and Chapter 4 (Recursion Tree & Master Theorem).
   - Recurrence: $T(n) = 2T(n/2) + \Theta(n)$ for $n > 1$, $T(1) = \Theta(1)$.
   - Solution: $T(n) = \Theta(n \log n)$ across best, average, and worst cases.
2. **Sedgewick, R., & Wayne, K.** *Algorithms, 4th Edition*, Section 2.2 ("Mergesort").
   - Practical top-down mergesort using auxiliary array storage (`aux[]`) and clean two-pointer merge with `lo`, `mid`, `hi`.
   - Pedagogical emphasis on keeping the auxiliary workspace visible so the $O(n)$ space trade-off is physically clear.
3. **VisuAlgo (Halim, S.).** *Sorting Visualization — Merge Sort*.
   - Side-by-side mental model linking recursion descent, auxiliary copying, and two-finger pointer merges with pseudocode highlighting.

## Key Properties Verified

- **Divide**: Compute `mid = (lo + hi) // 2` in $\Theta(1)$ time.
- **Conquer**: Recursively sort `a[lo..mid]` and `a[mid+1..hi]`.
- **Combine**: Merge two sorted subarrays in $\Theta(n)$ time using auxiliary copies `L` and `R`.
- **Stability**: Choosing `L[i]` when `L[i] <= R[j]` preserves the original relative order of equal keys. In our demo array `[27a, 10, 38, 27b, 3, 19]`, `27a` always precedes `27b` in the final output.
- **Space Complexity**: $O(n)$ auxiliary memory for `L`/`R` slices plus $O(\log n)$ recursion call stack depth, giving $O(n)$ total extra space.

## Simplifications & Unknowns

- The displayed Python snippet abbreviates the tail-copy loop (`copy remaining L or R to a[k:]`) on one line so all 17 lines stay legible at 1080p and 360px preview width. The actual `logic.py` trace executes element-by-element tail copies explicitly.
- We use a 6-element input (`[27a, 10, 38, 27b, 3, 19]`) instead of a larger array so the entire recursion tree, side-by-side code, auxiliary tracks `L`/`R`, and every pointer move remain crisp and readable without shrinking text.
- No audio narration is bundled; captions and live code/state highlights carry the full explanation.
