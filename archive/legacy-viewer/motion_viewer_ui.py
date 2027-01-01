"""Archived legacy motion viewer HTML/CSS/JS.

Moved out of `src/vizworkspace/qa/motion.py` so a replacement UI can be
built cleanly later. Safe to restore or delete at any time.
"""

from __future__ import annotations

VIEWER_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>vizworkspace viewer</title>
<link rel="stylesheet" href="/viewer.css">
</head>
<body>
<header class="top">
  <h1>Motion review</h1>
  <select id="picker" aria-label="Select rendered video"></select>
</header>
<main id="content">
  <video id="film" controls playsinline></video>
  <p class="hint">Watch at normal speed, then loop a motion window slowly. Keys: Space, Left/Right, [ / ].</p>
  <div class="bar">
    <button id="full" type="button">Play from start</button>
    <button type="button" data-rate="0.25">0.25x</button>
    <button type="button" data-rate="0.5">0.5x</button>
    <button type="button" data-rate="1" class="active">1x</button>
  </div>
  <div id="loops" class="bar"></div>
  <p id="links" class="links"></p>
  <code id="meta"></code>
</main>
<p id="empty" hidden>No rendered videos found under outputs/projects/.</p>
<script src="/viewer.js" defer></script>
</body>
</html>
"""

VIEWER_CSS = """body{margin:2% auto;width:min(96%,1080px);background:#0b1320;color:#edf3fa;font:16px system-ui,sans-serif}
.top{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;margin-bottom:12px}
h1{margin:0;font-size:1.35rem}
select{background:#19324b;color:inherit;border:1px solid #355472;padding:8px 10px;font:inherit;min-width:260px}
video{width:100%;max-height:70vh;background:#000}
button{background:#19324b;color:inherit;border:none;padding:8px 12px;margin:4px 4px 4px 0;cursor:pointer;font:inherit}
button.active{outline:2px solid #95f3c7}
a{color:#95f3c7}
code{overflow-wrap:anywhere;font-size:0.88rem;color:#c3d3e4}
.bar{margin:8px 0}
.hint,.links{font-size:0.95rem}
"""

VIEWER_JS = """const picker = document.getElementById('picker');
const film = document.getElementById('film');
const loopsBar = document.getElementById('loops');
const linksEl = document.getElementById('links');
const metaEl = document.getElementById('meta');
const contentEl = document.getElementById('content');
const emptyEl = document.getElementById('empty');

let videos = [];
let current = null;
let loop = null;
let step = 1 / 60;

function setRate(rate) {
  film.playbackRate = rate;
  document.querySelectorAll('[data-rate]').forEach((btn) => {
    btn.classList.toggle('active', Number(btn.dataset.rate) === rate);
  });
}

function addLink(parent, href, text, addSep) {
  if (addSep) parent.appendChild(document.createTextNode(' · '));
  const a = document.createElement('a');
  a.setAttribute('href', href);
  a.textContent = text;
  parent.appendChild(a);
}

function selectVideo(item) {
  current = item;
  loop = null;
  step = 1 / Math.max(1, Number(item.fps) || 60);
  const base = `/media/${encodeURIComponent(item.project)}/${encodeURIComponent(item.profile)}`;
  film.pause();
  film.replaceChildren();
  film.setAttribute('src', `${base}/video.mp4`);
  if (item.has_subtitles) {
    const track = document.createElement('track');
    track.setAttribute('kind', 'subtitles');
    track.setAttribute('srclang', item.language || 'en');
    track.setAttribute('label', item.language || 'en');
    track.setAttribute('src', `${base}/subtitles.vtt`);
    track.setAttribute('default', '');
    film.appendChild(track);
  }
  film.load();
  setRate(1);

  loopsBar.replaceChildren();
  Object.entries(item.motion || {}).forEach(([name, bounds]) => {
    if (!Array.isArray(bounds) || bounds.length !== 2) return;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = name;
    btn.addEventListener('click', () => {
      loop = [Number(bounds[0]), Number(bounds[1])];
      film.currentTime = loop[0];
      setRate(0.5);
      film.play().catch(() => {});
    });
    loopsBar.appendChild(btn);
  });

  linksEl.replaceChildren();
  let sep = false;
  (item.sheets || []).forEach((sheet, idx) => {
    addLink(linksEl, `${base}/${encodeURIComponent(sheet)}`, `Sheet ${idx + 1}`, sep);
    sep = true;
  });
  if (item.has_subtitles) {
    addLink(linksEl, `${base}/subtitles.srt`, 'SRT', sep);
    addLink(linksEl, `${base}/subtitles.vtt`, 'VTT', true);
    sep = true;
  }
  if (item.has_technical) {
    addLink(linksEl, `${base}/technical.json`, 'Technical checks', sep);
    sep = true;
  }
  const bits = [];
  if (item.width && item.height) bits.push(`${item.width}x${item.height}`);
  if (item.fps) bits.push(`${item.fps} fps`);
  if (item.duration) bits.push(`${Number(item.duration).toFixed(2)} s`);
  if (item.sha256) bits.push(`SHA-256 ${item.sha256}`);
  metaEl.textContent = bits.join(' · ');
  window.location.hash = `${item.project}/${item.profile}`;
}

function monitor() {
  if (loop && !film.paused && film.currentTime >= loop[1]) {
    film.currentTime = loop[0];
  }
  requestAnimationFrame(monitor);
}
monitor();

document.querySelectorAll('[data-rate]').forEach((btn) => {
  btn.addEventListener('click', () => setRate(Number(btn.dataset.rate)));
});
document.getElementById('full').addEventListener('click', () => {
  loop = null;
  film.currentTime = 0;
  setRate(1);
  film.play().catch(() => {});
});
picker.addEventListener('change', () => {
  const chosen = videos[Number(picker.value)];
  if (chosen) selectVideo(chosen);
});
document.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'SELECT') return;
  if (e.target.tagName === 'BUTTON' && e.code === 'Space') return;
  if (['ArrowLeft', 'ArrowRight', '[', ']'].includes(e.key)) {
    e.preventDefault();
    film.pause();
  }
  if (e.code === 'Space') {
    e.preventDefault();
    if (film.paused) film.play().catch(() => {});
    else film.pause();
  } else if (e.key === 'ArrowLeft') {
    film.currentTime = Math.max(0, film.currentTime - step);
  } else if (e.key === 'ArrowRight') {
    film.currentTime = Math.min(film.duration || 1e9, film.currentTime + step);
  } else if (e.key === '[' && loop) {
    film.currentTime = loop[0];
  } else if (e.key === ']' && loop) {
    film.currentTime = loop[1];
  }
});

fetch('/api/videos')
  .then((res) => res.json())
  .then((list) => {
    videos = list;
    if (!videos.length) {
      contentEl.hidden = true;
      emptyEl.hidden = false;
      return;
    }
    videos.forEach((item, idx) => {
      const opt = document.createElement('option');
      opt.value = String(idx);
      const badge = item.has_subtitles ? ' [CC]' : '';
      opt.textContent = `${item.project} / ${item.profile}${badge}`;
      picker.appendChild(opt);
    });
    const wanted = decodeURIComponent(window.location.hash.slice(1));
    const idx = Math.max(
      0,
      videos.findIndex((v) => `${v.project}/${v.profile}` === wanted),
    );
    picker.value = String(idx);
    selectVideo(videos[idx]);
  })
  .catch(() => {
    contentEl.hidden = true;
    emptyEl.hidden = false;
    emptyEl.textContent = 'Could not load video catalog.';
  });
"""
