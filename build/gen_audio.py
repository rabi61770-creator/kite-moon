"""Score + foley for 'The Kite Who Wanted the Moon'.

Everything is synthesised so the film has no licensing strings and stays in the
paper-cutout world: soft bansuri, santoor plucks, a tanpura drone, tabla for the
storm, and paper foley (rustle, crinkle, snip, flap, twang, tear, splash).
"""
import numpy as np, os, wave, json
from scipy import signal

SR = 44100
OUT = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/audio"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2026)
DUR = 95.0


def tt(n):
    return np.arange(n) / SR


def secs(x):
    return int(round(x * SR))


def noise(n, seed=None):
    r = rng if seed is None else np.random.default_rng(seed)
    return r.standard_normal(n).astype(np.float32)


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo / (SR / 2), min(0.99, hi / (SR / 2))], "band", output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def lp(x, f, order=2):
    sos = signal.butter(order, f / (SR / 2), "low", output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def hp(x, f, order=2):
    sos = signal.butter(order, f / (SR / 2), "high", output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def env(n, a=0.01, d=0.2, s=0.6, r=0.3, sus=None):
    a, d, r = secs(a), secs(d), secs(r)
    nn = n
    e = np.ones(nn, np.float32)
    a = min(a, nn); d = min(d, max(0, nn - a)); r = min(r, max(0, nn - a - d))
    if a: e[:a] = np.linspace(0, 1, a)
    if d: e[a:a + d] = np.linspace(1, s, d)
    e[a + d:nn - r] = s
    if r: e[nn - r:] = np.linspace(s, 0, r)
    return e


def expdec(n, tau):
    return np.exp(-np.arange(n) / (tau * SR)).astype(np.float32)


def place(buf, sig, t, gain=1.0, pan=0.0):
    """buf: (N,2) float32."""
    i = secs(t)
    if i >= buf.shape[0]:
        return
    n = min(len(sig), buf.shape[0] - i)
    l = gain * (1 - max(0, pan)) ** 0.5
    r = gain * (1 + min(0, pan)) ** 0.5
    # equal-power-ish
    th = (pan + 1) * np.pi / 4
    buf[i:i + n, 0] += sig[:n] * gain * np.cos(th)
    buf[i:i + n, 1] += sig[:n] * gain * np.sin(th)


NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7,
        "G#": 8, "A": 9, "A#": 10, "B": 11}


def f(name):
    if name == "-":
        return 0.0
    p = name[:-1]; octv = int(name[-1])
    return 440.0 * 2 ** ((NOTE[p] + (octv - 4) * 12 - 9) / 12)


# --------------------------------------------------------------- instruments
def bansuri(freq, dur, vel=0.6, breath=0.5, vib=1.0):
    n = secs(dur)
    if n <= 8:
        return np.zeros(4, np.float32)
    t = tt(n)
    vibf = 4.8 + 0.6 * np.sin(2 * np.pi * 0.7 * t)
    depth = 0.006 * vib * np.clip(t / 0.25, 0, 1)
    ph = 2 * np.pi * np.cumsum(freq * (1 + depth * np.sin(2 * np.pi * np.cumsum(vibf) / SR))) / SR
    tone = (np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.09 * np.sin(3 * ph)
            + 0.035 * np.sin(4 * ph))
    br = bp(noise(n, 11), 900, 5200) * (0.10 * breath)
    br *= (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * t + 1))
    s = tone * 0.5 + br
    e = env(n, 0.055, 0.12, 0.82, min(0.28, dur * 0.35))
    return (s * e * vel * 0.55).astype(np.float32)


def santoor(freq, dur, vel=0.6):
    n = secs(dur)
    t = tt(n)
    s = np.zeros(n, np.float32)
    for k in range(1, 8):
        amp = 1.0 / (k ** 1.35)
        tau = (0.55 / (1 + 0.55 * (k - 1))) * (220.0 / max(90.0, freq)) ** 0.25
        s += amp * np.sin(2 * np.pi * freq * k * t + 0.3 * k) * expdec(n, tau)
    s += bp(noise(n, 12), 1800, 7000)[:n] * expdec(n, 0.012) * 0.35
    e = env(n, 0.003, 0.02, 0.9, min(0.5, dur * 0.5))
    return (s * e * vel * 0.3).astype(np.float32)


def tanpura_pluck(freq, dur=5.5, vel=0.5):
    n = secs(dur)
    t = tt(n)
    s = np.zeros(n, np.float32)
    for k in range(1, 9):
        amp = 1.0 / (k ** 1.1)
        tau = 3.4 / (1 + 0.35 * (k - 1))
        s += amp * np.sin(2 * np.pi * freq * k * t * (1 + 0.0004 * k)) * expdec(n, tau)
    jaw = 0.5 + 0.5 * np.sin(2 * np.pi * freq * 2 * t)  # jawari shimmer
    s *= (0.75 + 0.25 * jaw)
    e = env(n, 0.01, 0.3, 0.5, 1.2)
    return (s * e * vel * 0.16).astype(np.float32)


def tabla_dayan(freq=300, dur=0.35, vel=0.7):
    n = secs(dur)
    t = tt(n)
    s = np.sin(2 * np.pi * freq * t * (1 + 0.02 * np.exp(-t * 30))) * expdec(n, 0.10)
    s += np.sin(2 * np.pi * freq * 1.5 * t) * expdec(n, 0.05) * 0.3
    s += hp(noise(n, 13), 2500) * expdec(n, 0.006) * 0.4
    return (s * vel * 0.5).astype(np.float32)


def tabla_bayan(freq=95, dur=0.5, vel=0.7, bend=1.6):
    n = secs(dur)
    t = tt(n)
    fr = freq * (1 + bend * np.exp(-t * 9))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * expdec(n, 0.22)
    s += lp(noise(n, 14), 300) * expdec(n, 0.03) * 0.5
    return (s * vel * 0.55).astype(np.float32)


# --------------------------------------------------------------- foley
def paper_rustle(dur=0.25, vel=0.5, bright=1.0, seed=1):
    n = secs(dur)
    x = bp(noise(n, seed), 1200 * bright, 9000 * bright)
    mod = np.abs(bp(noise(n, seed + 1), 12, 55))
    mod = 0.25 + 2.2 * mod / (np.max(mod) + 1e-6)
    s = x * mod
    e = env(n, 0.006, 0.05, 0.35, dur * 0.6)
    return (s * e * vel * 0.5).astype(np.float32)


def paper_flap(dur=0.18, vel=0.6, seed=2, low=380, high=2600):
    n = secs(dur)
    x = bp(noise(n, seed), low, high)
    e = env(n, 0.012, 0.06, 0.25, dur * 0.5)
    return (x * e * vel * 1.1).astype(np.float32)


def card_tap(dur=0.14, vel=0.5, freq=180, seed=3):
    n = secs(dur)
    t = tt(n)
    body = np.sin(2 * np.pi * freq * t) * expdec(n, 0.022)
    click = hp(noise(n, seed), 1400) * expdec(n, 0.004)
    return ((body * 0.8 + click * 0.9) * vel * 0.55).astype(np.float32)


def snip(vel=0.6, seed=4):
    n = secs(0.09)
    t = tt(n)
    metal = (np.sin(2 * np.pi * 3100 * t) * 0.5 + np.sin(2 * np.pi * 4700 * t) * 0.3 +
             np.sin(2 * np.pi * 6200 * t) * 0.2)
    s = metal * expdec(n, 0.018) + hp(noise(n, seed), 3000) * expdec(n, 0.004)
    return (s * vel * 0.32).astype(np.float32)


def whoosh(dur=0.7, vel=0.6, f0=280, f1=1500, up=True, seed=5):
    n = secs(dur)
    x = noise(n, seed)
    out = np.zeros(n, np.float32)
    seg = max(1, n // 24)
    for i in range(0, n, seg):
        p = i / n
        c = f0 + (f1 - f0) * (p if up else 1 - p)
        band = bp(x[max(0, i - seg):i + seg], max(80, c * 0.55), min(14000, c * 1.9))
        out[i:i + seg] += band[:len(out[i:i + seg])]
    e = env(n, dur * 0.25, dur * 0.2, 0.6, dur * 0.4)
    return (out * e * vel * 0.55).astype(np.float32)


def creak(dur=0.5, vel=0.4, seed=6):
    n = secs(dur)
    t = tt(n)
    base = 120 + 40 * np.sin(2 * np.pi * 2.3 * t)
    s = np.sin(2 * np.pi * np.cumsum(base) / SR) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t)))
    s = hp(s, 300) * 0.5 + bp(noise(n, seed), 700, 2400) * 0.4
    e = env(n, 0.02, 0.1, 0.7, dur * 0.4)
    return (s * e * vel * 0.5).astype(np.float32)


def twang(dur=0.9, vel=0.7, freq=820, seed=7):
    n = secs(dur)
    t = tt(n)
    fr = freq * (1 - 0.35 * np.clip(t / 0.12, 0, 1)) * (1 + 0.02 * np.sin(2 * np.pi * 24 * t))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * expdec(n, 0.09)
    s += np.sin(2 * np.pi * np.cumsum(fr * 2.02) / SR) * expdec(n, 0.05) * 0.4
    s += hp(noise(n, seed), 2000) * expdec(n, 0.004) * 0.7
    return (s * vel * 0.45).astype(np.float32)


def rain(dur, vel=0.5, seed=8, density=1.0):
    n = secs(dur)
    bed = bp(noise(n, seed), 500, 8000) * 0.5
    bed += bp(noise(n, seed + 1), 180, 900) * 0.35
    drops = np.zeros(n, np.float32)
    r = np.random.default_rng(seed + 2)
    k = int(dur * 260 * density)
    for _ in range(k):
        i = int(r.integers(0, n - 400))
        ln = int(r.integers(90, 380))
        drops[i:i + ln] += (hp(noise(ln, int(r.integers(0, 9999))), 2600) *
                            np.exp(-np.arange(ln) / (ln * 0.3)) * r.uniform(0.1, 0.5))
    s = bed * 0.55 + drops * 0.5
    return (s * vel).astype(np.float32)


def thunder(dur=2.6, vel=0.7, seed=9):
    n = secs(dur)
    t = tt(n)
    x = lp(noise(n, seed), 220) * 1.4 + lp(noise(n, seed + 1), 90) * 1.6
    mod = 0.4 + 0.9 * np.abs(np.sin(2 * np.pi * 0.7 * t + np.sin(2 * np.pi * 0.23 * t)))
    e = env(n, 0.06, 0.5, 0.4, dur * 0.45)
    return (x * mod * e * vel * 0.55).astype(np.float32)


def crack(dur=0.5, vel=0.8, seed=10):
    n = secs(dur)
    s = hp(noise(n, seed), 1800) * expdec(n, 0.03)
    s += np.sin(2 * np.pi * 180 * tt(n)) * expdec(n, 0.05) * 0.4
    return (s * vel * 0.6).astype(np.float32)


def splash(dur=0.9, vel=0.7, seed=11):
    n = secs(dur)
    s = lp(noise(n, seed), 5200) * expdec(n, 0.10)
    s += bp(noise(n, seed + 1), 300, 1500) * expdec(n, 0.06) * 0.6
    e = env(n, 0.004, 0.12, 0.3, dur * 0.5)
    return (s * e * vel * 0.55).astype(np.float32)


def bell(dur=3.0, vel=0.4, freq=660, seed=12):
    n = secs(dur)
    t = tt(n)
    s = np.zeros(n, np.float32)
    for k, a in [(1, 1.0), (2.02, 0.5), (2.99, 0.28), (4.2, 0.16), (5.4, 0.1)]:
        s += a * np.sin(2 * np.pi * freq * k * t) * expdec(n, 1.4 / k)
    s += np.sin(2 * np.pi * freq * 0.5 * t) * expdec(n, 2.4) * 0.4
    return (s * vel * 0.22).astype(np.float32)


def crickets(dur, vel=0.25, seed=13):
    n = secs(dur)
    out = np.zeros(n, np.float32)
    r = np.random.default_rng(seed)
    t = 0.0
    while t < dur - 0.4:
        ln = r.uniform(0.16, 0.34)
        f0 = r.uniform(4200, 5200)
        m = secs(ln)
        tt_ = tt(m)
        chirp = np.sin(2 * np.pi * f0 * tt_) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 42 * tt_)))
        chirp *= env(m, 0.01, 0.03, 0.6, 0.05)
        i = secs(t)
        out[i:i + m] += chirp[:len(out[i:i + m])] * r.uniform(0.4, 1.0)
        t += r.uniform(0.5, 1.4)
    return (bp(out, 3000, 7000) * vel * 0.25).astype(np.float32)


def shimmer(dur=1.6, vel=0.4, seed=14):
    n = secs(dur)
    out = np.zeros(n, np.float32)
    for k, fr in enumerate([1046, 1318, 1568, 2093, 2637]):
        s = np.sin(2 * np.pi * fr * tt(n)) * expdec(n, 0.35 + 0.1 * k)
        s *= env(n, 0.05 + 0.05 * k, 0.1, 0.5, dur * 0.4)
        out += s * (0.5 / (k + 1))
    return (out * vel * 0.3).astype(np.float32)


def glue_dab(vel=0.4, seed=15):
    n = secs(0.22)
    s = bp(noise(n, seed), 300, 1800) * np.exp(-np.arange(n) / (SR * 0.05))
    s *= (0.5 + 0.5 * np.sin(2 * np.pi * 26 * tt(n)))
    return (s * vel * 0.6).astype(np.float32)


def tape(vel=0.5, seed=16):
    n = secs(0.4)
    s = hp(noise(n, seed), 2200) * (np.abs(np.sin(2 * np.pi * 14 * tt(n))) ** 2)
    s *= np.exp(-np.arange(n) / (SR * 0.18))
    return (s * vel * 0.45).astype(np.float32)


def laugh(dur=0.85, vel=0.35, seed=17):
    """A small child's laugh, built from three soft voiced 'ha' bursts."""
    n = secs(dur)
    out = np.zeros(n, np.float32)
    for i, (t0, f0) in enumerate([(0.0, 330), (0.24, 380), (0.47, 350)]):
        m = secs(0.20)
        tt_ = tt(m)
        src = (np.sin(2 * np.pi * f0 * tt_) + 0.4 * np.sin(4 * np.pi * f0 * tt_))
        src *= 1 + 0.03 * np.sin(2 * np.pi * 30 * tt_)
        form = bp(noise(m, seed + i), 700, 2600) * 0.35
        s = (src * 0.5 + form) * env(m, 0.02, 0.05, 0.5, 0.09)
        j = secs(t0)
        out[j:j + m] += s[:len(out[j:j + m])]
    return (out * vel * 0.35).astype(np.float32)


# --------------------------------------------------------------- the score
def score():
    n = secs(DUR)
    mus = np.zeros((n, 2), np.float32)

    # tanpura: C2 G2 C3 C3, slow cycle, from dusk to the end, softest at the start
    tan = np.zeros((n, 2), np.float32)
    cycle = [("C2", 0.0), ("G2", 1.35), ("C3", 2.7), ("C3", 4.05)]
    t = 19.0
    while t < DUR - 1.0:
        for nm, off in cycle:
            if t + off < DUR:
                pl = tanpura_pluck(f(nm), 6.0, 0.42 + 0.05 * np.sin(t))
                place(tan, pl, t + off, 0.5, pan=-0.25 if nm == "C2" else 0.2)
        t += 5.4
    fade = np.ones(n, np.float32)
    fade[:secs(21)] = np.linspace(0, 1, secs(21))
    fade[secs(47.4):secs(52)] *= np.linspace(1, 0.35, secs(52) - secs(47.4))
    fade[secs(52):secs(56)] *= np.linspace(0.35, 0.7, secs(56) - secs(52))
    fade[secs(93):] *= np.linspace(1, 0, n - secs(93))
    mus += tan * fade[:, None]

    def M(inst, nm, t0, dur, vel=0.5, pan=0.0, **kw):
        s = inst(f(nm), dur, **kw) if inst in (bansuri, santoor) else inst(f(nm), vel=vel)
        place(mus, s, t0, vel if inst not in (bansuri, santoor) else 1.0, pan)

    # ---- Scene 1: one held bansuri note, breath
    place(mus, bansuri(f("G4"), 6.5, 0.55, 0.7), 0.35, 1.0, 0.0)

    # ---- Scene 2: phrase A (flute over gentle santoor)
    mel = [("E4", 8.6, 0.8), ("G4", 9.5, 0.7), ("A4", 10.3, 1.2),
           ("G4", 12.1, 0.7), ("E4", 12.9, 0.7), ("D4", 13.7, 1.6),
           ("E4", 15.8, 0.7), ("G4", 16.6, 0.7), ("A4", 17.4, 0.7),
           ("C5", 18.2, 1.9)]
    for nm, t0, du in mel:
        place(mus, bansuri(f(nm), du * 1.5, 0.5, 0.5), t0, 0.85, -0.12)
    arp = ["C4", "E4", "G4", "A4", "G4", "E4"]
    for i in range(14):
        nm = arp[i % len(arp)]
        place(mus, santoor(f(nm), 2.4, 0.30), 8.9 + i * 0.85, 0.55, 0.3)

    # ---- Scene 3: sparse, longing
    for nm, t0, du in [("C5", 23.4, 2.4), ("A4", 26.2, 1.6), ("G4", 27.6, 1.6),
                       ("E4", 29.2, 2.6), ("D4", 32.0, 2.2)]:
        place(mus, bansuri(f(nm), du, 0.40, 0.85), t0, 0.75, 0.1)
    for i in range(6):
        place(mus, santoor(f(["C3", "G3", "E4", "D4"][i % 4]), 3.0, 0.22), 22.8 + i * 1.9, 0.5, -0.3)

    # ---- Scene 4: tabla builds, then cuts on the splash
    t = 34.2
    beat = 0.72
    k = 0
    while t < 47.4:
        p = (t - 34.2) / 13.2
        b = beat * (1 - 0.55 * p)
        if k % 4 == 0:
            place(mus, tabla_bayan(92, 0.5, 0.6), t, 0.75, -0.2)
        elif k % 4 == 2:
            place(mus, tabla_dayan(300, 0.3, 0.55), t, 0.6, 0.25)
        if p > 0.45 and k % 2 == 1:
            place(mus, tabla_dayan(420, 0.18, 0.4), t, 0.45, 0.3)
        if p > 0.75:
            place(mus, tabla_dayan(360, 0.14, 0.35), t + b * 0.5, 0.4, 0.1)
        t += b
        k += 1
    # storm drone
    nn = secs(14.0)
    dr = (np.sin(2 * np.pi * f("C2") * tt(nn)) * 0.5 +
          np.sin(2 * np.pi * f("G2") * tt(nn)) * 0.3 +
          lp(noise(nn, 21), 120) * 0.5)
    dr *= env(nn, 3.0, 2.0, 0.7, 3.0)
    place(mus, dr.astype(np.float32), 34.0, 0.5, 0.0)

    # ---- Scene 5: santoor, slow and warm (the repair)
    rep = [("G4", 57.9, 1.0), ("E4", 58.9, 1.0), ("D4", 59.9, 1.2), ("C4", 61.2, 1.6),
           ("E4", 63.0, 1.0), ("G4", 64.0, 1.0), ("A4", 65.0, 1.4), ("G4", 66.6, 1.0),
           ("E4", 67.6, 2.4)]
    for nm, t0, du in rep:
        place(mus, santoor(f(nm), 3.0, 0.42), t0, 0.9, -0.15)
        place(mus, santoor(f(nm) * 2, 2.0, 0.16), t0 + 0.02, 0.5, 0.25)
    place(mus, bansuri(f("C5"), 4.0, 0.45, 0.6), 68.4, 0.8, 0.0)

    # ---- Scene 6: the theme comes back full
    theme = [("G4", 70.4, 0.6), ("A4", 71.0, 0.6), ("B4", 71.6, 0.9), ("C5", 72.5, 1.4),
             ("B4", 74.0, 0.6), ("A4", 74.6, 0.6), ("G4", 75.2, 1.6),
             ("C5", 77.0, 0.6), ("D5", 77.6, 0.6), ("E5", 78.2, 1.0), ("D5", 79.2, 0.7),
             ("C5", 79.9, 0.7), ("B4", 80.6, 0.9), ("A4", 81.5, 1.8),
             ("G4", 83.6, 0.7), ("A4", 84.3, 0.7), ("C5", 85.0, 2.6)]
    for nm, t0, du in theme:
        place(mus, bansuri(f(nm), du * 1.35, 0.55, 0.45), t0, 0.95, -0.1)
    arp2 = ["C3", "G3", "E4", "G4", "A4", "G4", "E4", "C3"]
    for i in range(22):
        place(mus, santoor(f(arp2[i % len(arp2)]), 2.2, 0.26), 70.4 + i * 0.75, 0.5, 0.35)
    t = 70.6
    while t < 86.5:
        place(mus, tabla_dayan(300, 0.3, 0.35), t, 0.4, 0.2)
        if int((t - 70.6) / 0.9) % 2 == 0:
            place(mus, tabla_bayan(95, 0.5, 0.35), t, 0.4, -0.2)
        t += 0.9

    # ---- Scene 7: thinning out to one note
    for nm, t0, du in [("A4", 87.2, 1.2), ("G4", 88.4, 1.4), ("E4", 89.9, 2.6)]:
        place(mus, bansuri(f(nm), du, 0.45, 0.55), t0, 0.85, 0.05)
    place(mus, santoor(f("C3"), 4.0, 0.3), 90.6, 0.6, -0.2)
    place(mus, santoor(f("G3"), 4.0, 0.22), 92.0, 0.5, 0.2)
    place(mus, bansuri(f("C4"), 5.0, 0.40, 0.7), 91.0, 0.7, 0.0)
    return mus


# --------------------------------------------------------------- build stems
def to_wav(path, buf, peak=0.30):
    b = np.asarray(buf, np.float32)
    if b.ndim == 1:
        b = np.stack([b, b], 1)
    m = float(np.max(np.abs(b))) or 1.0
    b = b / m * peak
    data = np.clip(b, -1, 1)
    pcm = (data * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    if isinstance(w, wave.Wave_write):
        pass
    # report
    import subprocess
    print(f"{os.path.basename(path):16s} peak {20*np.log10(max(1e-9,np.max(np.abs(data)))):.1f} dBFS  rms {20*np.log10(max(1e-9,np.sqrt(np.mean(data**2)))):.1f} dBFS")


def stem(dur):
    return np.zeros((secs(dur), 2), np.float32)


def main():
    mus = score()
    # gentle master: soft-knee limiter + fade
    mus = np.tanh(mus * 1.15) * 0.82
    mus[:secs(0.2)] *= np.linspace(0, 1, secs(0.2))[:, None]
    mus[-secs(1.2):] *= np.linspace(1, 0, secs(1.2))[:, None]
    to_wav(os.path.join(OUT, "music.wav"), mus, 0.42)

    # ---------------- S1 title (0-8)
    s = stem(8.0)
    for t0 in (0.12, 0.40):
        place(s, snip(0.65, seed=40 + int(t0 * 10)), t0, 1.0, -0.1)
    place(s, paper_flap(0.9, 0.5, 41, 300, 1800), 0.55, 1.0, 0.0)  # sheet slides down
    place(s, paper_rustle(0.55, 0.45, 1.1, 42), 1.25, 1.0, 0.0)
    for i, t0 in enumerate((1.76, 2.16, 2.56, 2.96)):
        place(s, card_tap(0.16, 0.55, 220 + i * 30, 43 + i), t0, 1.0, -0.3 + i * 0.2)
        place(s, paper_rustle(0.16, 0.25, 1.3, 47 + i), t0, 1.0, 0.2)
    for i in range(27):  # 27 letters landing
        t0 = 3.02 + i * 0.048
        place(s, card_tap(0.10, 0.30, 300 + (i % 7) * 40, 50 + i), t0, 1.0, -0.5 + (i % 9) / 9)
    place(s, paper_rustle(0.4, 0.3, 1.0, 70), 4.3, 0.8, 0.0)
    place(s, whoosh(1.5, 0.75, 240, 1400, False, 71), 5.55, 1.0, 0.1)
    for i in range(9):
        place(s, paper_flap(0.22, 0.4, 72 + i, 500, 3600), 5.7 + i * 0.13, 0.9, -0.6 + i * 0.15)
    place(s, paper_rustle(0.9, 0.35, 1.2, 80), 6.6, 0.8, 0.3)
    to_wav(os.path.join(OUT, "sfx1.wav"), s, 0.30)

    # ---------------- S2 rooftop (8-22)
    s = stem(14.0)
    wnd = bp(noise(secs(14.0), 90), 300, 2400) * 0.5
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * 0.17 * tt(secs(14.0)))
    s[:, 0] += wnd * mod * 0.5
    s[:, 1] += np.roll(wnd, 900) * mod * 0.5
    for i, t0 in enumerate((10.85, 11.12, 11.39, 11.66, 11.93)):
        place(s, card_tap(0.14, 0.5, 160, 100 + i), t0, 1.0, -0.4 + i * 0.2)
        place(s, paper_rustle(0.14, 0.2, 1.1, 110 + i), t0, 1.0, 0.0)
    place(s, paper_flap(0.5, 0.7, 120, 300, 3000), 12.05, 1.0, 0.1)
    place(s, whoosh(0.5, 0.4, 400, 1800, True, 121), 12.05, 1.0, 0.2)
    for i, t0 in enumerate((12.45, 12.95, 13.55, 14.15, 15.25, 16.05, 16.95, 17.6)):
        place(s, paper_flap(0.2, 0.42, 130 + i, 420, 3200), t0, 1.0, -0.3 + 0.08 * i)
    place(s, bell(2.4, 0.30, 1560, 140), 12.62, 1.0, 0.55)  # bicycle bell, far
    # kids laughing far away
    for i, t0 in enumerate((11.3, 12.1, 13.9)):
        place(s, laugh(0.7, 0.16, 150 + i), t0, 1.0, -0.55)
    place(s, paper_flap(0.35, 0.3, 160, 300, 1600), 18.05, 1.0, 0.0)
    to_wav(os.path.join(OUT, "sfx2.wav"), s, 0.30)

    # ---------------- S3 the wish (22-34)
    s = stem(12.0)
    s += crickets(12.0, 0.40, 200)[:, None]
    for i, t0 in enumerate((1.2, 1.6, 2.0, 2.4, 2.8, 3.2)):
        place(s, shimmer(0.7, 0.18, 210 + i), t0, 1.0, -0.5 + i * 0.2)
    for t0 in (4.5, 5.5, 6.5):
        place(s, creak(0.55, 0.40, 220 + int(t0)), t0, 1.0, -0.2)
        place(s, twang(0.5, 0.18, 620, 230 + int(t0)), t0 + 0.02, 1.0, 0.2)
    place(s, shimmer(1.6, 0.35, 240), 7.0, 1.0, 0.0)  # bubble rising
    place(s, whoosh(0.9, 0.25, 500, 2200, True, 241), 7.0, 1.0, 0.0)
    place(s, card_tap(0.18, 0.5, 400, 242), 9.7, 1.0, 0.0)  # pop
    place(s, paper_rustle(0.3, 0.3, 1.2, 243), 9.72, 1.0, 0.0)
    place(s, bell(3.2, 0.26, 520, 244), 11.0, 1.0, 0.5)
    to_wav(os.path.join(OUT, "sfx3.wav"), s, 0.30)

    # ---------------- S4 the storm (34-52)
    s = stem(18.0)
    th = thunder(6.0, 0.45, 300)
    th2 = thunder(6.0, 0.40, 301)
    s[:secs(6.0), 0] += th * 1.0
    s[:secs(6.0), 1] += th2 * 1.0
    place(s, whoosh(2.2, 0.6, 200, 900, True, 302), 0.2, 1.0, 0.0)
    for i in range(7):  # garlands whipping
        place(s, paper_flap(0.25, 0.35, 310 + i, 700, 4200), 1.0 + i * 0.42, 1.0, -0.5 + i * 0.15)
    place(s, twang(1.0, 0.75, 900, 320), 3.2, 1.0, 0.0)
    for i, t0 in enumerate((3.35, 3.75, 4.2, 4.7, 5.2, 5.7, 6.1, 6.45)):
        place(s, paper_flap(0.16, 0.55, 330 + i, 600, 5200), t0, 1.0, -0.2 + 0.06 * i)
    place(s, crack(0.6, 0.85, 340), 6.6, 1.0, 0.15)
    place(s, thunder(3.0, 0.75, 341), 6.85, 1.0, -0.1)
    rn = rain(11.0, 0.9, 350, 1.0)
    env_r = env(secs(11.0), 0.6, 1.0, 0.95, 0.3)
    place(s, (rn * env_r)[:secs(11.0)], 7.0, 1.0, 0.0)
    for t0 in (8.8, 9.6):
        place(s, paper_rustle(0.35, 0.6, 0.9, 360 + int(t0)), t0, 1.0, -0.3 if t0 < 9 else 0.3)
        place(s, card_tap(0.12, 0.35, 240, 362), t0 + 0.05, 1.0, 0.0)
    place(s, whoosh(2.4, 0.7, 1400, 300, False, 370), 10.0, 1.0, 0.0)
    place(s, lor := whoosh(1.0, 0.5, 900, 180, False, 371), 12.5, 1.0, 0.0)
    place(s, splash(1.4, 0.8, 380), 13.6, 1.0, 0.0)
    rn2 = rain(4.4, 0.45, 390, 0.6)
    place(s, rn2, 13.8, 1.0, 0.0)
    to_wav(os.path.join(OUT, "sfx4.wav"), s, 0.30)

    # ---------------- S5 the repair (52-70)
    s = stem(18.0)
    rain_ease = rain(6.0, 0.45, 400, 0.5)
    s[:secs(6.0)] += (rain_ease * 0.6)[:, None]
    s[:, 0] += np.zeros(secs(18.0), np.float32)
    for i, t0 in enumerate((2.3, 2.6, 2.9, 3.2, 3.5, 3.85)):
        place(s, card_tap(0.14, 0.45, 150, 410 + i), t0, 1.0, -0.5 + i * 0.18)
        place(s, paper_rustle(0.14, 0.22, 1.2, 420 + i), t0, 1.0, 0.0)
    place(s, paper_rustle(0.7, 0.5, 0.8, 430), 4.2, 1.0, 0.0)
    place(s, paper_rustle(0.4, 0.3, 1.0, 431), 4.5, 1.0, 0.0)
    # interior: rain muffled
    muffled = lp(rain(12.0, 0.35, 440, 0.4), 700)
    place(s, muffled, 5.6, 1.0, 0.0)
    # montage beats, 6 beats from 5.9, 1.85s each
    b = 5.9
    place(s, paper_rustle(0.8, 0.45, 0.9, 450), b + 0.1, 1.0, -0.1)      # dry with dupatta
    place(s, paper_rustle(0.8, 0.35, 1.1, 451), b + 0.55, 1.0, 0.15)
    place(s, snip(0.6, 460), b + 1.95, 1.0, 0.1)                          # newspaper
    place(s, snip(0.6, 461), b + 2.22, 1.0, 0.1)
    place(s, paper_rustle(0.5, 0.4, 1.0, 462), b + 2.6, 1.0, 0.0)
    place(s, paper_rustle(0.45, 0.5, 0.85, 470), b + 3.8, 1.0, 0.0)       # tear drawing
    place(s, glue_dab(0.45, 471), b + 4.15, 1.0, 0.1)
    place(s, snip(0.55, 480), b + 5.65, 1.0, -0.1)                        # snip kurta
    place(s, snip(0.5, 481), b + 5.9, 1.0, -0.1)
    place(s, glue_dab(0.4, 482), b + 6.2, 1.0, 0.0)
    for i in range(3):
        place(s, tape(0.5, 490 + i), b + 7.5 + i * 0.32, 1.0, -0.3 + i * 0.3)
    place(s, tape(0.35, 494), b + 8.4, 0.8, 0.2)
    place(s, paper_rustle(0.4, 0.35, 1.1, 500), b + 9.2, 1.0, 0.0)        # new thread
    place(s, creak(0.3, 0.3, 501), b + 9.35, 1.0, 0.0)
    place(s, paper_rustle(0.3, 0.25, 1.2, 502), b + 9.8, 1.0, 0.0)        # pink bow
    place(s, paper_rustle(0.35, 0.25, 1.0, 510), 16.3, 1.0, 0.0)          # eyes open
    place(s, card_tap(0.2, 0.45, 500, 511), 17.4, 1.0, 0.1)               # nose tap
    to_wav(os.path.join(OUT, "sfx5.wav"), s, 0.30)

    # ---------------- S6 puddles (70-87)
    s = stem(17.0)
    s += crickets(17.0, 0.30, 600)[:, None]
    s[:, 0] += bp(noise(secs(17.0), 610), 200, 1400) * 0.16
    s[:, 1] += bp(noise(secs(17.0), 611), 200, 1400) * 0.16
    for i in range(9):
        place(s, paper_flap(0.2, 0.35, 620 + i, 420, 3000), 3.6 + i * 0.72, 1.0, -0.3 + 0.07 * i)
    for i in range(6):
        place(s, paper_flap(0.16, 0.28, 630 + i, 500, 3400), 12.0 + i * 0.35, 0.9, 0.2)
    place(s, paper_rustle(0.9, 0.35, 1.2, 640), 13.6, 1.0, 0.0)           # tail wagging hard
    place(s, whoosh(1.2, 0.45, 400, 1600, True, 641), 13.9, 1.0, 0.0)     # loop-the-loop
    place(s, shimmer(1.2, 0.22, 642), 13.95, 1.0, 0.2)
    to_wav(os.path.join(OUT, "sfx6.wav"), s, 0.30)

    # ---------------- S7 ending (87-95)
    s = stem(8.0)
    s += crickets(8.0, 0.22, 700)[:, None]
    place(s, shimmer(1.4, 0.30, 710), 2.35, 1.0, 0.35)                    # moon wink
    place(s, laugh(0.9, 0.30, 711), 3.2, 1.0, -0.1)                       # Meera laughs
    place(s, paper_flap(1.0, 0.55, 720, 200, 1400), 5.2, 1.0, 0.0)       # box flap closing
    place(s, card_tap(0.35, 0.55, 110, 721), 6.15, 1.0, 0.0)             # flap lands
    for i in range(14):                                                   # end card letters
        place(s, card_tap(0.09, 0.22, 260 + (i % 5) * 40, 730 + i), 6.35 + i * 0.055, 1.0, -0.4 + i * 0.06)
    place(s, paper_rustle(0.8, 0.30, 1.0, 750), 7.4, 1.0, 0.0)
    to_wav(os.path.join(OUT, "sfx7.wav"), s, 0.30)


if __name__ == "__main__":
    main()
