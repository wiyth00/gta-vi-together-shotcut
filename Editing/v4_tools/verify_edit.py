"""Check a rendered export against the Rockstar trailer source and MLT edit list.

Reads V1 entries directly from Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt (or a
specified .mlt) and verifies sampled timeline frames of every Rockstar shot against the
expected source frames (PSNR on a 160x90 gray copy).

Usage:
  python3 Editing/v4_tools/verify_edit.py <export.mp4> [project.mlt]
"""
import sys
import subprocess
import xml.etree.ElementTree as ET
import numpy as np


def load_rockstar_edit(mlt_path):
    root = ET.parse(mlt_path).getroot()
    v1 = root.find("playlist[@id='video']")
    res_by_id = {}
    for el in root:
        if el.tag in ("chain", "producer"):
            p = el.find("property[@name='resource']")
            if p is not None and p.text:
                res_by_id[el.get("id")] = p.text
    edit = []
    t0 = 0
    for e in v1.findall("entry"):
        pid = e.get("producer")
        sin = int(e.get("in"))
        sout = int(e.get("out"))
        ln = sout - sin + 1
        if res_by_id.get(pid) == "Media/Trailer_Source_Rockstar_4K.mp4":
            edit.append((pid, sin, ln, t0))
        t0 += ln
    # Read dissolve range on V5 if present
    dissolve = set()
    ld = root.find("playlist[@id='logo_dissolve_track']")
    if ld is not None:
        pos = 0
        for ch in ld:
            if ch.tag == "blank":
                pos += int(ch.get("length"))
            elif ch.tag == "entry":
                ln = int(ch.get("out")) - int(ch.get("in")) + 1
                dissolve.update(range(pos, pos + ln))
                pos += ln
    return edit, dissolve


def grab_gray(path, idxs):
    expr = "+".join(f"eq(n\\,{i})" for i in idxs)
    out = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", path,
         "-vf", f"select='{expr}',scale=160:90,format=gray",
         "-vsync", "0", "-f", "rawvideo", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, 90, 160).astype(float)


def main():
    export_mp4 = sys.argv[1]
    mlt_path = sys.argv[2] if len(sys.argv) > 2 else "Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt"
    edit, dissolve = load_rockstar_edit(mlt_path)

    pairs = []
    for name, sin, ln, t0 in edit:
        for k in sorted({0, 1, ln // 2, ln - 2, ln - 1}):
            if 0 <= k < ln:
                f_tl = t0 + k
                if f_tl in dissolve or f_tl <= 58:  # skip logo dissolve and R* Presents opening overlay
                    continue
                pairs.append((name, f_tl, sin + k))

    tl_idxs = sorted({p[1] for p in pairs})
    src_idxs = sorted({p[2] for p in pairs})
    tl = dict(zip(tl_idxs, grab_gray(export_mp4, tl_idxs)))
    sr = dict(zip(src_idxs, grab_gray("Media/Trailer_Source_Rockstar_4K.mp4", src_idxs)))

    bad = 0
    psnrs = []
    for name, f, s in pairs:
        a, b = tl[f], sr[s]
        if f >= 731:
            a, b = a[:60], b[:60]  # slate overlays touch only the bottom band
        mse = ((a - b) ** 2).mean()
        psnr = 99.0 if mse == 0 else 10.0 * np.log10(255.0 ** 2 / mse)
        psnrs.append(psnr)
        flag = "" if psnr >= 26.0 else "  <-- MISMATCH"
        bad += psnr < 26.0
        print(f"{name:8s} timeline {f:3d} <- source {s:4d}  PSNR {psnr:5.1f} dB{flag}")
    print(f"checked: {len(pairs)} frames | mean PSNR: {np.mean(psnrs):.1f} dB | min PSNR: {np.min(psnrs):.1f} dB | mismatches: {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
