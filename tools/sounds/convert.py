"""Turns WAV files from PixelLab (sound effects named wyp_* in the author's library) into game sounds: cuts silence,
evens out loudness, writes assets/sounds/<name>.ogg. Usage: python3 tools/sounds/convert.py <folder with wav files>"""
import os
import subprocess
import sys
import wave

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/sounds")
LOOPS = {"bay": 1.5, "scrub": 0.2, "brush": 0.2, "glide": 1.0, "radio": 0.5, "carousel": 0.5, "underwater": 1.0, "waterfall": 1.0, "chug": 0.2, "band": 0.4, "ukulele": 0.4, "fire": 0.5}  # seconds of cross-fade: these play round and round
QUIET = {"bay": 0.05, "click": 0.10, "coin": 0.12, "glide": 0.10, "radio": 0.10, "carousel": 0.09, "underwater": 0.09, "waterfall": 0.06, "chug": 0.09, "band": 0.10, "ukulele": 0.10, "creak": 0.10, "fire": 0.06}
LOOPS |= {"sea_waves": 1.5, "kart_engine": 0.6, "kart_drift": 0.5, "crowd": 1.5, "floe_dryer": 0.4, "battle_wind": 1.5, "snow_roll": 0.3, "flock_feet": 0.4, "sledge_motor": 0.5}
QUIET |= {"sea_waves": 0.05, "sea_gull": 0.10, "sea_sail": 0.12, "kart_engine": 0.07, "kart_drift": 0.08, "crowd": 0.07, "floe_dryer": 0.10, "floe_crank": 0.12, "battle_wind": 0.05, "snow_roll": 0.10, "snow_step": 0.10, "bush_rustle": 0.12, "flock_feet": 0.07, "sledge_motor": 0.07}

for name in sorted(os.listdir(sys.argv[1])):
    key = os.path.splitext(name)[0]
    with wave.open(os.path.join(sys.argv[1], name)) as f:
        rate = f.getframerate()
        sound = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, f.getnchannels()).mean(axis=1) / 32768
    loud = np.flatnonzero(np.abs(sound) > 0.04 * np.abs(sound).max())
    sound = sound[max(0, loud[0] - rate // 200):loud[-1] + rate // 20]
    if key in LOOPS:
        n = int(LOOPS[key] * rate)
        t = np.linspace(0, 1, n)
        sound = np.concatenate([sound[-n:] * np.sqrt(1 - t) + sound[:n] * np.sqrt(t), sound[n:-n]])
    else:
        n = min(len(sound) // 4, rate // 20)
        sound[-n:] *= np.linspace(1, 0, n)
    windows = [np.sqrt((sound[i:i + rate // 20] ** 2).mean()) for i in range(0, len(sound), rate // 20)]
    sound = sound * QUIET.get(key, 0.2) / max(np.percentile(windows, 90), 1e-4)
    sound = np.tanh(sound * 1.1) / 1.1  # soft limit for the peaks
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "-", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-c:a", "libvorbis", "-q:a", "4", os.path.join(OUT, key + ".ogg")],
                   input=sound.astype(np.float32).tobytes(), check=True)
    print("%s %.2f s" % (key, len(sound) / rate))
