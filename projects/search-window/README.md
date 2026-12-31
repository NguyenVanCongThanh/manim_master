# Which half can we discard?

[Evidence](research.md) · [Motion plan](storyboard.md) · [Review](review.md)

From the repository root, inspect each artifact before delivery.

```sh
p=projects/search-window
uv run viz check "$p"
uv run viz preview "$p"
uv run viz inspect "$p"
uv run viz render "$p"
uv run viz inspect "$p" --profile final
```
