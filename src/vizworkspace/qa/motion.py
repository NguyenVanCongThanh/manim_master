"""Plan review samples and write a portable, offline player."""

from html import escape
from math import isfinite


def sample_times(events, duration):
    times = set()
    for name, bounds in events.items():
        start, end = bounds
        if not (isfinite(start) and isfinite(end) and 0 <= start < end < duration):
            raise ValueError(f"Invalid movement interval: {name}")
        times.update([start, (start + end) / 2, end])
    return times


def player(folder, events, sha):
    links = "".join(
        f'<button data-start="{float(start)}" data-end="{float(end)}">{escape(name)}</button>'
        for name, (start, end) in events.items()
    )
    markup = (
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Motion review</title>
<style>body{margin:2% auto;width:min(96%,1080px);background:#0b1320;color:#edf3fa;font:16px system-ui}
video{width:100%;max-height:70vh}button{background:#19324b;color:inherit;border:none;padding:10px;margin:4px;cursor:pointer}
a{color:#95f3c7}code{overflow-wrap:anywhere}</style>
<h1>Motion review</h1><video controls playsinline src="video.mp4"></video>
<p>Watch at normal speed, then select a movement to loop it at half speed.</p>
<button id="full">Play from start</button>"""
        + links
        + """
<p><a href="contact-sheet.png">Samples</a> · <a href="technical.json">Technical checks</a></p>
<code>SHA-256 """
        + sha
        + """</code><script>
const film=document.querySelector('video');
let loop=null;
document.querySelectorAll('[data-start]').forEach(b=>b.onclick=()=>{
 loop=[+b.dataset.start,+b.dataset.end]; film.currentTime=loop[0];film.playbackRate=.5;film.play();
});
film.ontimeupdate=()=>{if(loop && film.currentTime>=loop[1])film.currentTime=loop[0]};
document.getElementById('full').onclick=()=>{loop=null;film.currentTime=0;film.playbackRate=1;film.play()};
</script></html>"""
    )
    (folder / "review.html").write_text(markup)
