import av
from PIL import Image, ImageDraw

from vizworkspace.design.theme import T

MAX_SHEET_TILES = 16


def _render_sheet(tiles, dest):
    rows = (len(tiles) + 1) // 2
    sheet = Image.new("RGB", (960, max(1, rows) * 296), T.bg)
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


def extract(video, times, duration, fps, *, stats=None):
    dest = video.parent / "frames"
    dest.mkdir(exist_ok=True)
    if any(t >= duration for t in times):
        raise ValueError("Keyframe outside video")
    marks = sorted({0, *times, duration / 2, max(0, duration - 1 / fps)})
    tiles = []
    index = 0
    previous = None
    for old_page in video.parent.glob("contact-sheet-*.png"):
        old_page.unlink()
    single_sheet = video.parent / "contact-sheet.png"
    if len(marks) > MAX_SHEET_TILES and single_sheet.exists():
        single_sheet.unlink()

    def samples(frames):
        nonlocal previous, index
        for frame in frames:
            if previous is not None and not 0 < frame.time - previous < 2.1 / fps:
                raise ValueError(f"Unexpected timestamp at {frame.time}")
            previous = frame.time
            while index < len(marks) and frame.time + 0.51 / fps >= marks[index]:
                img = frame.to_image()
                img.save(dest / f"{index:03}.png")
                if index == len(marks) // 2:
                    img.save(video.parent / "thumbnail.png")
                tiles.append((img.resize((480, 270)), float(frame.time)))
                index += 1
                if len(tiles) == MAX_SHEET_TILES or index == len(marks):
                    page = (index - 1) // MAX_SHEET_TILES + 1
                    if len(marks) > MAX_SHEET_TILES:
                        _render_sheet(tiles, video.parent / f"contact-sheet-{page:02}.png")
                    else:
                        _render_sheet(tiles, single_sheet)
                    tiles.clear()
            yield frame

    with av.open(str(video)) as container:
        frames = samples(container.decode(video=0))
        if stats is not None:
            from .diagnostics import measure

            stats.update(measure(frames, fps))
        else:
            for _ in frames:
                pass
    if index != len(marks):
        raise ValueError("Incomplete frames")
    return marks
