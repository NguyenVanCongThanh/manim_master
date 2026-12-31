# When is a render safe to publish?

[Evidence](research.md) · [Motion plan](storyboard.md) · [Review](review.md)

From the repository root, inspect each artifact before delivery.

```sh
p=projects/render-journey
uv run viz check "$p"
uv run viz preview "$p"
uv run viz inspect "$p"
uv run viz render "$p"
uv run viz inspect "$p" --profile final
```
