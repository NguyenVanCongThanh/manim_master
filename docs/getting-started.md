# Cài đặt trên Ubuntu và WSL2

Dùng filesystem Linux, mở terminal tại thư mục gốc. Cài [uv](https://docs.astral.sh/uv/getting-started/installation/) và các thư viện hệ thống.

```sh
sudo apt update
sudo apt install -y build-essential pkg-config libcairo2-dev libpango1.0-dev ffmpeg fontconfig fonts-noto-core fonts-dejavu-core texlive-latex-extra texlive-fonts-recommended dvisvgm
uv python install 3.12
uv sync --locked
uv run viz doctor --json
uv run pytest tests/render
```

Bài test render tạo video 4 giây, giải mã, trích ảnh và kiểm tra metadata. Mở preview một bài mẫu để kiểm tra dấu tiếng Việt bằng mắt.

## Khi không có sudo

Nếu máy đã có compiler, font, TeX, zlib và [micromamba](https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html), tạo môi trường native riêng. Cách sau dành cho Linux x86-64. Đặt micromamba trên PATH hoặc gọi bằng đường dẫn của nó.

```sh
micromamba create -y --override-channels -c conda-forge -p "$PWD/.native/env" cairo pango glib zlib freetype pkg-config 'ffmpeg=7'
export PKG_CONFIG_PATH="$PWD/.native/env/lib/pkgconfig:/usr/lib/x86_64-linux-gnu/pkgconfig:/usr/share/pkgconfig"
export LDFLAGS="-Wl,-rpath,$PWD/.native/env/lib -L$PWD/.native/env/lib"
uv sync --locked
uv run viz doctor
```

CLI tự tìm ffmpeg và ffprobe trong .native/env/bin khi PATH thiếu. Không di chuyển thư mục native sau khi build. Nếu đổi vị trí, tạo lại môi trường và build lại pycairo, manimpango. uv.lock chỉ khóa dependency Python.
