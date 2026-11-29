# V7.1: fixes after the V7 review

Project: `../Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt`, export `../Reference/Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mp4`.
The version before these fixes is commit `b496d1b` in git history. 3840 × 2160, 30 fps, 900 frames.

## What changed

| Review note | Fix |
| --- | --- |
| Logo sat on an empty background | The logo reveal now dissolves into the city glide 4 frames from 661 (22.03 s) instead of a hard cut at 669. The glide keeps its normal speed, so the city is clearly visible by about 22.2 s (before: about 22.6–23.0 s). The slate and the logo's fade-out therefore start 20 frames earlier (24.0 s, as the announcer finishes “Auto 6”), and the slate shot runs 20 frames longer, which is available in the source. The slate overlays and `Media/Slate_Clean_Plate_4K.mov` (now 79 frames) follow it. |
| Logo landed with no impact | Subtracting the aligned song from the trailer mix (`v4_tools/extract_sfx.py`) shows the trailer's own effect was the pool splash at 75.90–76.12 s, not a logo hit. The splash is back at its picture-synced time (20.93 s). From the splash to the logo the music is low-passed at 650 Hz, as if underwater. It opens on the song's strongest instrumental downbeat (song 117.724 s, a 4-bar phrase start with the largest kick) placed exactly on the logo frame. A sub boom (70→38 Hz, 0.28 s decay) sits under it. Measured: kick onset at 21.565 s against the logo's 21.567 s; low end about +8 dB. |
| Five cuts off the beat | Moved onto the beat (126.1 BPM) where the source shots allow it: pink smoke 9.567 → 9.767 s, masked partners 16.2 → 15.967 s, helicopter 17.2 → 16.9 s, the jump 19.133 → 19.233 s. Each is now within 1.5 frames of the beat (was 4.5–7). To fit, the motorcycle runs 6 frames longer, the rifle is 7 frames shorter, the helicopter 6 frames longer and the hanging shot 6 frames longer, all within the frames each shot has in the source. The band re-entry on the jump is now at the beat (19.284 s) instead of on the cut. The logo cut (21.567 s) cannot move, because the jump shot ends exactly where the logo starts; the music was re-aligned to it instead (above). |
| Stale labels | Track names, caption and project notes in the Shotcut project now describe V7.1. |

The masked-partners shot also no longer runs one frame into the next shot: it was 30 frames long and the source shot has 29.

## Known trade-off

For 2 frames (662–663) the logo shows a faint double edge. The logo is still settling when the city starts to fade in, and the settled logo in the glide footage is slightly smaller. A longer dissolve made it worse, and a hard cut shows a size pop instead. If it looks wrong in motion, the fix is `build_v71.py <in> <out> 669` (no early dissolve).

## Not changed

The last second (29–30 s, the PlayStation logo hold) is still silent.

## Rebuilding

1. `remix_tools/split_stems.py`, `v4_tools/isolate_voice.py`, `v4_tools/demucs_clean.py`, `v4_tools/extract_sfx.py` (all take the scratch directory).
2. `remix_tools/build_trailer_v71.py <scratch>` writes `Media/Trailer_Audio_Claude_Score_V7_1.wav`.
3. `v4_tools/build_v71.py <V7 project> <out project>` applies the picture changes. Integer frame numbers are written, so there is no timecode rounding.
4. `v4_tools/verify_edit.py <render halves>` compares sampled frames against the trailer source.

Rendered with melt in two halves (frames 0–449 and 450–899) and joined losslessly; the audio is rendered separately from the same project.

Not verified by ear.
