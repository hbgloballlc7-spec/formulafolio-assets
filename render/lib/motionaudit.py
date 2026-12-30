"""#27 machine motion audit (strategist review 2026-12-28 §2): frame-diff over 0.5 s steps; every 1.2 s window
from 0 s to the end must contain a step whose change is above threshold.
change(t) = share of pixels (160x284 gray) whose value moves by more than DELTA between t and t+0.5 s."""
import subprocess, sys
import numpy as np

W, H, STEP, WIN, DELTA = 160, 284, 0.5, 1.2, 24
THRESH = 0.06          # share of pixels; calibrated Dec 29 2026 on the V4b samples (see table() notes)


def frames(video, fps=4):
    """gray frames every 0.25 s -> (array [n, H, W], fps)"""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True, check=True, timeout=900)
    a = np.frombuffer(r.stdout, np.uint8)
    return a.reshape(-1, H, W).astype(np.int16), fps


def audit(video, thresh=THRESH):
    f, fps = frames(video)
    k = int(STEP * fps)
    ch = [(i / fps, float((np.abs(f[i + k] - f[i]) > DELTA).mean())) for i in range(len(f) - k)]
    dur = len(f) / fps
    bad, t = [], 0.0
    while t + WIN <= dur - STEP + 1e-6:
        # steps that START inside [t, t+WIN-STEP] (both ends of the 0.5 s step inside the window)
        best = max((c for s, c in ch if t - 1e-6 <= s <= t + WIN - STEP + 1e-6), default=0.0)
        if best < thresh: bad.append((round(t, 2), round(best, 3)))
        t += 0.25
    return ch, bad, dur


def merge(bad):
    """window starts -> [(from, to)] static spans"""
    out = []
    for t, _ in bad:
        if out and t - out[-1][1] <= 0.25 + 1e-6: out[-1][1] = t
        else: out.append([t, t])
    return [(a, b + WIN) for a, b in out]


def table(video, thresh=THRESH):
    ch, bad, dur = audit(video, thresh)
    spans = merge(bad)
    lines = [f"Machine motion audit (#27): {dur:.1f} s; change = share of pixels moving > {DELTA}/255 over a 0.5 s step; "
             f"threshold {thresh:.0%}; {len(bad)} of the 1.2 s windows (0.25 s apart) have no step above it."]
    lines.append("Static spans (1.2 s windows with no change above threshold): " + (', '.join(f"{a:.2f}-{b:.2f} s" for a, b in spans) or 'none'))
    lines.append("Per-second max change: " + ' '.join(f"{int(s)}s:{max(c for t, c in ch if int(t) == int(s)):.0%}" for s in sorted({int(t) for t, _ in ch})))
    return '\n'.join(lines), len(bad), spans


if __name__ == '__main__':
    for v in sys.argv[1:]:
        print(v); print(table(v)[0]); print()
