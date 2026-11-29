"""Build motion-tracked slate clean plate and pure RGBA centered PS5 logo.

Replaces the old static +140 px offset rectangle in Media/Slate_Clean_Plate_4K.mov with:
  1. A tight, feathered glyph mask covering only the static PS5 + Xbox Series X|S logos
     (leaving ~90% of the moving Vice City night beach background untouched).
  2. Frame-to-frame affine camera tracking warping the unoccluded pre-slate frame
     (source frame 2436) forward across source frames 2432..2510 (79 frames), with
     alpha = 0 before source frame 2435 so there is zero background pop.
  3. Media/Slate_PS5_Logo_4K.png: pure anti-aliased white RGBA PS5 logo extracted by
     subtracting the tracked clean background across frames 2447..2500 and centred at
     x = 1722, y = 1682 (+362 px right of the original), eliminating Lighten-blend
     background box bleed.

Usage: python3 Editing/v4_tools/build_slate_assets.py
"""
import subprocess
import numpy as np
import cv2
from PIL import Image

SRC = "Media/Trailer_Source_Rockstar_4K.mp4"
OUT_PLATE = "Media/Slate_Clean_Plate_4K.mov"
OUT_PS5 = "Media/Slate_PS5_Logo_4K.png"

X0, Y0, RW, RH = 1000, 1440, 1900, 540
PX, PY, PW, PH = 1300 - X0, 1640 - Y0, 1240, 200  # plate sits at (1300, 1640, 1240x200)


def est_step_affine(im_a, im_b):
    ga = cv2.cvtColor(im_a, cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor(im_b, cv2.COLOR_RGB2GRAY)
    mask = np.zeros_like(ga)
    mask[10:205, 50:RW - 50] = 255
    pts = cv2.goodFeaturesToTrack(ga, maxCorners=600, qualityLevel=0.01, minDistance=12, mask=mask)
    pts2, st, _ = cv2.calcOpticalFlowPyrLK(ga, gb, pts, None, winSize=(21, 21), maxLevel=3)
    M, _ = cv2.estimateAffine2D(pts[st[:, 0] == 1], pts2[st[:, 0] == 1], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    H = np.eye(3, dtype=np.float64)
    H[:2, :] = M
    return H


def main():
    # Source frames 2431..2510 (80 frames: idx 0 = 2431, idx 1 = 2432 .. idx 79 = 2510)
    raw = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-copyts", "-ss", "80.5", "-i", SRC,
         "-vf", f"select='between(round(t*30)\\,2431\\,2510)',crop={RW}:{RH}:{X0}:{Y0},scale=in_color_matrix=bt709:flags=lanczos",
         "-vsync", "0", "-frames:v", "80",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True,
    ).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(80, RH, RW, 3)

    # 1. Track camera motion relative to last 100% unoccluded frame (idx 5 = src 2436)
    ref_idx = 5
    ref_frame = frames[ref_idx]
    H_from_ref = [np.eye(3, dtype=np.float64) for _ in range(80)]
    for i in range(ref_idx + 1, 80):
        H_from_ref[i] = est_step_affine(frames[i - 1], frames[i]) @ H_from_ref[i - 1]
    for i in range(ref_idx - 1, -1, -1):
        H_from_ref[i] = est_step_affine(frames[i + 1], frames[i]) @ H_from_ref[i + 1]

    # 2. Exact static white glyph mask for PS5 + Xbox Series X|S (strictly above CAPTURED ON PS5)
    plate_stack = frames[16:, PY:PY + PH, PX:PX + PW]
    tmin = np.percentile(plate_stack, 5, axis=0).min(axis=2)
    row_mask = np.zeros((PH, PW), dtype=np.uint8)
    row_mask[25:156, 30:1210] = 1
    glyph_raw = ((tmin > 110) & (row_mask > 0)).astype(np.uint8) * 255

    mask_dil = cv2.dilate(glyph_raw, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    mask_closed = cv2.morphologyEx(mask_dil, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    alpha_base = cv2.GaussianBlur(mask_closed.astype(np.float32) / 255.0, (0, 0), sigmaX=4.5)
    alpha_base = np.clip(alpha_base * 1.15, 0.0, 1.0)
    alpha_base[:4, :] = 0
    alpha_base[-4:, :] = 0
    alpha_base[:, :4] = 0
    alpha_base[:, -4:] = 0

    # Clean ambient-matching ring around glyphs (excluding CAPTURED ON PS5 below y=156)
    ring = (cv2.dilate(mask_closed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) - mask_closed) > 0
    ring[156:, :] = False

    # 3. Write 79-frame RGBA Slate_Clean_Plate_4K.mov (src 2432..2510)
    proc = subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{PW}x{PH}", "-r", "30", "-i", "-",
         "-c:v", "png", "-pix_fmt", "rgba", OUT_PLATE],
        stdin=subprocess.PIPE,
    )
    for idx in range(1, 80):
        fnum = 2431 + idx
        warped = cv2.warpAffine(ref_frame, H_from_ref[idx][:2, :], (RW, RH), flags=cv2.INTER_LANCZOS4)
        wp = warped[PY:PY + PH, PX:PX + PW].astype(np.float32)
        ap = frames[idx, PY:PY + PH, PX:PX + PW].astype(np.float32)
        for c in range(3):
            wp[:, :, c] = np.clip(wp[:, :, c] + np.median(ap[:, :, c][ring] - wp[:, :, c][ring]), 0, 255)
        t_alpha = 0.0 if fnum < 2435 else (0.5 if fnum == 2435 else 1.0)
        a_u8 = np.clip(np.round(alpha_base * t_alpha * 255.0), 0, 255).astype(np.uint8)
        proc.stdin.write(np.dstack([wp.astype(np.uint8), a_u8]).tobytes())
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0
    print(f"Wrote {OUT_PLATE} (79 frames, 1240x200 RGBA)")

    # 4. Extract pure anti-aliased white RGBA PS5 logo matte & centre at x = 1360 + 362 = 1722
    cx0, cy0, cw, ch = 1360 - X0, 1682 - Y0, 395, 103
    alphas = []
    for idx in range(16, 70):
        warped = cv2.warpAffine(ref_frame, H_from_ref[idx][:2, :], (RW, RH), flags=cv2.INTER_LANCZOS4)
        B = warped[cy0:cy0 + ch, cx0:cx0 + cw].mean(axis=2).astype(np.float32)
        C = frames[idx, cy0:cy0 + ch, cx0:cx0 + cw].mean(axis=2).astype(np.float32)
        alphas.append(np.clip((C - B) / np.maximum(255.0 - B, 1.0), 0.0, 1.0))
    a_med = np.median(np.stack(alphas, axis=0), axis=0)
    a_clean = np.clip((a_med - 0.035) / (1.0 - 0.035), 0.0, 1.0)
    nb, labels, stats, _ = cv2.connectedComponentsWithStats((a_clean > 0.05).astype(np.uint8))
    keep = np.zeros_like(a_clean, dtype=bool)
    for lb in range(1, nb):
        if stats[lb, cv2.CC_STAT_AREA] >= 25:
            keep |= (labels == lb)
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    a_clean *= keep

    full_rgba = np.zeros((2160, 3840, 4), dtype=np.uint8)
    tx, ty = 1360 + 362, 1682
    full_rgba[ty:ty + ch, tx:tx + cw, :3] = 255
    full_rgba[ty:ty + ch, tx:tx + cw, 3] = np.clip(np.round(a_clean * 255.0), 0, 255).astype(np.uint8)
    Image.fromarray(full_rgba, "RGBA").save(OUT_PS5)
    print(f"Wrote {OUT_PS5} (3840x2160 RGBA)")


if __name__ == "__main__":
    main()
