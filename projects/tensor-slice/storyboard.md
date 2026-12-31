# Which plane is T[1]?

A learner who understands a matrix should predict the shape and entries after slicing. The display uses zero-based indices. Camera changes reveal the extra axis.

|Time|Starting state and operation|Affected objects and intermediate|End state and insight|
|---|---|---|---|
|0–3|Front view of T[0]. Reveal depth|Tilt around the origin, sheet 1 emerges behind sheet 0|Both planes have the same grid|
|3–7|Separate on axis 0|Translate registered planes in opposite z directions, orbit only while separated|Spacing changes, dimensions do not|
|7–12|Select index 1|Dim the first sheet, slide it out and return to face-on|One 3×4 matrix remains|
|12–18|Select row 1 and column 2|Follow a row and a column to their intersection, copy value out|T[1,1,2] equals 18|
