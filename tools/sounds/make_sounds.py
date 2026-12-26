"""Makes the game sounds from scratch into assets/sounds (numpy + ffmpeg). Usage: python3 tools/sounds/make_sounds.py"""
import os
import subprocess

import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/sounds")


def times(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def tone(freq):
    """The phase of a tone whose pitch follows the array."""
    return 2 * np.pi * np.cumsum(freq) / RATE


def quack_note(seconds, low, high):
    """A buzzing reed through two beak resonances."""
    t = times(seconds)
    x = t / seconds
    phase = tone(low + (high - low) * np.sin(np.pi * np.clip(x * 1.25, 0, 1)) + 9 * np.sin(2 * np.pi * 32 * t))
    out = np.zeros_like(t)
    for k in range(1, 22):
        f = k * (low + high) / 2
        gain = np.exp(-((f - 1150) / 420) ** 2) + 0.7 * np.exp(-((f - 2300) / 600) ** 2) + 0.12 / k
        out += gain * np.sin(k * phase)
    return out * np.minimum(1, x * 14) * np.clip((1 - x) * 4, 0, 1)


def pop():
    t = times(0.11)
    return np.sin(tone(420 + 900 * (t / 0.11) ** 0.6)) * np.exp(-t * 34)


def chime():
    out = np.zeros(int(RATE * 1.1))
    for i, f in enumerate((659.3, 784.0, 987.8, 1318.5)):
        t = times(0.7)
        note = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 6)
        start = int(RATE * i * 0.09)
        out[start:start + len(note)] += note
    return out


def save(name, wave, level=0.8):
    wave = np.asarray(wave) / np.abs(wave).max() * level
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-",
                    "-map_metadata", "-1", "-fflags", "+bitexact", "-c:a", "libvorbis", "-q:a", "5", os.path.join(OUT, name + ".ogg")],
                   input=wave.astype(np.float32).tobytes(), check=True)


save("click", pop())
save("quack", np.concatenate([quack_note(0.13, 300, 400), np.zeros(int(RATE * 0.035)), quack_note(0.24, 270, 430)]))
save("ready", chime(), 0.6)
