# Where does one attention score come from?

For students familiar with vectors. Keep the L-shaped Q, Kᵀ and score array fixed. Follow one address before showing any answer. Test at mobile width.

| Seconds | Start and trigger | Objects, paths and intermediate | Arrival and inference |
|---|---|---|---|
|0–3|Empty score slots. Select (2,3)|Row 2 and column 3 acquire color and guides|Their intersection predicts the address|
|3–7|Match feature indices|Copies of the two keys and two query terms travel in separate lanes|Keep both originals. Each pair uses one feature|
|7–11|Multiply|Each pair yields its own product, then both contributions gather around plus|Zero and two must both be counted|
|11–15|Sum|Carry the sum back into the selected slot|2 belongs at (2,3)|
|15–19|Change key|Move column focus left. Repeat the calculation faster|Same query, new column gives 1|
|19–22|Complete row|Insert the first score, divide by √2 and change the notation|Distinguish scaled and raw scores|
