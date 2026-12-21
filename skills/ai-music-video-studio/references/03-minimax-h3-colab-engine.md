# Stages 4 & 5 — Unified BF16 MiniMax-H3 (`ref2va`) & Cloud GPU Operations

This is the core technical engine proven across full 49-shot productions.

---

## 1. Engine Selection (What Works vs. Ruled-Out Traps)

### Proven Winner: Full Unquantized BF16 `MiniMaxAI/MiniMax-H3` (`workflow="ref2va"`)
- Loaded via Hugging Face `diffusers` `ModularPipeline` (`git+https://github.com/huggingface/diffusers.git`).
- Always pass **two image references + one stereo audio reference**:
  ```python
  [
      MiniMaxH3ImageReference.from_file(start_frame_path),
      MiniMaxH3ImageReference.from_file("refs/character-face-sheet.jpg"),
      MiniMaxH3AudioReference.from_file(stereo_48k_wav_path),
  ]
  ```
- **Exact Quality Settings:**
  - Resolution: **`1344 x 768`**, `24 fps`
  - Frame count grid: **`17*n + 5`** (e.g., `124` frames = `5.17s`, `158` frames = `6.58s`) — always pad the clip slightly longer than the beat cut (`+0.3s` to `+0.7s`) so you can trim the first 2 settling frames cleanly.
  - Steps: **`num_inference_steps=21`** (`20` full denoising steps). **NO SelfLift, NO 8-step turbo, NO int8/fp4 quantization.**
  - Audio format: Convert every input WAV to **48 kHz Stereo PCM** before passing to `MiniMaxH3AudioReference.from_file`.

### Ruled-Out Approaches (Do Not Waste Time Retesting)
- **`MiniMax-H3 fl2va` (even in BF16):** Takes only the start frame (no face sheet). On wide/medium shots or night lighting, it smooths skin texture, drops fine facial details (freckles, eye contours), and drifts from `ref2va` shots. **Use `ref2va` on 100% of shots.**
- **Single-frame audio-to-video models (e.g. LTX-2.5 a2vid):** Face drifts/ages during close-ups without a secondary identity reference.
- **Timbre-cloning audio-video APIs (e.g. HappyWan):** Treat audio as voice style rather than strict waveform lock, causing `>1s` singing tempo drift.
- **Quantized / 8-step distilled local runs:** Soft texture, crowd/background artifacts, and lip drift.

---

## 2. The Two Audio Tricks That Make Lip-Sync Flawless

### Trick A: Pure-Silence `ref2va` (For Instrumental, Silent & Pure-Choir Shots)
To keep 100% identical face rendering across the whole film **without** unwanted mouth movement:
1. Generate a pure digital-silence (`0.000` samples) 48 kHz stereo WAV matching the clip's duration.
2. Run `workflow="ref2va"` with `[start_frame, character_face_sheet, silent_wav]`.
3. Explicitly include in the motion prompt: *"Nobody sings or speaks: the subject's lips stay naturally closed throughout."*
- **Result:** Razor-sharp face consistency + 100% sealed lips.

### Trick B: Surgical Vocal Gating (For Mixed Lead + Choir / Backing Shots)
If a shot contains both the lead singer and a backing choir (e.g., choir sings `[0.0–1.3s]`, lead sings `[1.3–3.3s]`, choir sings `[3.3–5.0s]`):
1. Slice the shot's audio window from the isolated `vocals.wav` stem (with exact `window_t0` recorded in `shotlist.json`).
2. Zero-mute (`0.000`, with a smooth 25 ms fade) every non-lead/choir span in that reference WAV.
3. In the motion prompt, specify ONLY the words the lead performer actually sings — never mention the choir's lyrics in the action prompt, or the model may animate lips on those words!
4. Keep the **untouched full master song** for final timeline assembly.

---

## 3. Running Reliably on 96 GB Cloud GPUs (Google Colab `G4` Blackwell)

### Hardware & Memory Recipe
- **Target GPU:** NVIDIA RTX PRO 6000 Blackwell (`96 GB GDDR7 VRAM`, e.g. Colab `G4`), `torch` CUDA 13.0+.
- **Memory Offload:** Use `diffusers` `ComponentsManager()` + `manager.enable_auto_cpu_offload(device="cuda", memory_reserve_margin="8GB")` (~`73 GB` alloc / `88–92 GB` peak — zero swapping, zero OOM).
- **Attention Backend:** Install `pip install kernels` **before** importing `diffusers`, then activate `flash_hub` (or `_flash_3_hub` where supported by compute capability). Expect ~`28–41 s/step` (~`10–15 min` per 5–7s BF16 clip).
- **Memory Cleanup Between Clips:** Always run `del results; gc.collect(); torch.cuda.empty_cache()` after every clip; keep the `ref2va` pipeline warm in RAM across shots (`0s` reload between clips!).

### Cloud GPU Survival Rules
1. **CLI `HTTP 503` vs. Web UI:** Cloud CLI endpoints sometimes throttle GPU assignments (`HTTP 503`) during peak hours while the browser UI succeeds immediately. Connect via browser UI once, sync/attach the live session in CLI, and drive it programmatically.
2. **Never `--auto-stop` on errors:** Only stop a session on explicit user command.
3. **Websocket drop recovery:** Long denoising runs can drop the streaming websocket mid-clip while the remote kernel keeps running cleanly. Before retrying a clip, always check if `/content/.../out/<SHOT_ID>.mp4` already finished on disk and download it first! If a retry is genuinely needed, restart the remote **kernel** (wipes VRAM to 0 GB while keeping the VM and Hugging Face SSD cache intact).
4. **Idle protection during review:** Immediately after a batch finishes, start the lightweight CUDA keep-alive daemon ([colab_g4_keepalive.py](../templates/colab_g4_keepalive.py)) pinging every 150s so the host never idle-reclaims the GPU while you review clips.
5. **Stop cleanly when done:** Once the user approves all clips, kill the keep-alive daemon, stop all sessions (`colab stop --all`), and verify `0` active assignments / `0.00 CU/hr`.

---

## 4. Per-Clip Verification Loop (Never Batch-Blind!)
After **every single clip** downloads:
1. Build a `1080p` preview muxed with the **real master song slice** at exact `trim_start = max(2/24, t0 - window_t0 + trim_nudge)`.
2. Compute envelope waveform correlation (`corr_0ms` and `best_lag_ms`) between the video's generated audio track and the reference WAV. Target `corr_0ms >= 0.90` and `|best_lag_ms| <= 40 ms`. If a clip has a tiny constant offset (e.g. `+0.18s`), record `trim_nudge` in `shotlist.json` instead of wasting a re-roll.
3. Generate an **8-frame contact sheet** spanning start→end and visually inspect at high resolution for:
   - Facial identity & fine skin detail across all 8 frames
   - Hands/props morphing
   - Sealed lips on every silent/choir frame
   - Natural motion (no frozen 4-second stares after a line finishes!)
   - Unintended internal jump-cuts
