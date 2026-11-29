# V7.2: jank cleanup and Verse 2 hype arrangement

Project: `../Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt`, export `../Reference/Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mp4`.
The V7.1 version before these fixes is commit `022b657` in git history. 3840 × 2160, 30 fps, BT.709, exactly 900 frames / 30.000 seconds.

## What changed

| Issue / request | Fix |
| --- | --- |
| Car tire screech at ~2.0–3.0 s in opening dialogue | Surgically muted between Lucia's “Are we gonna be okay?” (ends 2.02 s) and Jason's “We stuck together through everything” (starts 3.06 s). Jason's “Just gotta get through it” is preserved cleanly through 5.95 s so the final word is no longer clipped or masked. |
| Add a hype moment using Verse 2 (“Let's take it fast, just like a flash…”) | Re-scored the montage into two beat-locked acts from Demucs stems of `Media/Flower_In_A_Hurricane.flac` (126.05 BPM): **Half 1** (6.433–13.567 s, Chorus 1: “Only love never hesitates / Only trust has a price to pay”) drops out on the neon-club twirl (13.567 s) into a lush filtered synth breath and reverb throw; SZA enters a cappella (“Let's take it —”) over a rising sweep before the full band and punchy drums explode on **“FAST!”** (15.32 s, locked to the sniper cut at frame 461), driving **Half 2** (“just like a flash, and in a moment we'll be gone like a second chance!”) cleanly through the night chaos and pool jump. |
| Pool splash & vocal cutoff at 20.9–21.6 s | Applied the underwater low-pass hush (720 Hz) only to the instrumental bed so SZA's “…like a second chance!” finishes completely with a natural reverb tail before “You” enters. Replaced the hard-chopped 0.26 s splash slice with a band-shaped 0.50 s natural water-plunge tail synced to impact (20.91 s). |
| Announcer VO bleed, slapback echo, and abrupt outro cutoff | Windowed `voice_vo` tightly to the actual announcer phrases (23.16–27.22 s), eliminating all phantom sung-vocal bleed before “Grand Theft Auto VI” and after “Rated M for Mature”. Removed the slapback `aecho` in favour of clean broadcast compression/EQ. The logo hit lands on the song's strongest instrumental downbeat (song 117.724 s, no vocals), eases −7.2 dB under the VO, and naturally resolves on the song's Bar 31 breakdown chord into a warm reverb bloom that melts smoothly into the PlayStation chime at 27.737 s. |
| Logo dissolve double-vision ghosting (frames 662–663) | Extended `clip18` so the GTA VI logo finishes settling to its exact final size (source frames 2296–2325, TL 647–676), then dissolved settled frames 2326–2333 over dusk city glide frames 2378–2385 (8 frames, TL 677–684). Zero double edge or scale jump while keeping the slate start at frame 720 (24.000 s). |
| Slate clean-plate pop, cloned band, and Lighten-blend box bleed | Replaced the static +140 px offset rectangle in `Media/Slate_Clean_Plate_4K.mov` with a tight feathered glyph mask and frame-to-frame affine motion tracking warping the unoccluded pre-slate frame (source 2436) forward across frames 2432–2510 (alpha = 0 before frame 2435 -> zero pop). Replaced the duplicate 4K Lighten-blend `slate_ps5` chain with a pure anti-aliased RGBA still (`Media/Slate_PS5_Logo_4K.png`) fading in natively over frames 735–745 (`src 2436–2446`). |
| Half 2 cut alignment | Beat-snapped `clip12`–`clip17` within 0.8 frames of the Verse 2 beat grid (`clip13` sniper lands on “FAST!” at f461, `clip7` masked partners on “just like a flash!” at f476, `clip15` helicopter at f505, `clip16` hanging at f547, `clip17` pool jump at f575), all strictly within source shot bounds. |
| Repo/script housekeeping | Updated `Editing/v4_tools/verify_edit.py` to read the current MLT dynamically (removing dead code and stale hardcoded frames) and updated stale wording in `README.md` and `CURRENT_VERSION.md`. |

## Rebuilding

1. `remix_tools/split_stems.py`, `v4_tools/isolate_voice.py`, `v4_tools/demucs_clean.py`, `v4_tools/extract_sfx.py` (all take a scratch directory).
2. `python3 Editing/v4_tools/build_slate_assets.py` writes `Media/Slate_Clean_Plate_4K.mov` and `Media/Slate_PS5_Logo_4K.png`.
3. `python3 Editing/remix_tools/build_trailer_v72.py <scratch>` writes `Media/Trailer_Audio_Claude_Score_V7_2.wav`.
4. `python3 Editing/v4_tools/build_v72.py <V7.1 project> Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt` applies the MLT updates.
5. `python3 Editing/v4_tools/render_v72.py` renders the 4K BT.709 H.264/AAC export directly from the native 4K sources (or export directly from Shotcut).
6. `python3 Editing/v4_tools/verify_edit.py Reference/Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mp4` verifies every shot against the Rockstar 4K source.

## Verification

Auditioned by ear (full 30 s mix + close-up sections) and visually inspected at 100% 4K crop on the logo dissolve, end slate, and all shot boundaries. Verified mono fold-down (<= 0.52 dB loss across all 2 s windows, correlation +0.78 to +0.98), zero clipping, exact 900 frames / 30.000 s, and frame-exact source match across all Rockstar shots.
