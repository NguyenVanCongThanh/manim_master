import av
from PIL import Image, ImageDraw


def extract(video, times, duration, fps):
    dest = video.parent / "frames"
    dest.mkdir(exist_ok=True)
    if any(t >= duration for t in times):
        raise ValueError("Keyframe outside video")
    marks = sorted({0, *times, duration / 2, max(0, duration - 1 / fps)})
    sheet = Image.new("RGB", (960, ((len(marks) + 1) // 2) * 296), "#0B1020")
    draw = ImageDraw.Draw(sheet)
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
                x, y = index % 2 * 480, index // 2 * 296
                sheet.paste(img.resize((480, 270)), (x, y))
                draw.text((x + 10, y + 273), f"{frame.time:.2f} s", fill="white")
                index += 1
    if index != len(marks):
        raise ValueError("Incomplete frames")
    sheet.save(video.parent / "contact-sheet.png")
    return marks
