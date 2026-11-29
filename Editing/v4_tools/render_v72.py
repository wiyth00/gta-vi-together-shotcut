"""Render the definitive 4K export matching Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt.

Reads the V1 edit list and overlay timings cleanly from the MLT, composites all 900 frames in
full 3840x2160 from the native 4K source files with zero intermediate re-encoding, and mixes
A1 (-2.5 dB) + A2 at 27.000 s (-1.0 dB) into a BT.709 H.264/AAC MP4.

Usage: python3 Editing/v4_tools/render_v72.py [out.mp4]
"""
import os
import sys
import tempfile
import subprocess
import numpy as np
from PIL import Image

OUT_MP4 = sys.argv[1] if len(sys.argv) > 1 else "Reference/Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mp4"
ROCKSTAR = "Media/Trailer_Source_Rockstar_4K.mp4"
RGP_PNG = "Media/Rockstar_Games_Presents_4K.png"
SLATE_PLATE = "Media/Slate_Clean_Plate_4K.mov"
SLATE_PS5 = "Media/Slate_PS5_Logo_4K.png"
PS_WEBM = "Media/PlayStation_YouTube_4K_Source.webm"
PS_HOLD = "Media/PlayStation_Final_Frame_4K.png"
AUDIO_BED = "Media/Trailer_Audio_Claude_Score_V7_2.wav"
AUDIO_PS = "Media/PlayStation_Sting.wav"

W, H = 3840, 2160
# Exact V1 Rockstar clips matching build_v72.py (source_in_frame, length)
ROCKSTAR_CLIPS = [
    ("clip0", 92, 59),     # TL   0.. 58
    ("clip1", 791, 44),    # TL  59..102
    ("clip2", 1094, 46),   # TL 103..148
    ("clip3", 2012, 44),   # TL 149..192
    ("clip4", 1409, 29),   # TL 193..221
    ("clip14", 2183, 30),  # TL 222..251
    ("clip5", 1467, 41),   # TL 252..292
    ("clip6", 1669, 43),   # TL 293..335
    ("clip9", 1052, 42),   # TL 336..377
    ("clip10", 1589, 29),  # TL 378..406
    ("clip11", 1140, 28),  # TL 407..434
    ("clip12", 2132, 26),  # TL 435..460
    ("clip13", 2162, 15),  # TL 461..475
    ("clip7", 1797, 29),   # TL 476..504
    ("clip15", 2056, 42),  # TL 505..546
    ("clip16", 2098, 28),  # TL 547..574
    ("clip17", 2224, 72),  # TL 575..646
    ("clip18", 2296, 30),  # TL 647..676
    ("clip18b", 2378, 43), # TL 677..719
    ("clip19", 2421, 90),  # TL 720..809
]


def grab_rgb_frames(path, start_frame, count, scale_fill=False):
    end_frame = start_frame + count - 1
    vf = [f"select='between(round(t*30)\\,{start_frame}\\,{end_frame})'"]
    if scale_fill:
        # Matches MLT affine -240 -135 4320 2430 1 (112.5% fill removing 120 px letterbox bars)
        vf.append("scale=4320:2430:in_color_matrix=bt709:flags=lanczos,crop=3840:2160:240:135")
    else:
        vf.append("scale=in_color_matrix=bt709:flags=lanczos")
    ss = max(0.0, (start_frame - 15) / 30.0)
    cmd = [
        "ffmpeg", "-loglevel", "error", "-copyts", "-ss", f"{ss:.3f}", "-i", path,
        "-vf", ",".join(vf), "-vsync", "0", "-frames:v", str(count),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(count, H, W, 3).copy()
    return arr


def alpha_over_roi(dst_rgb, src_rgb, alpha_f32, x0=0, y0=0):
    """In-place Porter-Duff over composite on ROI [y0:y0+h, x0:x0+w]."""
    h, w = src_rgb.shape[:2]
    roi = dst_rgb[y0:y0 + h, x0:x0 + w].astype(np.float32)
    a = alpha_f32[:, :, None]
    out = roi * (1.0 - a) + src_rgb.astype(np.float32) * a
    dst_rgb[y0:y0 + h, x0:x0 + w] = np.clip(np.round(out), 0, 255).astype(np.uint8)


def main():
    # 1. Pre-load lightweight overlays
    rgp = np.array(Image.open(RGP_PNG).convert("RGBA"))
    rgp_rgb = rgp[:, :, :3]
    rgp_a = rgp[:, :, 3].astype(np.float32) / 255.0

    ps5_full = np.array(Image.open(SLATE_PS5).convert("RGBA"))
    # Crop tight bounding box of PS5 logo for fast compositing
    ps5_x0, ps5_y0, ps5_w, ps5_h = 1720, 1680, 400, 110
    ps5_rgb = ps5_full[ps5_y0:ps5_y0 + ps5_h, ps5_x0:ps5_x0 + ps5_w, :3]
    ps5_a = ps5_full[ps5_y0:ps5_y0 + ps5_h, ps5_x0:ps5_x0 + ps5_w, 3].astype(np.float32) / 255.0

    raw_plate = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", SLATE_PLATE, "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
        capture_output=True, check=True,
    ).stdout
    plates = np.frombuffer(raw_plate, np.uint8).reshape(79, 200, 1240, 4)

    # Settled logo tail for the 8-frame dissolve (src 2326..2333 on TL 677..684)
    logo_tail = grab_rgb_frames(ROCKSTAR, 2326, 8)

    # Final PlayStation logo hold (112.5% fill matching MLT affine -240 -135 4320 2430 1)
    hold_im = Image.open(PS_HOLD).convert("RGB").resize((4320, 2430), Image.Resampling.LANCZOS)
    hold_arr = np.array(hold_im.crop((240, 135, 240 + W, 135 + H)))

    # 2. Mix audio exactly matching MLT (A1 -2.5 dB + A2 at 27.000 s -1.0 dB) into temporary wav via pipe/file
    SR = 48000
    raw_bed = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", AUDIO_BED, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
        capture_output=True, check=True,
    ).stdout
    raw_ps = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", AUDIO_PS, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
        capture_output=True, check=True,
    ).stdout
    bed = np.frombuffer(raw_bed, np.float32).reshape(-1, 2).astype(np.float64)
    ps_a_arr = np.frombuffer(raw_ps, np.float32).reshape(-1, 2).astype(np.float64)
    mix30 = np.zeros((30 * SR, 2), dtype=np.float64)
    mix30[:len(bed)] += bed * 10 ** (-2.5 / 20.0)
    mix30[27 * SR:27 * SR + len(ps_a_arr)] += ps_a_arr * 10 ** (-1.0 / 20.0)
    fd, tmp_wav = tempfile.mkstemp(prefix="gta_v72_mix30_", suffix=".wav")
    os.close(fd)
    try:
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
             "-c:a", "pcm_f32le", tmp_wav],
            input=mix30.astype(np.float32).tobytes(), check=True,
        )

        # 3. Stream all 900 composited 4K RGB frames directly into H.264/AAC MP4 encoder (explicit BT.709 matrix & VUI tags)
        enc = subprocess.Popen(
            [
                "ffmpeg", "-loglevel", "error", "-y",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                "-i", tmp_wav,
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-profile:v", "high", "-crf", "17", "-preset", "medium",
                "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
                "-movflags", "+faststart",
                "-metadata", "title=Grand Theft Auto VI Launch Trailer (Claude's Version)",
                "-metadata", "comment=Definitive edition (V7.2). 3840x2160, 30 fps, 30 s.",
                OUT_MP4,
            ],
            stdin=subprocess.PIPE,
        )

        tl_frame = 0
        # 3a. Rockstar main edit (TL 0..809)
        for name, sin, ln in ROCKSTAR_CLIPS:
            print(f"Rendering {name:8s} TL {tl_frame:3d}..{tl_frame + ln - 1:3d} (src {sin}..{sin + ln - 1})", flush=True)
            clip_frames = grab_rgb_frames(ROCKSTAR, sin, ln)
            for k in range(ln):
                fr = clip_frames[k]
                f = tl_frame

                # V2: Rockstar Games Presents overlay on TL 0..58 (fade in f4..f12, fade out f45..f55)
                if f <= 58:
                    if f < 4:
                        a_rgp = 0.0
                    elif f <= 12:
                        a_rgp = (f - 4) / 8.0
                    elif f < 45:
                        a_rgp = 1.0
                    elif f <= 55:
                        a_rgp = (55 - f) / 10.0
                    else:
                        a_rgp = 0.0
                    if a_rgp > 0.0:
                        alpha_over_roi(fr, rgp_rgb, rgp_a * a_rgp, 0, 0)

                # V5: Zero-ghost settled logo dissolve on TL 677..684
                if 677 <= f <= 684:
                    a_ld = (684 - f) / 7.0
                    if a_ld > 0.0:
                        blend = fr.astype(np.float32) * (1.0 - a_ld) + logo_tail[f - 677].astype(np.float32) * a_ld
                        fr = np.clip(np.round(blend), 0, 255).astype(np.uint8)

                # V3 + V4: Motion-tracked clean plate + pure RGBA PS5 logo on TL 731..809
                if 731 <= f <= 809:
                    p_rgba = plates[f - 731]
                    alpha_over_roi(fr, p_rgba[:, :, :3], p_rgba[:, :, 3].astype(np.float32) / 255.0, 1300, 1640)
                    a_ps5 = float(np.clip((f - 735) / 10.0, 0.0, 1.0))
                    if a_ps5 > 0.0:
                        alpha_over_roi(fr, ps5_rgb, ps5_a * a_ps5, ps5_x0, ps5_y0)

                enc.stdin.write(fr.tobytes())
                tl_frame += 1

        # 3b. PlayStation bumper (TL 810..869, source 2640..2699 = 88.000..90.000 s, 112.5% fill)
        print("Rendering clip20   TL 810..869 (PlayStation 4K 112.5% fill)", flush=True)
        ps_frames = grab_rgb_frames(PS_WEBM, 2640, 60, scale_fill=True)
        for k in range(60):
            enc.stdin.write(ps_frames[k].tobytes())
            tl_frame += 1

        # 3c. PlayStation final hold (TL 870..899, 30 frames)
        print("Rendering logo_hold TL 870..899 (30 frames)", flush=True)
        hold_bytes = hold_arr.tobytes()
        for _ in range(30):
            enc.stdin.write(hold_bytes)
            tl_frame += 1

        assert tl_frame == 900, tl_frame
        enc.stdin.close()
        enc.wait()
        assert enc.returncode == 0
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)
    print(f"Done! Wrote {OUT_MP4} ({os.path.getsize(OUT_MP4) / 1e6:.1f} MB, 900 frames)")


if __name__ == "__main__":
    main()
