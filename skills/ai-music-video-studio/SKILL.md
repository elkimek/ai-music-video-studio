---
name: ai-music-video-studio
description: >-
  End-to-end, song-agnostic and character-agnostic production playbook for directing,
  generating, editing, grading, and mastering 4K AI music videos using Suno (or any song),
  consistent still keyframes, full-precision BF16 MiniMax-H3 (ref2va) on 96GB cloud GPUs
  (e.g. Google Colab G4), custom Python coded UI/lyrics overlays, and DaVinci Resolve Studio
  Python API finishing. Use when a user wants to create a full music video from scratch,
  build a beat-locked storyboard, lock audio-driven lip-sync across solo and choir vocals,
  or master a 4K film with Resolve Super Scale and film LUTs.
---

# AI Music Video Studio — Song-Agnostic Production Playbook

A battle-tested, harness-agnostic workflow for turning any song and creative concept into a beat-locked, identity-consistent, cinema-graded **4K (24 fps)** music video — built to prevent the exact failure modes that waste hours of GPU time and ruin visual consistency.

> **Core Philosophy:** Restraint beats spectacle. Unified pipelines beat mixed models. Verify every clip by eye and waveform before assembling.

---

## The 7-Stage Production Pipeline

| Stage | Goal | Key Deliverable | Deep Reference |
| :--- | :--- | :--- | :--- |
| **1. Song & Audio Lock** | Lock final WAV, beat map, stems, and **full-mix** word timestamps | `audio/song.wav`, `audio/stems/`, `build/lines.json` | [01-music-lyrics-timing.md](./references/01-music-lyrics-timing.md) |
| **2. World & Character Canon** | Lock subject visual bible, multi-angle face sheet, wardrobe chapters | `refs/character-face-sheet.jpg`, `docs/treatment.md` | [02-character-stills-storyboard.md](./references/02-character-stills-storyboard.md) |
| **3. Beat-Locked Storyboard** | Design 2.8–8.5s cuts on bar boundaries; generate & QC all start frames | `shots/shotlist.json`, `shots/frames/`, storyboard sheet | [02-character-stills-storyboard.md](./references/02-character-stills-storyboard.md) |
| **4. Vocal Gating & Audio Windows** | Slice per-shot 48 kHz stereo WAVs; mute non-lead/choir spans | `build/audio-windows/*.wav` (solo-gated + pure silence) | [03-minimax-h3-colab-engine.md](./references/03-minimax-h3-colab-engine.md) |
| **5. Unified Video Generation** | Render **100% of shots** in BF16 `MiniMax-H3 ref2va` + face sheet | `takes/<SHOT_ID>/raw.mp4` + 8-frame QC sheets | [03-minimax-h3-colab-engine.md](./references/03-minimax-h3-colab-engine.md) |
| **6. Coded UI & Lyrics Track** | Render standalone native **4K ProRes 4444 RGBA** overlay (Track V2) | `build/ui_alpha_2160p.mov` | [04-coded-ui-and-lyrics.md](./references/04-coded-ui-and-lyrics.md) |
| **7. Resolve Studio 4K Master** | Script beat-locked timeline, Super Scale 2x, 35mm LUTs, AV1/H.265 export | `build/master_4K_YouTube.mp4`, thumbnails, metadata | [05-davinci-resolve-4k-master.md](./references/05-davinci-resolve-4k-master.md) |

---

## Non-Negotiable Production Laws (Hard-Won Lessons)

Read these before burning a single GPU minute:

1. **NEVER mix `ref2va` and `fl2va` (or two different video models) in the same film.**
   `fl2va` takes only a single start frame without a face reference sheet — on wide/medium shots it subtly irons out skin texture, loses fine details (freckles, eye shape), and creates jarring identity drift between cuts. Use **100% unified BF16 `MiniMax-H3 ref2va` + `[start_frame, character_face_sheet]`** for *every* shot.
2. **Use the Pure-Silence `ref2va` Trick for silent, instrumental, and pure-choir shots.**
   Feed `ref2va` a `0.000` digital-silence 48 kHz stereo WAV alongside `[start_frame, character_face_sheet]` and state explicitly in the prompt: *"Nobody sings or speaks; lips stay closed throughout."* Result: 100% locked face detail AND 100% sealed lips.
3. **Surgically gate backing vocals / choirs on singing shots.**
   If a shot contains both the lead singer and a backing choir/second voice, mute the backing-only spans to `0.000` in that shot's reference WAV (keep the untouched song for final assembly!). Otherwise the lead performer will awkwardly lip-sync to the choir.
4. **Never quantize or turbo-distill the final render.**
   Full unquantized **BF16**, `1344x768`, `24 fps` (`17*n + 5` frame grid), `num_inference_steps=21` (`20` full denoising steps), `flash_hub` attention backend on a 96 GB GPU (`ComponentsManager` + `enable_auto_cpu_offload`). Quantized / 8-step turbo outputs look soft and drift.
5. **Transcribe the FULL stereo mix (not only the isolated vocal stem) for subtitles.**
   Stem separators (like Demucs) often push quiet whispers, ethereal choirs, or high backing vocals into `other.wav`, causing missing lyrics in the final cut. Always verify timestamps with `faster-whisper` against the **full mix**.
6. **Master audio with ONE plain constant dB gain — ZERO limiter or compressor.**
   Measure integrated loudness and true peak (`ebur128`), apply a single constant `volume=+X.XdB` gain targeting ~`-14.3 LUFS / -1.0 dBFS`, and preserve the track's full dynamic range.
7. **Keep UI/Lyrics on a separate transparent Track V2 (ProRes 4444 RGBA).**
   Never burn subtitles or HUD overlays directly into V1 video clips. Keeping Track V2 decoupled lets you iterate on typography, timing, or UI cards in ~1–3 minutes without re-rendering video or color grades.
8. **Protect live cloud GPUs ruthlessly.**
   Never auto-stop a hard-to-acquire cloud GPU (like Colab `G4`) on transient script errors. Recover completed remote MP4s after websocket drops, restart the kernel cleanly instead of terminating the VM, and run a gentle CUDA keep-alive daemon (`templates/colab_g4_keepalive.py`) between batches until the user explicitly approves shutdown.
9. **Grade with filmic restraint (NO over-HDR crunch).**
   AI video runs hot in digital highlights. True cinematic polish comes from soft highlight shoulder roll-off, velvety non-crushed blacks, subtle chapter color harmony, and shot-to-shot continuity — not heavy S-curve HDR contrast.
10. **Watch cuts on mute once, and inspect the 0.2s after every cut.**
    Music hides visual repetition, frozen stares, and exposure jumps. Muting exposes every weak shot immediately.

---

## Portable Templates Included

- [shotlist.schema.json](./templates/shotlist.schema.json) — Song-agnostic beat-locked shotlist JSON schema.
- [colab_g4_keepalive.py](./templates/colab_g4_keepalive.py) — Lightweight CUDA heartbeat daemon to prevent cloud GPU idle disconnects during review windows.
- [resolve_master_template.py](./templates/resolve_master_template.py) — Song-agnostic DaVinci Resolve Studio Python API script for beat-locked V1/V2/A1 assembly, Super Scale 2x, chapter Color Groups, 35mm LUTs, and 4K AV1/H.265 rendering.

---

## Standard Verification Checklist (Before Final Delivery)

- [ ] Every shot in `takes/` inspected visually via an 8-frame contact sheet at high resolution (identity, hands, mouth closed on non-lead parts, zero unintended cuts or extras).
- [ ] Every singing shot verified for waveform lag (`corr_0ms`, `best_lag_ms` within `±40 ms`, apply `trim_nudge` in `shotlist.json` if needed).
- [ ] All lyric cues audited against the **full stereo mix** (zero missing chorus/outro lines, minimum 1.2s readable hold, clean voice distinction via upright vs. italic serif).
- [ ] Final master verified with `ffprobe` (exact resolution, `24/1` fps, `AAC 320k` + `+faststart` for universal playback) and `ffmpeg -af ebur128=peak=true` (`-14.5` to `-13.5 LUFS`, true peak `<= -1.0 dBFS`).
- [ ] All cloud GPU sessions explicitly stopped and verified at `0.00 CU/hr` once the user approves the final cut.
