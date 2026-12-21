# Stage 1 — Music, Lyrics, Vocal Stems & Timing Lock

Never start generating stills or video until the audio file is **100% locked**. Even a 0.2-second song edit invalidates every beat cut and lip-sync window.

---

## 1. Song Ideation & Iteration (Suno or DAW)
- **Iterate harder on lyrics & song than you think you need.** Every visual decision downstream serves the rhythm, phrasing, and emotional arc of the song.
- **Avoid homographs & tongue-twisters** in AI-sung lyrics; write phonetically for acronyms if the generator stumbles (e.g., spell out pronunciations in the generation prompt, then restore clean display spelling in your subtitle map).
- **Separate vocal roles intentionally** if your song uses a lead singer + backing vocals/choir — clear structural contrast (e.g., intimate verses vs. wide chorus) creates natural visual pacing.
- Export the locked master as **uncompressed 48 kHz Stereo PCM WAV** (`audio/song.wav`).

---

## 2. Audio Audit & Mastering Law
Run a loudness and beat audit immediately on the locked WAV:

```bash
ffmpeg -nostats -i audio/song.wav -af ebur128=peak=true -f null - 2>&1 | tail -n 12
```

- **Target:** ~`-14.3 LUFS` integrated, true peak `<= -1.0 dBFS`.
- **Law:** Apply **ONE plain constant gain** (`-af volume=+X.XdB`) into a 24-bit 48 kHz master WAV (`build/master_audio.wav`). **Use ZERO dynamic compressor or brickwall limiter** — streaming platforms normalize loudness automatically and limitting destroys musical punch.

---

## 3. Stem Separation (For Lip-Sync Gating Only)
Separate `vocals.wav` and `instrumental.wav` (e.g. via Demucs `htdemucs_ft` or studio stem export):
- Use `vocals.wav` to build clean per-shot lip-sync reference audio for the video model.
- **NEVER use stems for the final video soundtrack** — always lay the untouched full master WAV (`build/master_audio.wav`) on Track A1.

---

## 4. Bulletproof Lyric Timing (`build/lines.json`)
### Critical Trap to Avoid
Do **not** run ASR (`faster-whisper`) *only* on the isolated `vocals.wav` stem to generate subtitle timestamps. Stem separators frequently push quiet whispers, high-register choirs, or heavily reverbed outro lines into `other.wav`, silently dropping real sung lines from your subtitles.

### Proven Verification Procedure
1. Run `faster-whisper` (`small` or `medium`, `word_timestamps=True`, `vad_filter=False`) directly against the **full stereo mix** (`audio/song.wav`), passing the canonical lyrics as `initial_prompt`.
2. Audit every gap `> 1.5s` inside vocal sections and every cue `< 1.2s` (catch clipped Whisper end timestamps!).
3. Clamp tiny overlaps between adjacent lines (`line[i].t1 <= line[i+1].t0 - 0.02`) and guarantee a readable hold (`>= 1.25s` where space permits).
4. Tag each line's **voice role** (`lead` vs. `choir` / `whisper`) in `build/lines.json` — this drives BOTH:
   - **Lip-sync gating** (Stage 4: mute `choir`-only lines so the lead performer's lips stay closed).
   - **Subtitle typography** (Stage 6: upright serif for lead, matching-size italic serif for choir/ethereal whispers).
