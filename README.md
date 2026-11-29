# Grand Theft Auto VI Launch Trailer (Claude's Version)

An editable 30-second, 4K Shotcut fan-edit project, with its source media, exports, and review handoff.

**Definitive edition:** [Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt](Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt). Watch [the 4K export](Reference/Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mp4).

## Versions

| Version | Shotcut project | Export |
| --- | --- | --- |
| Codex baseline / alternate mix | [Together_4K_HQ_Bumper.mlt](Together_4K_HQ_Bumper.mlt) | [4K MP4](Reference/Together_4K_HQ_Bumper_30s.mp4) |
| Gemini polish candidate | [Together_4K_HQ_Bumper_Candidate.mlt](Together_4K_HQ_Bumper_Candidate.mlt) | [Candidate 4K MP4](Reference/Together_4K_HQ_Bumper_30s_Candidate.mp4) |
| Candidate V4 (review fixes) | [Together_4K_HQ_Bumper_V4.mlt](Together_4K_HQ_Bumper_V4.mlt) | [V4 4K MP4](Reference/Together_4K_HQ_Bumper_30s_V4.mp4) |
| V5 own music mix | [Together_4K_HQ_Bumper_V5_OwnMix.mlt](Together_4K_HQ_Bumper_V5_OwnMix.mlt) | [V5 4K MP4](Reference/Together_4K_HQ_Bumper_30s_V5_OwnMix.mp4) |
| V6 Claude stem remix | [Together_4K_HQ_Bumper_V6_ClaudeRemix.mlt](Together_4K_HQ_Bumper_V6_ClaudeRemix.mlt) | [V6 4K MP4](Reference/Together_4K_HQ_Bumper_30s_V6_ClaudeRemix.mp4) |
| **V7.2 — Grand Theft Auto VI Launch Trailer (Claude's Version), definitive** | [Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt](Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt) | [4K MP4](Reference/Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mp4) |

**V7.2 is the definitive edition**: V7.1 plus the jank cleanup and Verse 2 (“Let's take it fast, just like a flash…”) hype arrangement in [Editing/V7_2_NOTES.md](Editing/V7_2_NOTES.md). See [CURRENT_VERSION.md](CURRENT_VERSION.md) and [Editing/V7_1_NOTES.md](Editing/V7_1_NOTES.md). V4 applies the earlier review notes to the candidate; see [Editing/V4_NOTES.md](Editing/V4_NOTES.md).

The full-length remix of the song is in [Remix/](Remix/); see [Editing/REMIX_NOTES.md](Editing/REMIX_NOTES.md).

Keep the `Media` folder beside the projects. The projects link to those files rather than embedding them. Every version's project file and all media are included. See the EDLs and notes in `Editing/`.

## Download the complete project

Large media files use [Git LFS](https://git-lfs.com/). Install it before cloning, then run:

```sh
git lfs install
git clone https://github.com/wiyth00/gta-vi-together-shotcut.git
cd gta-vi-together-shotcut
git lfs pull
```

Open any `.mlt` project file in Shotcut (start with `Grand_Theft_Auto_VI_Launch_Trailer_Claudes_Version.mlt` for the definitive cut). A clone with LFS downloads disabled contains media pointers until `git lfs pull` completes.

## Sources and review context

Main picture comes from the supplied high-bitrate Rockstar 4K file. The PlayStation animation and final hold come from the supplied YouTube video’s 4K stream. Read [CURRENT_VERSION.md](CURRENT_VERSION.md), [the Gemini handoff](GEMINI_HANDOFF.md), and [bumper notes](Editing/HQ_BUMPER_NOTES.md) for the baseline’s timing, audio treatment, and provenance. These notes predate the later iterations.

Every version is 3840 × 2160 at 30 fps, exactly 900 frames / 30 seconds. The repository preserves all historical project versions and reference exports alongside the definitive cut.

Before the initial commit, an unescaped ampersand in the candidate’s clip caption was escaped so its XML parses correctly; no creative settings were changed by that correction.
