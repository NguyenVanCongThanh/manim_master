# Numerical baseline

Use the Q and K outputs of [the existing example](../../examples/self-attention/logic.py) as explicit input data. Compare them with that example in tests. The unmasked score matrix is QKᵀ before dividing by √dₖ, as in [Vaswani et al., section 3.2](https://arxiv.org/abs/1706.03762). These two-feature vectors are illustrative. Human indices start at one. Row 2 is [0,1]. Key 3 is [1,2]. The last score is 2. Scaling gives √2 before softmax.
