"""Plan review samples and write a portable, offline player."""

from html import escape

from vizworkspace.core.timing import sample_times


def player(folder, events, sha, *, subtitles=False, sheets=(), fps=60, language="en"):
    links = "".join(
        f'<button data-start="{float(start)}" data-end="{float(end)}">{escape(name)}</button>'
        for name, (start, end) in events.items()
    )
    from base64 import b64encode

    encoded = b64encode((folder / "subtitles.vtt").read_bytes()).decode() if subtitles else ""
    track = (
        f'<track kind="subtitles" srclang="{escape(language)}" label="{escape(language)}" src="data:text/vtt;base64,{encoded}" default>'
        if subtitles
        else ""
    )
    if sheets:
        sheet_links = " · ".join(
            f'<a href="{escape(name)}">Sheet {idx}</a>' for idx, name in enumerate(sheets, start=1)
        )
    else:
        sheet_links = '<a href="contact-sheet.png">Samples</a>'
    subtitle_links = (
        ' · <a href="subtitles.srt">SRT</a> · <a href="subtitles.vtt">VTT</a>' if subtitles else ""
    )
    markup = (
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Motion review</title>
<style>body{margin:2% auto;width:min(96%,1080px);background:#0b1320;color:#edf3fa;font:16px system-ui}
video{width:100%;max-height:70vh}button{background:#19324b;color:inherit;border:none;padding:8px 12px;margin:4px;cursor:pointer}
button.active{outline:2px solid #95f3c7}a{color:#95f3c7}code{overflow-wrap:anywhere}.bar{margin:8px 0}</style>
<h1>Motion review</h1><video controls playsinline src="video.mp4">"""
        + track
        + """</video>
<p>Watch at normal speed, then select a movement to loop it slowly. Keys: Space, Left/Right, [ / ].</p>
<div class="bar"><button id="full">Play from start</button>
<button data-rate="0.25">0.25x</button><button data-rate="0.5">0.5x</button><button data-rate="1" class="active">1x</button></div>
<div class="bar">"""
        + links
        + """</div>
<p>"""
        + sheet_links
        + subtitle_links
        + """ · <a href="technical.json">Technical checks</a></p>
<code>SHA-256 """
        + sha
        + """</code><script>
const film=document.querySelector('video');
const step=1/"""
        + str(float(fps))
        + """;
let loop=null;
function setRate(r){
 film.playbackRate=r;
 document.querySelectorAll('[data-rate]').forEach(b=>b.classList.toggle('active',+b.dataset.rate===r));
}
document.querySelectorAll('[data-rate]').forEach(b=>b.onclick=()=>setRate(+b.dataset.rate));
document.querySelectorAll('[data-start]').forEach(b=>b.onclick=()=>{
 loop=[+b.dataset.start,+b.dataset.end]; film.currentTime=loop[0]; setRate(.5); film.play();
});
function monitor(){
 if(loop && !film.paused && film.currentTime>=loop[1]) film.currentTime=loop[0];
 requestAnimationFrame(monitor);
}
monitor();
document.getElementById('full').onclick=()=>{loop=null;film.currentTime=0;setRate(1);film.play()};
document.onkeydown=e=>{
 if(e.target.tagName==='BUTTON' && e.code==='Space') return;
 if(['ArrowLeft','ArrowRight','[',']'].includes(e.key)){e.preventDefault();film.pause();}
 if(e.code==='Space'){e.preventDefault();film.paused?film.play():film.pause();}
 else if(e.key==='ArrowLeft'){film.currentTime=Math.max(0,film.currentTime-step);}
 else if(e.key==='ArrowRight'){film.currentTime=Math.min(film.duration||1e9,film.currentTime+step);}
 else if(e.key==='[' && loop){film.currentTime=loop[0];}
 else if(e.key===']' && loop){film.currentTime=loop[1];}
};
</script></html>"""
    )
    (folder / "review.html").write_text(markup)


__all__ = ["player", "sample_times"]
