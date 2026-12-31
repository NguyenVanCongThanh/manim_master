# Third-party components

uv.lock records Python dependencies. Check actual distributions and attached notices when shipping binaries. This table summarizes the local audit.

| Component | Installed metadata | Use |
|---|---|---|
| Manim Community, ManimPango | MIT | Rendering and type |
| pycairo | LGPL-2.1-only or MPL-1.1 | Native bindings |
| NumPy | BSD-3-Clause plus bundled components | Arithmetic |
| PyAV | BSD-3-Clause | Video decoding |
| Pillow | MIT-CMU | Contact sheets |
| Local conda-forge FFmpeg | GPL v3 or later per ffmpeg -L | External utility |
| pytest, Ruff | MIT | Tests and checks |

The films use generated objects and system fonts. No binary tools or fonts are bundled in source. Check asset-specific terms before distribution. No workspace-wide license was selected.

## Design references

[Manim CE](https://docs.manim.community/en/stable/) supplies native scenes. [Agent Skills](https://agentskills.io/specification) informs discovery. [manim-ai-agent](https://github.com/MrTsepa/manim-ai-agent) and [ManimFlow](https://github.com/theabbie/ManimFlow) informed review loops. [manim-skill](https://github.com/awesome-skills/manim-skill), [animation-skills](https://github.com/Hmzbo/animation-skills) and [manim-mcp](https://github.com/paulnegz/manim-mcp) informed the division between craft references and tools. Keep the optional upstream skill separate.

## Image and audio production

NumPy supplies the deterministic reference fixtures. Pillow and PyAV handle frame evidence. FFmpeg provides optional AAC muxing. Render, inspect and clean use the standard POSIX fcntl module on Linux or WSL2. Native Windows artifact writing is unsupported. The CV examples require no ML runtime, training data, web server or provider key.
