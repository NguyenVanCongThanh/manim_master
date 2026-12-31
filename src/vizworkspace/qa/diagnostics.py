"""Informational motion diagnostics (never a pass/fail quality score)."""

import av
import numpy as np


def near_still_report(
    video,
    *,
    width=320,
    height=180,
    luma_threshold=6,
    pixel_threshold=12,
    min_seconds=0.75,
):
    """Locate long near-still intervals to prioritize manual playback review.

    Deliberate reading pauses will appear here; do not optimize toward a target
    percentage.
    """
    prev = None
    total_frames = 0
    still_frames = 0
    fps_estimate = None
    run_start = None
    intervals = []
    last_time = 0.0

    with av.open(str(video)) as container:
        stream = container.streams.video[0]
        if stream.average_rate:
            fps_estimate = float(stream.average_rate)
        for frame in container.decode(video=0):
            total_frames += 1
            t = (
                float(frame.time)
                if frame.time is not None
                else ((total_frames - 1) / fps_estimate if fps_estimate else 0.0)
            )
            gray = np.asarray(frame.to_image().convert("L").resize((width, height)), dtype=np.int16)
            if prev is not None:
                changed = int(np.count_nonzero(np.abs(gray - prev) >= luma_threshold))
                is_still = changed < pixel_threshold
                if is_still:
                    still_frames += 1
                    if run_start is None:
                        run_start = last_time
                elif run_start is not None:
                    span = t - run_start
                    if span >= min_seconds:
                        intervals.append(
                            {
                                "start": round(run_start, 3),
                                "end": round(t, 3),
                                "duration": round(span, 3),
                            }
                        )
                    run_start = None
            prev = gray
            last_time = t

    if run_start is not None and last_time - run_start >= min_seconds:
        intervals.append(
            {
                "start": round(run_start, 3),
                "end": round(last_time, 3),
                "duration": round(last_time - run_start, 3),
            }
        )
    return {
        "frames_decoded": total_frames,
        "near_still_fraction": round(still_frames / max(1, total_frames - 1), 3),
        "intervals": intervals,
        "note": "Informational only; reading pauses may appear as near-still.",
    }
