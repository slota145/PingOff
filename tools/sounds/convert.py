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
LOOPS |= {"floe_slide_run": 0.6, "slide_heli": 0.5, "slide_ufo": 0.6, "slide_jet_loop": 0.5, "slide_ball_loop": 0.6}
QUIET |= {"slide_heli": 0.08, "slide_jet_loop": 0.09, "slide_ball_loop": 0.11, "slide_ufo": 0.08, "slide_golden": 0.14, "slide_train": 0.15}
QUIET |= {"floe_slide_run": 0.09, "floe_hop": 0.12, "floe_full": 0.12, "floe_coins": 0.12, "floe_ding": 0.12, "floe_combo": 0.14, "floe_combo_big": 0.15}
LOOPS |= {"slide_%s_loop" % k: 0.8 for k in ("lava", "station", "works", "hold", "palace", "sub")}
QUIET |= {"slide_%s_loop" % k: 0.08 for k in ("lava", "station", "works", "hold", "palace", "sub")} | {"slide_inside": 0.15, "slide_fork": 0.13}
LOOPS |= {"slide_rush_loop": 0.8}
QUIET |= {"slide_rush_loop": 0.09, "slide_fuse": 0.13, "slide_popup": 0.13}
LOOPS |= {"site_vacuum": 0.6, "site_turn": 0.5, "site_engine": 0.6, "site_drill": 0.5, "site_pour": 0.5, "site_spray": 0.6}
QUIET |= {"site_vacuum": 0.10, "site_step": 0.12, "site_gulp": 0.15, "site_turn": 0.07, "site_lock": 0.12, "site_reload": 0.13, "site_rev": 0.10, "site_engine": 0.06, "site_drill": 0.10, "site_spray": 0.10, "site_hiss": 0.13, "site_duck": 0.15, "site_pour": 0.09, "site_arm": 0.07, "site_block": 0.15, "site_glass": 0.10, "site_wood": 0.16, "site_scoop": 0.16, "site_tip": 0.14}
QUIET |= {"hugs_tick": 0.12, "hugs_stop": 0.17, "hugs_throw": 0.13, "hugs_chest_shake": 0.13}
LOOPS |= {"sea_storm_loop": 1.5}
QUIET |= {"sea_storm_loop": 0.08, "sea_thunder": 0.14, "sea_surf": 0.11, "sea_rainbow": 0.15}
QUIET |= {"sea_swing": 0.15, "sea_arrr": 0.15, "sea_board": 0.16, "sea_overboard": 0.14}
LOOPS |= {"robot_bike_loop": 1.0, "robot_hover_loop": 1.0, "robot_tank_loop": 1.0, "robot_drill_loop": 0.8, "robot_truck_loop": 1.0, "robot_jet_loop": 1.0, "hero_wind_loop": 1.0, "hero_run_loop": 0.9, "hero_buzz_loop": 0.5, "hero_wave_loop": 0.9, "hero_ice_loop": 0.8, "hero_city_loop": 1.5}
QUIET |= {"robot_bike_loop": 0.09, "robot_hover_loop": 0.09, "robot_tank_loop": 0.10, "robot_drill_loop": 0.10, "robot_truck_loop": 0.10, "robot_hop": 0.12, "robot_jet_loop": 0.10, "robot_call": 0.12, "robot_step": 0.12, "hero_wind_loop": 0.09, "hero_run_loop": 0.09, "hero_flap": 0.15, "hero_boomerang": 0.15, "hero_buzz_loop": 0.09, "hero_wave_loop": 0.09, "hero_bees": 0.13, "hero_jet": 0.13, "hero_meow": 0.13, "hero_hiss": 0.12, "hero_ice_loop": 0.07, "hero_city_loop": 0.06, "hero_ring": 0.13}
LOOPS |= {"hero_breath_loop": 0.8, "hero_hose_loop": 0.8, "hero_charged_loop": 0.25}
QUIET |= {"hero_breath_loop": 0.10, "hero_hose_loop": 0.09, "hero_charged_loop": 0.08, "hero_charge": 0.11, "hero_net": 0.15}
# Blows have to come at once: [seconds of the clip that stay (from, to), how much of the same played so many times faster on top (small speakers have no bass)]
QUIET |= {"foe_mors": 0.17, "foe_baron": 0.17, "foe_queen": 0.13, "foe_tired": 0.12, "foe_deflate": 0.13, "foe_comes": 0.16}
LOOPS |= {"base_loop": 1.5}
QUIET |= {"base_loop": 0.05, "base_slide": 0.13, "base_light": 0.12}
BLOWS = {"hero_mega": [0.085, 1.5, 0.6, 3], "hero_thunder": [0.0, 1.1, 0.4, 3], "foe_hit": [0.0, 0.6, 0.5, 2], "foe_break": [0.0, 1.6, 0.5, 3], "foe_punch": [0.0, 1.2, 0.5, 3], "foe_thoomp": [0.03, 0.8, 0.6, 3], "mech_lock": [0.0, 1.2, 0.7, 3], "mech_step": [0.0, 0.8, 0.5, 4], "mech_fist": [0.0, 1.3, 0.6, 3], "mech_sword": [0.0, 0.9, 0.5, 2], "robot_drill_loop": [0.7, 4.5, 0.0, 2], "robot_cannon": [0.0, 1.1, 0.8, 4], "robot_slash": [0.0, 0.7, 0.4, 2], "robot_bike_jump": [0.0, 1.1, 0.4, 2], "robot_chomp": [0.0, 0.9, 0.6, 3], "robot_cushion": [0.0, 1.0, 0.5, 3], "robot_erupt": [0.0, 1.5, 0.6, 3], "robot_ram": [0.0, 1.0, 0.7, 3], "robot_snort": [0.08, 1.4, 0.4, 3],
         "floe_kick": [0.10, 0.40, 1.3, 5], "floe_splat": [0.055, 0.45, 0.0, 2], "floe_splat_big": [0.095, 0.55, 1.2, 4], "floe_land": [0.09, 0.45, 1.0, 3],
         "floe_hop": [0.10, 0.45, 0.0, 2], "floe_slide_go": [0.36, 1.0, 0.6, 2], "floe_cube": [0.80, 1.58, 0.0, 2],
         "site_crash": [0.0, 1.3, 0.8, 3], "site_block": [0.0, 0.5, 0.6, 3], "site_boom": [0.0, 2.3, 0.7, 4],
         "site_lock": [0.0, 0.2, 0.0, 2], "site_reload": [0.08, 0.65, 0.4, 2], "site_rev": [0.1, 0.8, 0.0, 2],
         "site_fuse": [0.0, 0.9, 0.0, 2], "site_land": [0.0, 1.2, 0.8, 3], "site_domino": [0.0, 0.45, 0.6, 3],
         "site_glass": [0.095, 1.2, 0.0, 2], "site_wood": [0.095, 0.65, 0.5, 2], "site_punch": [0.12, 0.8, 0.5, 3], "site_snowburst": [0.085, 1.0, 0.6, 3], "site_step": [0.04, 0.5, 0.0, 2], "site_gulp": [0.0, 0.55, 0.0, 2], "site_spit": [0.03, 0.45, 0.4, 2],
         "hugs_throw": [0.23, 0.36, 0.0, 2], "hugs_smack": [0.12, 0.32, 0.5, 2], "hugs_crit": [0.09, 0.85, 0.6, 2], "hugs_chest_land": [0.07, 0.9, 0.7, 3], "hugs_tick": [0.15, 0.24, 0.0, 2], "hugs_stop": [0.045, 1.0, 0.4, 2],
         "site_spring": [0.0, 0.95, 0.0, 2], "site_magnet": [0.42, 0.9, 0.5, 3], "site_slam": [0.0, 2.2, 0.7, 4],
         "slide_turbo": [0.045, 1.5, 0.5, 3], "slide_ring": [0.0, 0.75, 0.0, 2],
         "slide_fuse": [0.32, 1.30, 0.0, 2], "slide_swallow": [0.19, 0.95, 0.4, 3], "slide_popup": [0.095, 0.5, 0.0, 2], "slide_sonic": [0.12, 1.9, 0.7, 4],
         "sea_cannon": [0.055, 1.35, 0.8, 4], "sea_smash": [0.045, 1.9, 0.6, 3], "sea_ram": [0.095, 1.7, 0.5, 3], "sea_ice_crack": [0.05, 2.2, 0.6, 3], "sea_clack": [0.0, 0.3, 0.0, 2], "kraken_slap": [0.14, 1.5, 0.6, 3], "kraken_five": [0.095, 0.5, 0.5, 2],
         "floe_bump": [0.145, 0.95, 0.8, 2], "floe_ice_kick": [0.19, 1.15, 0.7, 2]}


def blow(sound, rate, start, end, high, fast):
    sound = sound[int(start * rate):int(end * rate)].copy()
    n = rate // 500
    sound[:n] *= np.linspace(0, 1, n)
    if high > 0.0:
        up = sound[::fast]
        up = np.concatenate([up, np.zeros(len(sound) - len(up))])
        sound = sound / np.abs(sound).max() + high * np.tanh(3.0 * up / np.abs(up).max())
    return sound


for name in sorted(os.listdir(sys.argv[1])):
    key = os.path.splitext(name)[0]
    with wave.open(os.path.join(sys.argv[1], name)) as f:
        rate = f.getframerate()
        sound = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, f.getnchannels()).mean(axis=1) / 32768
    if key in BLOWS:
        sound = blow(sound, rate, *BLOWS[key])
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
