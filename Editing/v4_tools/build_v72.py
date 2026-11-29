"""Apply the V7.2 fixes to the V7.1 Shotcut project (see Editing/V7_2_NOTES.md).

Changes over V7.1:
  - Beat-snaps Half 2 night cuts (clip12..clip17) to sub-frame alignment with Verse 2
    ("Let's take it FAST, just like a flash ... like a second chance!").
  - Fixes the logo reveal -> city glide dissolve so it dissolves from settled source frames
    2326..2333 over 2378..2385 (8 frames at TL 677..684) with zero double-vision ghosting.
  - Replaces the heavy duplicate 4K Lighten-blend slate_ps5 chain with a pure anti-aliased
    RGBA still (Media/Slate_PS5_Logo_4K.png) fading in natively on frames 735..745.
  - Links Media/Trailer_Audio_Claude_Score_V7_2.wav and updates project labels/notes.

Usage: python3 Editing/v4_tools/build_v72.py <in.mlt> <out.mlt>
"""
import sys
import xml.etree.ElementTree as ET

# (producer, source_in_frame, length) -- exact integer frames summing to 870 + 30 logo_hold = 900
EDIT = [
    ("clip0", 92, 59),     # TL   0.. 58  ( 0.000 s) The Keys + R* Presents
    ("clip1", 791, 44),    # TL  59..102  ( 1.967 s) Convertible
    ("clip2", 1094, 46),   # TL 103..148  ( 3.433 s) Shower
    ("clip3", 2012, 44),   # TL 149..192  ( 4.967 s) Balcony
    ("clip4", 1409, 29),   # TL 193..221  ( 6.433 s) Supercar drift (DROP #1)
    ("clip14", 2183, 30),  # TL 222..251  ( 7.400 s) Lucia returns fire
    ("clip5", 1467, 41),   # TL 252..292  ( 8.400 s) Motorcycle leap
    ("clip6", 1669, 43),   # TL 293..335  ( 9.767 s) Pink-smoke biplane
    ("clip9", 1052, 42),   # TL 336..377  (11.200 s) Bank vault
    ("clip10", 1589, 29),  # TL 378..406  (12.600 s) Rooftop explosion
    ("clip11", 1140, 28),  # TL 407..434  (13.567 s) Neon club twirl (HYPE BREAK)
    ("clip12", 2132, 26),  # TL 435..460  (14.500 s) Sheriff pursuit ("Let's take it —")
    ("clip13", 2162, 15),  # TL 461..475  (15.367 s) Jason sniper ("FAST!" SLAM)
    ("clip7", 1797, 29),   # TL 476..504  (15.867 s) Masked partners ("just like a flash!")
    ("clip15", 2056, 42),  # TL 505..546  (16.833 s) Helicopter wrecking ball
    ("clip16", 2098, 28),  # TL 547..574  (18.233 s) Hanging off helicopter
    ("clip17", 2224, 72),  # TL 575..646  (19.167 s) Hand-in-hand pool jump ("like a second chance!")
    ("clip18", 2296, 30),  # TL 647..676  (21.567 s) GTA VI logo slam & full settle
    ("clip18b", 2378, 43), # TL 677..719  (22.567 s) Vice City dusk skyline glide
    ("clip19", 2421, 90),  # TL 720..809  (24.000 s) End slate (PS5 only)
    ("clip20", 2640, 60),  # TL 810..869  (27.000 s) PlayStation bumper (112.5% fill)
]
D0, DL = 677, 8  # dissolve TL 677..684: settled src 2326..2333 over dusk glide src 2378..2385


def main():
    src_mlt, dst_mlt = sys.argv[1], sys.argv[2]
    tree = ET.parse(src_mlt)
    root = tree.getroot()
    tractor = root.find("tractor")

    def byid(i):
        return root.find(f"*[@id='{i}']")

    def prop(el, name):
        for p in el.findall("property"):
            if p.get("name") == name:
                return p
        return None

    # 1. Rebuild V1 entries with exact integer frames
    v = byid("video")
    kids = list(v)
    pos = next(i for i, e in enumerate(kids) if e.tag == "entry")
    for e in [e for e in kids if e.tag == "entry"]:
        v.remove(e)
    starts = {}
    f = 0
    for i, (p, sin, ln) in enumerate(EDIT):
        starts[p] = f
        v.insert(pos + i, ET.Element("entry", producer=p, **{"in": str(sin), "out": str(sin + ln - 1)}))
        f += ln
    v.insert(pos + len(EDIT), ET.Element("entry", producer="logo_hold", **{"in": "0", "out": "29"}))
    assert f == 870, f
    assert starts["clip18b"] == D0
    assert starts["clip19"] == 720
    prop(v, "shotcut:name").text = "V1 — Picture edit (V7.2)"

    # 2. Update V5 logo dissolve to settled frames (src 2326..2333 over TL 677..684)
    ld_pl = byid("logo_dissolve_track")
    for e in [e for e in list(ld_pl) if e.tag in ("blank", "entry")]:
        ld_pl.remove(e)
    ET.SubElement(ld_pl, "blank", length=str(D0))
    ET.SubElement(ld_pl, "entry", producer="clip18_fade", **{"in": "2326", "out": str(2326 + DL - 1)})
    ET.SubElement(ld_pl, "blank", length=str(900 - D0 - DL))
    prop(byid("clip18_fade"), "shotcut:caption").text = "Settled logo tail (zero-ghost dissolve into dusk glide)"

    tr_ld = tractor.find("transition[@id='transition_logo_dissolve']")
    tr_ld.set("out", "00:00:29.967")
    prop(tr_ld, "rect").text = f"{D0}=0 0 3840 2160 1;{D0 + DL - 1}=0 0 3840 2160 0"

    # 3. Replace duplicate 4K Lighten-blend slate_ps5 chain with pure RGBA Media/Slate_PS5_Logo_4K.png
    old_ps5 = byid("slate_ps5")
    idx_ps5 = list(root).index(old_ps5)
    root.remove(old_ps5)

    ps5_prod = ET.Element("producer", id="slate_ps5_logo", **{"in": "0", "out": "78"})
    for k, val in (
        ("length", "79"),
        ("eof", "pause"),
        ("resource", "Media/Slate_PS5_Logo_4K.png"),
        ("ttl", "79"),
        ("aspect_ratio", "1"),
        ("meta.media.progressive", "1"),
        ("seekable", "1"),
        ("format", "1"),
        ("meta.media.width", "3840"),
        ("meta.media.height", "2160"),
        ("mlt_service", "qimage"),
        ("shotcut:caption", "Slate PS5 logo — pure RGBA centred over CAPTURED ON PS5"),
    ):
        ET.SubElement(ps5_prod, "property", name=k).text = val
    root.insert(idx_ps5, ps5_prod)

    ps5_pl = byid("slate_ps5_track")
    prop(ps5_pl, "shotcut:name").text = "V4 — Slate PS5 logo (RGBA)"
    for e in [e for e in list(ps5_pl) if e.tag in ("blank", "entry")]:
        ps5_pl.remove(e)
    ET.SubElement(ps5_pl, "blank", length="731")
    ET.SubElement(ps5_pl, "entry", producer="slate_ps5_logo", **{"in": "0", "out": "78"})
    ET.SubElement(ps5_pl, "blank", length="90")

    # Normal alpha compositing + native 10-frame fade-in (src 2436 = TL 735 -> src 2446 = TL 745)
    tr_ps5 = tractor.find("transition[@id='transition_slate_ps5_track']")
    prop(tr_ps5, "compositing").text = "0"
    p_rect = prop(tr_ps5, "rect")
    if p_rect is None:
        p_rect = ET.SubElement(tr_ps5, "property", name="rect")
    p_rect.text = "735=0 0 3840 2160 0;745=0 0 3840 2160 1"

    # Update slate_plate caption to note motion-tracked clean plate
    prop(byid("slate_plate"), "shotcut:caption").text = "Motion-tracked slate clean plate — hides Xbox and original PS5 logo"

    # 4. Audio bed + labels + project notes
    bed = byid("bed")
    prop(bed, "resource").text = "Media/Trailer_Audio_Claude_Score_V7_2.wav"
    prop(bed, "shotcut:caption").text = "V7.2 score — Chorus 1 + hype Verse 2 ('Let's take it fast') + cleaned voices"
    h_bed = prop(bed, "shotcut:hash")
    if h_bed is not None:
        bed.remove(h_bed)
    prop(byid("audio_bed"), "shotcut:name").text = "A1 — V7.2 hype score + cleaned trailer voices"

    notes = prop(tractor, "shotcut:projectNotes")
    if notes is not None:
        notes.text = (
            "Grand Theft Auto VI Launch Trailer (Claude's Version), V7.2. Exactly 900 frames at 30 fps, 3840x2160. "
            "Music: studio track Flower In A Hurricane reworked from Demucs stems — Chorus 1 into a neon-club break and "
            "Verse 2 ('Let's take it fast, just like a flash ... like a second chance!'), resolving on the instrumental "
            "downbeat for the logo and natural breakdown into the PlayStation chime (Editing/V7_2_NOTES.md). "
            "Voices: cleaned dialogue (car tire screech at 2 s removed) and clean broadcast voiceover. "
            "Visual polish: zero-ghosting settled logo dissolve, motion-tracked slate clean plate, pure RGBA PS5 logo. "
            "Keep the Media folder beside this project."
        )

    ET.indent(tree, "  ")
    tree.write(dst_mlt, encoding="utf-8", xml_declaration=True)
    print(f"Wrote {dst_mlt}")


if __name__ == "__main__":
    main()
