# One filter across RGB

How do three channels produce one number? One pixel of a 1 by 1 cross-correlation, with no bias or activation.

Run from the repository root.

```sh
uv run viz check projects/rgb-channel-convolution
uv run viz preview projects/rgb-channel-convolution
uv run viz inspect projects/rgb-channel-convolution
uv run viz render projects/rgb-channel-convolution
uv run viz inspect projects/rgb-channel-convolution --profile final --motion-stats
```
