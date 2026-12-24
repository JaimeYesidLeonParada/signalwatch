import soundfile as sf
RATE, FRAME, HOP, BANDS = 16000, 640, 320, 32
def load(path):
    x, rate = sf.read(str(path), dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if rate != RATE:                      # promedio por area, como prepare_dataset.py
        cum = np.concatenate([[0.0], np.cumsum(x, dtype="float64")])
        edges = np.arange(int(len(x) * RATE / rate) + 1) * (rate / RATE)
        vals = np.interp(edges, np.arange(len(cum)), cum)
        x = (np.diff(vals) / (rate / RATE)).astype("float32")
    return x


def mel_bank():
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    imel = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = imel(np.linspace(mel(100), mel(7800), BANDS + 2))
    freqs = np.fft.rfftfreq(1024, 1 / RATE)
    bank = np.zeros((BANDS, len(freqs)), dtype="float32")
    for i in range(BANDS):
        lo, c, hi = pts[i:i + 3]
        bank[i] = np.clip(np.minimum((freqs - lo) / (c - lo), (hi - freqs) / (hi - c)), 0, None)
    return bank


BANK, WINDOW = mel_bank(), np.hanning(FRAME).astype("float32")


def features(x):
    if len(x) < FRAME:
        return np.zeros((0, BANDS), dtype="float32")
    frames = np.lib.stride_tricks.sliding_window_view(x, FRAME)[::HOP]
    out = []
    for i in range(0, len(frames), 5000):
        p = np.abs(np.fft.rfft(frames[i:i + 5000] * WINDOW, 1024)) ** 2
        out.append(np.log(p.astype("float32") @ BANK.T + 1e-6))
    return np.concatenate(out)


def wave_ncc(q, hay):
    q = q - q.mean()
    n = len(hay) - len(q) + 1
    if n <= 0:
        return 0.0
    size = 1 << int(np.ceil(np.log2(len(hay) + len(q))))
    cc = np.fft.irfft(np.fft.rfft(hay, size) * np.conj(np.fft.rfft(q, size)), size)[:n]
    c1 = np.concatenate([[0.0], np.cumsum(hay, dtype="float64")])
    c2 = np.concatenate([[0.0], np.cumsum(hay.astype("float64") ** 2)])
    L = len(q)
    energy = np.clip((c2[L:] - c2[:-L]) - (c1[L:] - c1[:-L]) ** 2 / L, 1e-12, None)
    return float(np.max(np.abs(cc) / (np.sqrt(energy) * np.linalg.norm(q) + 1e-12)))


