# From patches to tokens

How does a square become a sequence? Single channel, row-major flattening. Learned projection, positions and attention are omitted.

Run from the repository root.

```sh
uv run viz check projects/vision-transformer-patches
uv run viz preview projects/vision-transformer-patches
uv run viz inspect projects/vision-transformer-patches
uv run viz render projects/vision-transformer-patches
uv run viz inspect projects/vision-transformer-patches --profile final --motion-stats
```
