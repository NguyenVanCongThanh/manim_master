# Ubuntu and WSL2 setup

Work in a Linux filesystem. Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run from the root.

```sh
sudo apt update
sudo apt install -y build-essential pkg-config libcairo2-dev libpango1.0-dev ffmpeg fontconfig fonts-noto-core fonts-dejavu-core texlive-latex-extra texlive-fonts-recommended dvisvgm
uv python install 3.12
uv sync --locked
uv run viz doctor --json
uv run pytest tests/render
```

The smoke test projects coordinates onto a point, encodes a short clip and checks stream, frames and metadata. Review a full preview for type and pacing.

## Without sudo

On Linux x86-64 with compiler, system fonts, TeX and [micromamba](https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html), a private prefix is also possible. Skip creation if the workspace already has working native libraries.

```sh
micromamba create -y --override-channels -c conda-forge -p "$PWD/.native/env" cairo pango glib zlib freetype pkg-config 'ffmpeg=7'
export PKG_CONFIG_PATH="$PWD/.native/env/lib/pkgconfig:/usr/lib/x86_64-linux-gnu/pkgconfig:/usr/share/pkgconfig"
export LDFLAGS="-Wl,-rpath,$PWD/.native/env/lib -L$PWD/.native/env/lib"
uv sync --locked
uv run viz doctor
```

The CLI falls back to .native/env/bin for FFmpeg and ffprobe. Rebuild native bindings if the prefix moves. uv.lock pins Python dependencies only.

## Media support

Use Ubuntu or WSL2 with local POSIX file locking. Confirm `uv run viz doctor` finds FFmpeg and ffprobe before rendering [optional narration](workflow.md#narration). Audio requires an AAC encoder. Video-only projects need no recordings or speech service. Run `uv run viz view` to browse rendered videos in a local browser.
