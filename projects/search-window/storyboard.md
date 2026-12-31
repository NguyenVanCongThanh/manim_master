# Which half can we discard?

For learners who know sorted arrays. A fixed number line preserves index positions, with an inclusive interval and a target of 23.

|Time|Start and trigger|Affected objects and intermediate|Arrival and takeaway|
|---|---|---|---|
|0–4|Nine ordered numbers|Move M to the midpoint of L and R|16 is too small|
|4–9|Discard indices through 4|Dim the prefix and move the left tick, then M|Only 5–8 remain|
|9–14|38 is too large|Discard the suffix, move R and M|Only 5 remains|
|14–19|Equality|Align the target to the surviving value, preserve all ticks|The index is 5|
