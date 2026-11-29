"""V7.2 bed: cleaned-up, hype-upgraded score (see Editing/V7_2_NOTES.md).

  0.000-6.433   Quiet intro build under clean dialogue (car tire screech at 2.0-3.0 s surgically
                removed; Jason's "Just gotta get through it" preserved completely).
  6.433-13.567  Half 1 (Chorus 1, song 64.458 s on): "Only love never hesitates / Only trust has
                a price to pay" over the daylight chaos, vault, and rooftop explosion.
 13.567-15.320  Hype break on the neon-club twirl: band drops out into a lush synth wash + reverb
                throw; SZA enters a cappella ("Let's take it —") with a rising sweep.
 15.320-21.567  Half 2 (Verse 2, song = timeline + 111.436 s): full band + punchy drums explode
                on "FAST! Just like a flash, and in a moment we'll be gone like a second chance!"
                Phrase finishes cleanly over the pool jump while the instrumental dives underwater
                on the splash (20.91 s), keeping SZA's final word crystal clear.
 21.567-27.780  Logo hit on the song's strongest instrumental downbeat (song 117.724 s, no vocals)
                with a tight sub-drop; eases cleanly under broadcast-processed announcer VO (tight
                phrase window eliminates all phantom singing bleed and slapback echo); resolves on
                the song's natural BAR 31 breakdown chord into the PlayStation chime at 27.737 s.

Usage: python3 Editing/remix_tools/build_trailer_v72.py <scratch_dir>
  (expects Demucs stems + voice_open.f32, voice_vo.f32, sfx_logo.f32 in <scratch_dir>)
"""
import sys
import subprocess
import numpy as np

sys.path.insert(0, "Editing/remix_tools")
from remix_lib import Mix, BEAT, load_stems, lufs


def main():
    S = sys.argv[1]
    SR = 48000
    N = int(28.0 * SR)
    m = Mix(SR, N)
    G = 0.527
    st = load_stems(S, SR)

    DROP = 6.433   # f193: Supercar drift (BAR 0.1 = song 64.458 s)
    BRK = 13.567   # f407: Neon club twirl (band drops out for hype break)
    SLAM = 15.320  # f461: catches full transient of "FAST!" snare at 15.35 s (song 126.78 s)
    LOGO = 21.567  # f647: GTA VI logo slam

    OFF_A = 64.458 - DROP   # 58.025 s (Chorus 1)
    OFF_B = 133.003 - LOGO  # 111.436 s (Verse 2: "Let's take it fast ... like a second chance!")

    # Align the strongest instrumental downbeat (~117.771 s, BAR 28.1) exactly on LOGO
    _tot = st["drums"] + st["bass"] + st["other"]
    _lo = m.lp(_tot, 120, 2)
    _e = np.abs(_lo).mean(1)
    _c = m.ix(117.771)
    _w = m.ix(0.08)
    _k = np.argmax(np.convolve(_e[_c - _w:_c + _w], np.ones(48) / 48, "same"))
    DB = 117.771 + (_k - _w) / SR
    OFF_C = DB - LOGO
    print(f"OFF_A={OFF_A:.4f}  OFF_B={OFF_B:.4f}  DB={DB:.4f}  OFF_C={OFF_C:.4f}")

    def lay(stem, off, t0, t1, fin=0.015, fout=0.015):
        out = np.zeros((N, 2))
        a = m.ix(max(t0 - fin, 0.0))
        b = m.ix(min(t1 + fout, 28.0))
        sa = m.ix(m.t[a] + off)
        out[a:b] = stem[sa:sa + (b - a)]
        return out * m.window(t0, t1, fin if t0 > 0 else 0.0, fout)[:, None]

    SEAM = 13.951  # BAR 32.1 in OFF_B (song 125.387 s)

    dr = (
        lay(st["drums"], OFF_A, 0.0, BRK, 0.0, 0.025)
        + lay(st["drums"], OFF_B, SLAM, LOGO, 0.005, 0.02)
        + lay(st["drums"], OFF_C, LOGO, 27.25, 0.012, 0.25)
    )
    ba = (
        lay(st["bass"], OFF_A, 0.0, BRK, 0.0, 0.04)
        + lay(st["bass"], OFF_B, SLAM, LOGO, 0.008, 0.02)
        + lay(st["bass"], OFF_C, LOGO, 27.45, 0.012, 0.25)
    )
    ot = (
        lay(st["other"], OFF_A, 0.0, SEAM, 0.0, 0.12)
        + lay(st["other"], OFF_B, SEAM, LOGO, 0.12, 0.025)
        + lay(st["other"], OFF_C, LOGO, 27.80, 0.018, 0.18)
    )
    # Vocals: Act 1 finishes "pay" cleanly; Act 2 finishes "second chance!" cleanly before "You" (21.51 s)
    vo = (
        lay(st["vocals"], OFF_A, DROP, SEAM - 0.02, 0.02, 0.12)
        + lay(st["vocals"], OFF_B, SEAM + 0.15, 21.24, 0.06, 0.14)
    )

    # 1. Quiet intro build (0 .. DROP)
    B0 = 3.55
    ot_intro = m.sweep(ot, "lp", [850, 1500, 3200, 7500, 0], B0, DROP - 0.06)
    ba_intro = m.sweep(ba, "lp", [260, 550, 0], B0, DROP - 0.06)
    w_intro = 1.0 - m.ramp(DROP - 0.02, DROP + 0.01)
    ot = ot_intro * w_intro[:, None] + ot * (1.0 - w_intro)[:, None]
    ba = ba_intro * w_intro[:, None] + ba * (1.0 - w_intro)[:, None]

    duck = 10 ** ((-6.5 * (1.0 - m.ramp(4.4, DROP - 0.05))) / 20.0)
    dr_build = m.sweep(dr, "hp", [3200, 1600, 750, 300], 4.4, DROP - 0.18)
    dr_env_build = m.ramp(4.4, DROP - 0.28) * (1.0 - m.ramp(DROP - 0.18, DROP - 0.12)) * 0.65
    dr = dr_build * dr_env_build[:, None] + dr * m.ramp(DROP - 0.012, DROP + 0.005)[:, None]
    riser1 = m.riser(DROP - 4 * BEAT, DROP - 0.015, level=0.028, seed=2)

    # 2. Half 1 drum punch
    dr *= (10 ** (1.5 * m.window(DROP, BRK, 0.005, 0.04) / 20.0))[:, None]

    # 3. Hype break (13.567 .. 15.320) -> "FAST!" slam
    pay_throw = m.reverb(vo * m.window(BRK - 0.45, BRK + 0.35, 0.08, 0.12)[:, None], decay=2.0, tone=5000) * 0.42
    pay_throw *= m.window(BRK - 0.1, SLAM + 0.2, 0.05, 0.3)[:, None]

    brk_w = m.window(BRK, SLAM - 0.005, 0.08, 0.005)
    ot = ot * (1.0 - brk_w)[:, None] + m.lp(ot, 900, 2) * (brk_w * 0.72)[:, None]

    lets_reverb = m.reverb(vo * m.window(14.30, SLAM + 0.18, 0.05, 0.18)[:, None], decay=2.1, tone=6000) * 0.38
    lets_reverb *= m.window(14.30, SLAM + 0.65, 0.05, 0.35)[:, None]
    riser2 = m.riser(14.15, SLAM - 0.010, level=0.040, seed=11)

    # 4. Half 2 maximum hype energy
    hype_w = m.window(SLAM, LOGO - 0.05, 0.004, 0.04)
    dr *= (10 ** (2.2 * hype_w / 20.0))[:, None]
    ba *= (10 ** (1.2 * hype_w / 20.0))[:, None]
    vo *= (10 ** (1.0 * hype_w / 20.0))[:, None]

    chance_tail = m.reverb(vo * m.window(20.60, 21.25, 0.04, 0.10)[:, None], decay=1.8, tone=5200) * 0.36
    chance_tail *= (1.0 - m.ramp(LOGO - 0.02, LOGO + 0.20))[:, None]

    # Underwater hush applies to the instrumental bed only, leaving "second chance!" clear
    inst = dr + ba + ot
    SPL_ONSET = 75.88 - 54.9667  # 20.913 s (clip17: tl 575 = src 2224 -> offset 54.9667 s)
    uw = m.window(SPL_ONSET + 0.04, LOGO - 0.004, 0.07, 0.004)
    inst = inst * (1.0 - uw)[:, None] + m.lp(inst, 720, 2) * (uw * 10 ** (-2.8 / 20.0))[:, None]

    music = (inst + vo + pay_throw + lets_reverb + chance_tail + riser1 + riser2) * (G * duck)[:, None]

    # Natural pool plunge splash (0.50 s tail, band-shaped to remove Wiener fizz)
    sfx = np.fromfile(f"{S}/sfx_logo.f32", np.float32).reshape(-1, 2).astype(np.float64)
    st0, st1 = 75.84, 76.34
    seg_s = m.lp(m.hp(sfx[m.ix(st0 - 73.5):m.ix(st1 - 73.5)], 75, 2), 4500, 2)
    t_s = np.arange(len(seg_s)) / SR
    env_s = (
        np.minimum(1.0, t_s / 0.015)
        * np.exp(-np.maximum(0.0, t_s - 0.14) / 0.16)
        * np.minimum(1.0, (0.50 - t_s) / 0.06)
    )
    splash = np.zeros((N, 2))
    i0 = m.ix(st0 - 54.9667)
    splash[i0:i0 + len(seg_s)] = seg_s * env_s[:, None] * 0.72

    # Tight cinematic sub-boom on LOGO (21.567 s)
    tau = np.clip(m.t - LOGO, 0.0, None)
    f_sub = 36.0 + 30.0 * np.exp(-tau / 0.10)
    ph = 2.0 * np.pi * np.cumsum(f_sub) / SR
    boom = np.sin(ph) * 0.22 * np.exp(-tau / 0.24) * np.minimum(1.0, tau / 0.004) * (m.t >= LOGO)

    # Warm outro chord bloom resolving cleanly into the PlayStation chime at 27.737 s
    outro_chord = (ot + ba * 0.5) * G * m.window(26.75, 27.35, 0.10, 0.12)[:, None]
    outro_tail = m.reverb(outro_chord, decay=2.2, tone=4000) * 0.45 * (1.0 - m.ramp(27.55, 27.85))[:, None]

    music = music + splash + boom[:, None]
    fade_db = -7.2 * m.ramp(22.75, 23.25) - 3.0 * m.ramp(26.75, 27.20)
    music *= (10 ** (fade_db / 20.0) * (1.0 - m.ramp(27.20, 27.78)))[:, None]
    music += outro_tail * (10 ** (-7.2 / 20.0))

    # 5. Clean isolated dialogue & announcer voiceover
    def soft_gate(v, thresh=-30.0, range_db=14.0):
        e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(2400) / 2400, "same")) + 1e-9
        d = 20.0 * np.log10(e)
        g_db = np.clip((d - thresh) / 6.0, 0.0, 1.0) * range_db - range_db
        return v * (10 ** (g_db / 20.0))[:, None]

    vo_open_raw = m.hp(np.fromfile(f"{S}/voice_open.f32", np.float32).reshape(-1, 2).astype(np.float64), 80, 2)
    vo_open = soft_gate(vo_open_raw, thresh=-32.0, range_db=14.0)
    voice = np.zeros((N, 2))
    a_op = m.ix(62.098 - 61.0)
    voice[:m.ix(6.433)] = vo_open[a_op:a_op + m.ix(6.433)]
    # Keep Lucia (0.95..2.02 s) and Jason (3.06..5.95 s); removes the car tire screech at 2.02..3.05 s
    voice *= np.maximum(m.window(0.95, 2.02, 0.04, 0.035), m.window(3.06, 5.95, 0.03, 0.14))[:, None]
    voice *= 10 ** (1.2 / 20.0)

    vo_end_raw = m.hp(np.fromfile(f"{S}/voice_vo.f32", np.float32).reshape(-1, 2).astype(np.float64), 70, 2)
    seg_vo = vo_end_raw[m.ix(LOGO + 56.395 - 76.5):m.ix(28.0 + 56.395 - 76.5)]
    t_seg = LOGO + np.arange(len(seg_vo)) / SR

    def seg_win(t0, t1, fin=0.03, fout=0.05):
        r1 = 0.5 - 0.5 * np.cos(np.pi * np.clip((t_seg - (t0 - fin)) / max(fin, 1e-6), 0, 1))
        r2 = 0.5 - 0.5 * np.cos(np.pi * np.clip((t_seg - t1) / max(fout, 1e-6), 0, 1))
        return r1 * (1.0 - r2)

    # Tight announcer window kills phantom singing bleed before 23.16 s and after 27.22 s
    w_vo_main = seg_win(23.16, 27.22, 0.04, 0.08)
    gap1 = 1.0 - 0.85 * seg_win(24.53, 24.64, 0.03, 0.03)
    gap2 = 1.0 - 0.85 * seg_win(25.84, 25.95, 0.03, 0.03)
    seg_vo = soft_gate(seg_vo, thresh=-30.0, range_db=10.0) * (w_vo_main * gap1 * gap2)[:, None]

    raw_vo = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-",
         "-af", "highpass=f=75,acompressor=threshold=-22dB:ratio=2.8:attack=6:release=160:makeup=2dB,"
                "lowshelf=f=150:g=2.4,equalizer=f=2800:t=q:w=1.2:g=1.4,highshelf=f=8500:g=-1.5",
         "-f", "f32le", "-"],
        input=seg_vo.astype(np.float32).tobytes(), capture_output=True, check=True,
    ).stdout
    proc_vo = np.frombuffer(raw_vo, np.float32).reshape(-1, 2).astype(np.float64)[:len(seg_vo)]
    act = (t_seg >= 23.2) & (t_seg <= 27.1)
    proc_vo *= np.sqrt((seg_vo[act] ** 2).mean() / ((proc_vo[act] ** 2).mean() + 1e-12)) * 10 ** (2.8 / 20.0)
    proc_vo *= seg_win(23.15, 27.25, 0.03, 0.08)[:, None]
    voice[m.ix(LOGO):m.ix(LOGO) + len(proc_vo)] += proc_vo

    out = music + voice
    lim = 0.89
    k = np.abs(out) > lim
    out[k] = np.sign(out[k]) * (lim + (1.0 - lim) * np.tanh((np.abs(out[k]) - lim) / (1.0 - lim)))
    print(f"V7.2 bed peak: {20 * np.log10(np.abs(out).max()):.2f} dBFS | bed LUFS: {lufs(out, SR):.2f}")

    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-",
         "-c:a", "pcm_f32le", "Media/Trailer_Audio_Claude_Score_V7_2.wav", "-y"],
        input=out.astype(np.float32).tobytes(), check=True,
    )
    print("Wrote Media/Trailer_Audio_Claude_Score_V7_2.wav")


if __name__ == "__main__":
    main()
