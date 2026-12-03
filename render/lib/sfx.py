"""Synthesized SFX for V3 Shorts (directive §2: generated, no copyrighted music). All made from noise/sines here.
mix(events, dur, out_wav): events = [(t_seconds, kind, gain)], kinds: whoosh, tick, slam, print, ding, pop."""
import wave
import numpy as np

SR = 48000
_rng = np.random.default_rng(7)


def _env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)


def _lp(x, k):
    """cheap one-pole low-pass, k in (0,1): smaller = darker."""
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc); y[i] = acc
    return y


def whoosh(d=0.42):
    n = int(SR * d); x = _rng.standard_normal(n)
    # band sweep: high-pass of low-pass with rising cutoff
    k = np.linspace(0.02, 0.35, n); y = np.empty(n); acc = 0.0
    for i in range(n):
        acc += k[i] * (x[i] - acc); y[i] = acc
    y = y - _lp(y, 0.01)
    shape = np.sin(np.linspace(0, np.pi, n)) ** 1.6
    return 0.9 * y / (np.abs(y).max() + 1e-9) * shape


def tick(d=0.05):
    n = int(SR * d); t = np.arange(n) / SR
    return 0.6 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.008) + 0.25 * _rng.standard_normal(n) * np.exp(-t / 0.003)


def pop(d=0.09):
    n = int(SR * d); t = np.arange(n) / SR
    f = 900 * np.exp(-t / 0.03) + 300
    return 0.7 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03)


def slam(d=0.5):
    n = int(SR * d); t = np.arange(n) / SR
    f = 120 * np.exp(-t / 0.08) + 45
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    crack = _lp(_rng.standard_normal(n), 0.5) * np.exp(-t / 0.02)
    return 0.95 * body + 0.35 * crack


def printer(d=0.32):
    """receipt-printer chatter: fast train of clicks."""
    n = int(SR * d); out = np.zeros(n)
    c = tick(0.012) * 0.6
    for s in range(0, n - len(c), int(SR * 0.018)):
        out[s:s + len(c)] += c * (0.7 + 0.3 * _rng.random())
    return out * np.sin(np.linspace(0, np.pi, n)) ** 0.3


def ding(d=0.9):
    n = int(SR * d); t = np.arange(n) / SR
    return 0.45 * (np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t / 0.25)


KINDS = {'whoosh': whoosh, 'tick': tick, 'slam': slam, 'print': printer, 'ding': ding, 'pop': pop}
_cache = {}


def mix(events, dur, out_wav, master=0.32):
    buf = np.zeros(int(SR * (dur + 1)))
    for t, kind, g in events:
        if kind not in _cache: _cache[kind] = KINDS[kind]()
        s = _cache[kind]; i = int(t * SR)
        if i < 0 or i >= len(buf): continue
        e = min(len(buf), i + len(s)); buf[i:e] += g * s[:e - i]
    buf = buf[:int(SR * dur)] * master
    buf = np.clip(buf, -1, 1)
    with wave.open(out_wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    return out_wav
