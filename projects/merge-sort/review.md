# Review — Merge Sort (`projects/merge-sort`)

## Final Artifact
- **File**: `outputs/projects/merge-sort/final/video.mp4`
- **Resolution / FPS / Duration**: `1920×1080`, `60 fps`, `h264`, `45.38s`
- **Audio**: `aac`, `48000 Hz`, stereo (`2 ch`), `45.33s` (`mode: scene-audio` — procedural SFX + ambient bed, `mean: -29.0 dB`, `max: -9.1 dB` in MP4; `mean: -26.0 dB`, `max: -6.1 dB` in WAV)
- **SHA-256**: `5849845c4246454afacfd5a36f990c52ea2383cac754dbd8591d5587be08844e`
- **Mid File**: `outputs/projects/merge-sort/mid/video.mp4` (`1280×720`, `60 fps`, `45.38s`, SHA-256 `39bbb54ca9049bba6273f1a736b907e9599d8894a3f543406390d315dc017c27`)

## Revisions Made During Preview QA
1. Fixed Manim `IndexError` caused by whitespace-only `label(" ", ...)` placeholders by switching to zero-size invisible `Dot` anchors and placing `code_hl` cleanly behind `code_mobs`.
2. Replaced `.animate.become()` text swaps on `caption`, `stats_lbl`, `vars_text`, and `cmp_lbl` with clean instant swaps to prevent mid-transition glyph scrambling.
3. Tightened horizontal margins into the 5% safe frame (`x ∈ [-6.4, +6.4]`), clearing all four checkpoint warnings (`intro`, `hero_merge_start`, `hero_stability_tie`, `summary`).
4. **Audio bug fix**: First audio render reused Manim's partial-movie cache (`skip_animations=True` after `ambient_bed`), causing Manim to drop every subsequent `cue()` call and leaving `video.wav` equal to only `-25 dB` `ambient_pad` (`max_volume: -31.1 dB` in MP4). Raised cue gains (`ambient_bed: -18 dB`, `tick: -9/-10 dB`, `whoosh: -9 dB`, `pop/pulse: -6 dB`, `resolve: -4 dB`, `chime: -3 dB`), cleared `outputs/projects/merge-sort/cache`, and performed a full clean re-render. Verified `393,434` samples of mixed SFX energy above `ambient_pad` and clean headroom (`-6.1 dB` peak WAV / `-9.1 dB` peak MP4).

## Verdicts
- **Technical**: Passed (`viz check`, `viz render`, `viz inspect --profile final`, `ffprobe` confirmed `h264` + `aac` stereo `48 kHz`, zero LaTeX/safe-frame issues).
- **Audio listening**: Unverified directly in a speaker/browser player; stream presence, codec, duration, and sample rate verified via `viz inspect` and `ffprobe`.
- **Numerical / Algorithmic**: Verified independently by `logic.py` (`verify_stability()` compares output uid-by-uid against Python's Timsort `sorted()`; `11` comparisons, `16` writes, `27a` precedes `27b`).
- **Visual (Contact Sheet)**: Crisp legibility across both panels, clean separation of recursion tree and `L`/`R` auxiliary tracks, clear tie highlight at `27a == 27b`, unclipped final summary.
- **Motion (Normal-speed playback)**: Unverified in live browser viewer (only contact-sheet frames and technical stream decode inspected directly). Run `uv run viz view` to inspect continuous playback interactively.
