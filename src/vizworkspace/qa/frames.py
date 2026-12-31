import av
from PIL import Image, ImageDraw

MAX_SHEET_TILES = 16


def _render_sheet(tiles, dest):
    rows = (len(tiles) + 1) // 2
    sheet = Image.new("RGB", (960, max(1, rows) * 296), "#0B1020")
    draw = ImageDraw.Draw(sheet)
    for idx, (img, timestamp) in enumerate(tiles):
        x, y = idx % 2 * 480, idx // 2 * 296
        sheet.paste(img.resize((480, 270)), (x, y))
        draw.text((x + 10, y + 273), f"{timestamp:.2f} s", fill="white")
    sheet.save(dest)


def list_sheets(folder):
    """Return paginated contact-sheet filenames (or legacy contact-sheet.png)."""
    pages = sorted(p.name for p in folder.glob("contact-sheet-*.png"))
    if pages:
        return pages
    legacy = folder / "contact-sheet.png"
    return [legacy.name] if legacy.exists() else []


def extract(video, times, duration, fps):
    dest = video.parent / "frames"
    dest.mkdir(exist_ok=True)
    if any(t >= duration for t in times):
        raise ValueError("Keyframe outside video")
    marks = sorted({0, *times, duration / 2, max(0, duration - 1 / fps)})
    tiles = []
    index = 0
    previous = None
    with av.open(str(video)) as container:
        for frame in container.decode(video=0):
            if previous is not None and not 0 < frame.time - previous < 2.1 / fps:
                raise ValueError(f"Unexpected timestamp at {frame.time}")
            previous = frame.time
            while index < len(marks) and frame.time + 0.51 / fps >= marks[index]:
                img = frame.to_image()
                img.save(dest / f"{index:03}.png")
                if index == len(marks) // 2:
                    img.save(video.parent / "thumbnail.png")
                tiles.append((img, float(frame.time)))
                index += 1
    if index != len(marks):
        raise ValueError("Incomplete frames")
    for old_page in video.parent.glob("contact-sheet-*.png"):
        old_page.unlink()
    if len(tiles) <= MAX_SHEET_TILES:
        _render_sheet(tiles, video.parent / "contact-sheet.png")
    else:
        for page_idx in range(0, len(tiles), MAX_SHEET_TILES):
            chunk = tiles[page_idx : page_idx + MAX_SHEET_TILES]
            name = f"contact-sheet-{page_idx // MAX_SHEET_TILES + 1:02}.png"
            _render_sheet(chunk, video.parent / name)
        # Preserve contact-sheet.png as the opening page for backward-compatible links.
        _render_sheet(tiles[:MAX_SHEET_TILES], video.parent / "contact-sheet.png")
    return marks
