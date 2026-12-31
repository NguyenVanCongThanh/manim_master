# manim_master

Produce English-first educational films with Manim Community 0.22.1 and the coding agent in your IDE. The agent plans and directs the explanation. The local CLI renders, captures evidence and checks the video. No model key or server is required for rendering.

## Watch a movement
Read the [implementation report](docs/motion-overhaul.md) for the comparison, renderer trials and review limits.

| Project | What to follow | Local output after render |
|---|---|---|
| [One attention score](projects/attention-dot-product/README.md) | A row and column become two products and one score | [Movie](outputs/projects/attention-dot-product/final/video.mp4) · [Review](outputs/projects/attention-dot-product/final/review.html) |
| [Tensor slice](projects/tensor-slice/README.md) | A camera tilt reveals a second plane | [Movie](outputs/projects/tensor-slice/final/video.mp4) · [Review](outputs/projects/tensor-slice/final/review.html) |
| [Search window](projects/search-window/README.md) | A shrinking interval retains fixed indices | [Movie](outputs/projects/search-window/final/video.mp4) · [Review](outputs/projects/search-window/final/review.html) |
| [Render journey](projects/render-journey/README.md) | Follow a candidate file through a failed check and a retry | [Movie](outputs/projects/render-journey/final/video.mp4) · [Review](outputs/projects/render-journey/final/review.html) |

The legacy Vietnamese examples were removed from the working tree after being superseded by the projects above (still recoverable from Git revision `ea8d445`). Generated media in outputs/ is ignored by Git. Local links to movies and evidence require an existing render or the delivery archive.

## Start

Follow [setup](docs/getting-started.md), then run these commands from the root.

```sh
uv sync --locked
uv run viz doctor
uv run viz list
p=projects/attention-dot-product
uv run viz check "$p"
uv run viz preview "$p"
uv run viz inspect "$p"
# Review the preview and fix any issues before the next two commands.
uv run viz render "$p"
uv run viz inspect "$p" --profile final
```

To start from scratch use `uv run viz new merge-sort`. Or ask your IDE agent to show how a stable merge handles equal values, following the same two items from input to output. Use [AGENTS.md](AGENTS.md) for instruction-only clients.

## Guides

[Workflow](docs/workflow.md) · [Agent setup](docs/agent-integration.md) · [Architecture](docs/architecture.md) · [Components](docs/component-catalog.md) · [Design](docs/design-guidelines.md) · [QA](docs/quality-assurance.md) · [Reading code](docs/source-analysis.md) · [Engine choice](docs/engine-selection.md) · [Troubleshooting](docs/troubleshooting.md) · [Dependencies](docs/dependency-notes.md) · [Original audit](docs/visual-quality-audit.md)

Run `uv run ruff check .`, `uv run ruff format --check .` and `uv run pytest` before changing the library release. The examples use generated geometry and text without music or narration. No repository-wide publishing license has been selected.

## Computer vision lessons

Start with [Sobel edge detection](projects/conv2d-edge-detection/README.md), then browse the [nine focused examples](projects/README.md). Their deterministic fixtures cover filtering, sampling, regions, tensors and motion. See [image component conventions](docs/component-catalog.md#working-with-image-data) and [optional narration](docs/workflow.md#narration). Use `uv run viz inspect projects/conv2d-edge-detection --profile final --motion-stats` after rendering for timestamped local evidence.
