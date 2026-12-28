"""AVUL 0.2 | Short physical sound simulations and a PCM-only sensor front end.
No recordings, musical phrases or assets. No model, classifier or target in feature().
"""
import io
import wave

import numpy as np

FS = 16000
N = 4000
DIM = 20
_T = np.arange(N) / FS
# Hz bins for 250 ms at 16 kHz. Last band ends at Nyquist.
_EDGES = np.array([0, 180, 360, 600, 950, 1500, 2350, 3600, 5250]) // 4
_CENTRE = np.arange(N // 2 + 1) / (N // 2)


def render(kind: int, near: int, seed: int, hard=False):
    """Return a new 16 kHz, mono 250 ms int16 waveform.
    kind 0 = friction, 1 = wood-like impact, 2 = metal-like impact.
    near 0 = far, 1 = close. Parameters are simulation-only assumptions.
    """
    if kind not in (0, 1, 2) or near not in (0, 1):
        raise ValueError("kind 0,1,2 ve near 0,1 olmalı")
    g = np.random.default_rng(seed)
    # Arrival, level and room effects are sampled independently of event class.
    d = g.uniform(.48, .86) if near else g.uniform(1.55, 2.65)
    level = g.uniform(.65, 1.35) if hard else g.uniform(.86, 1.14)
    delay = g.uniform(.008, .075 if hard else .038) + d / 343.
    gain = level * .060 / d
    reflections = [(int(g.uniform(.003, .026) * FS),
                    g.uniform(-.36, .42) if hard else g.uniform(-.13, .20))
                   for _ in range(3 if hard else 2)]
    sigma = g.uniform(.006, .025) if hard else g.uniform(.0008, .003)
    t = np.maximum(_T - delay, 0.)
    jitter = g.uniform(.67, 1.39) if hard else g.uniform(.91, 1.10)
    if kind == 0:
        # Broadband surface contact, short-range correlation and nonperiodic pressure.
        dust = g.standard_normal(N + 2)
        v = .26 * dust[:-2] + .48 * dust[1:-1] + .26 * dust[2:]
        pressure = np.interp(_T, np.linspace(0, .25, 23), g.uniform(.18, 1., 23))
        life = g.uniform(.075, .218) if hard else g.uniform(.145, .2)
        v *= pressure * np.sin(np.pi * np.minimum(1., t / life)) ** 2
    else:
        # A single transient excites 3 inharmonic decaying resonances.
        if kind == 1:
            modes = (386., 823., 1557.)
            duration = g.uniform(.011, .037)
        else:
            modes = (1381., 2899., 4307.)
            duration = g.uniform(.065, .165)
        v = np.zeros(N)
        for k, freq in enumerate(modes):
            f = freq * jitter * g.uniform(.93, 1.07)
            v += (g.uniform(.72, 1.13)/(1+.42*k)) * np.sin(2*np.pi*f*t) * np.exp(-t*(1+.26*k)/duration)
        v += g.standard_normal(N) * g.uniform(.10, .43) * (t>0) * np.exp(-t/.0032)
    v *= gain / max(1e-12, float(np.sqrt(np.mean(v*v))))
    p = v.copy()
    for lag, strength in reflections:
        p[lag:] += strength * v[:-lag]
    # Approximate off-axis microphone rolloff, broadband self-noise, ADC saturation.
    mix = g.uniform(0., .48 if hard else .15)
    p[1:] = p[1:] * (1-mix) + p[:-1] * mix
    p += g.normal(0., sigma, N)
    return np.clip(np.rint(p * 32768), -32768, 32767).astype(np.int16)


def feature(pcm):
    """Return 20 values in [0,1] derived exclusively from a mono int16 frame."""
    x = np.asarray(pcm)
    if x.shape != (N,) or x.dtype != np.dtype('int16'):
        raise ValueError('16 kHz, tek kanal, 4000 adet int16 örneği gerekir')
    a = x.astype(np.float64) / 32768.
    a -= a.mean()
    e = a*a
    power = float(e.sum())
    if power == 0:
        return np.zeros(DIM)
    s = np.abs(np.fft.rfft(a))**2
    s /= s.sum()
    f = np.empty(DIM)
    f[:9] = np.sqrt(np.add.reduceat(s, _EDGES))
    f[9:15] = np.sqrt(np.add.reduceat(e, [0, 667, 1333, 2000, 2667, 3333])/power)
    f[15] = np.sqrt(float(s.max()))
    f[16] = np.count_nonzero((a[:-1]<0) != (a[1:]<0)) / (N-1)
    f[17] = np.dot(s, _CENTRE)
    rms = np.sqrt(power/N)
    f[18] = (20*np.log10(rms) + 60)/60
    f[19] = rms / np.sqrt(e.max())
    return np.clip(f, 0., 1.)


def decode(data: bytes):
    """Read the first 250 ms of uncompressed 16-bit PCM WAV at 16 kHz.
    Reject mismatched sample rates and short inputs. No implicit resampling.
    """
    try:
        with wave.open(io.BytesIO(data), 'rb') as w:
            n = w.getnchannels()
            if n not in (1, 2) or w.getframerate()!=FS or w.getsampwidth()!=2 or w.getcomptype()!='NONE':
                raise ValueError('16 kHz, 16 bit, tek veya çift kanallı sıkıştırılmamış PCM WAV gerekir')
            raw = w.readframes(N)
    except (wave.Error, EOFError) as exc:
        raise ValueError('Geçersiz WAV girişi') from exc
    if len(raw)!=2*N*n:
        raise ValueError('En az 250 ms eksiksiz kayıt gerekir')
    p = np.frombuffer(raw, dtype='<i2')
    if n==1:
        return p.astype(np.int16)
    return np.rint(p.reshape(N,2).mean(axis=1)).astype(np.int16)


def encode(pcm):
    """Save a generated or real frame as a 16-bit PCM WAV byte string."""
    x = np.asarray(pcm)
    if x.shape != (N,) or x.dtype != np.dtype('int16'):
        raise ValueError('Tek kanal, 4000 adet int16 örneği gerekir')
    stream = io.BytesIO()
    with wave.open(stream, 'wb') as w:
        w.setparams((1,2,FS,N,'NONE','NONE'))
        w.writeframes(x.astype('<i2', copy=False).tobytes())
    return stream.getvalue()
