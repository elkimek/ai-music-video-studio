# AI Music Video Studio — Agent Skill & Production Playbook

A song-agnostic, character-agnostic, harness-agnostic **Agent Skill** (`SKILL.md`) for directing, generating, lip-syncing, grading, and mastering **4K (24 fps) AI music videos** end-to-end.

Built from real production scars: unified **BF16 `MiniMax-H3 (ref2va)`** on 96 GB cloud GPUs, surgical choir vs. solo vocal gating, native **4K ProRes 4444** Python-coded UI/lyrics overlays, and **DaVinci Resolve Studio** Python API finishing (**Neural Super Scale 2x** + restrained 35mm film LUTs + 4K AV1/H.265 export).

---

## Proof of Work — Built With This Playbook

- **Full 4K Music Video (YouTube):** [Watch *Kill Your Customer by Claudia* (4K, 4:47)](https://youtu.be/hFuYuCdFi3o)
- **Build Story & Thread (X):** [Read the launch post on X (@ElkimXOC)](https://x.com/ElkimXOC/status/2135005509983908142)

> Built in 5 days with zero prior music or video production experience — ~20 hrs hands-on directing/coding, 16.6 hrs cloud GPU video rendering across 75 BF16 takes, ~339 generated stills → 49 beat-locked shots, finished locally in 23.2 seconds in DaVinci Resolve Studio on an RTX 5090.

---

## Install (Works Across Harnesses)

Follows the open **Agent Skills** (`SKILL.md`) format — works in **Antigravity**, **Claude Code**, **Codex**, **Cursor**, and **T3 Code**.

### Option 1 — Skills CLI
```bash
npx skills add elkimek/ai-music-video-studio
```

### Option 2 — Manual Install (Any Harness)
Clone this repo and copy `skills/ai-music-video-studio/` into your harness's skill directory:

| Harness / Scope | Destination Path |
| :--- | :--- |
| **Workspace / Project-local (universal)** | `.agents/skills/ai-music-video-studio/` |
| **Antigravity (Global)** | `~/.gemini/config/skills/ai-music-video-studio/` |
| **Claude Code (Global)** | `~/.claude/skills/ai-music-video-studio/` |

---

## What's Inside

```text
skills/ai-music-video-studio/
├── SKILL.md                                # 7-stage runbook, 10 hard-won laws, QC checklist
├── references/
│   ├── 01-music-lyrics-timing.md           # Song lock, zero-limiter mastering, full-mix Whisper alignment
│   ├── 02-character-stills-storyboard.md   # Multi-angle face sheet, beat pacing, vintage prime framing
│   ├── 03-minimax-h3-colab-engine.md       # Unified BF16 ref2va, pure-silence trick, vocal gating, Colab G4 survival
│   ├── 04-coded-ui-and-lyrics.md           # Story-driven negative-space UI, upright/italic voices, 7x cached-blur 4K alpha
│   └── 05-davinci-resolve-4k-master.md     # Resolve Linux API gotchas, Super Scale 2x, non-HDR 35mm LUTs, AV1/H.265 YouTube delivery
└── templates/
    ├── shotlist.schema.json                # Song-agnostic beat-locked shotlist JSON schema
    ├── colab_g4_keepalive.py               # Lightweight CUDA keep-alive daemon for cloud GPUs
    └── resolve_master_template.py          # Portable DaVinci Resolve Studio 4K/1080p builder & renderer
```

---

## The 7-Stage Pipeline

1. **Song & Audio Lock** — Lock final 48 kHz WAV, separate stems for lip-sync gating, transcribe **full stereo mix** with `faster-whisper` (isolated stems drop quiet choir/whisper lines), master with **one plain constant dB gain** (`-14.3 LUFS / -1.0 dBFS`, zero limiter).
2. **Character Canon & Face Sheet** — Lock a multi-angle character face reference sheet and 3–5 wardrobe/lighting chapters before generating scene stills.
3. **Beat-Locked Storyboard** — Variable cuts (`2.8–8.5s`) locked to bar boundaries (`24 fps`), zero location repetition, zero background AI crowds, continuity-matched keyframes.
4. **Vocal Gating & Pure-Silence Windows** — Slice per-shot 48 kHz stereo WAVs; mute non-lead/choir spans to `0.000` on singing shots, and feed pure digital silence (`0.000`) on instrumental/pure-choir shots.
5. **100% Unified BF16 `MiniMax-H3 (ref2va)`** — Run **every shot** (singing AND silent) through `ref2va` with `[start_frame, character_face_sheet, stereo_wav]` at `1344x768`, 20 full denoising steps, no quantization/turbo. Avoid mixing `fl2va`, which smooths facial detail on wide/medium shots.
6. **Decoupled Native 4K Coded UI & Lyrics (Track V2)** — Render crisp typography and negative-space telemetry as a standalone transparent **4K ProRes 4444 RGBA** `.mov` (using cached lyric-strip blurring for ~7x faster export).
7. **DaVinci Resolve Studio 4K Mastering** — Script beat-locked V1/V2/A1 assembly via Python API using fresh timestamped bins (never `ReplaceClip()`), Neural **Super Scale 2x**, restrained non-HDR 35mm chapter LUTs, and `4K AV1` / `H.265` + universal `AAC 320k` remux.

---

## License

[MIT](./LICENSE) — use, fork, and adapt freely for your own music videos.
