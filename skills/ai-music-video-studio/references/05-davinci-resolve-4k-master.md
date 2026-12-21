# Stage 7 — DaVinci Resolve Studio 4K Finishing, Grading & Publishing

Use **DaVinci Resolve Studio** scripted via its local Python API (`DaVinciResolveScript`) for neural upscaling, non-destructive color grading, and ultra-fast GPU mastering.

---

## 1. Linux Setup & Gotchas (Read Before Scripting!)
1. **Enable External Scripting:** In Resolve Studio → *Preferences → System → General → External scripting using: `Local`* (restart Resolve once).
2. **Environment variables:**
   ```bash
   export RESOLVE_SCRIPT_API="/opt/resolve/Developer/Scripting"
   export RESOLVE_SCRIPT_LIB="/opt/resolve/libs/Fusion/fusionscript.so"
   export PYTHONPATH="/opt/resolve/Developer/Scripting/Modules:$PYTHONPATH"
   ```
3. **CRITICAL — Media Storage Render Path Rule (Linux):**
   Resolve on Linux **refuses to render to hidden dot-paths** (e.g. `~/.project/...`), throwing a blocking *"Render Path Inaccessible"* modal dialog. Always set `TargetDir` to a visible mounted Media Storage path (e.g. `~/Videos/<ProjectName>/`) and copy/remux the finished file into your workspace afterward!
4. **CRITICAL — Never call `ReplaceClip()` in a loop:**
   Calling `ReplaceClip()` on existing Media Pool items whose durations changed can pop an invisible UI confirmation modal and hang the scripting socket indefinitely. **Always import updated clips into a fresh timestamped bin** (`01_Raw_<HHMMSS>`).
5. **CRITICAL — Unique render filenames:**
   Use unique output names per render (`CustomName`) so Resolve never blocks on an overwrite confirmation popup.

---

## 2. Color Grading Philosophy: Restrained 35mm Film Look (Zero HDR Crunch)
Raw AI video clips look "digital" mainly because their top highlights clip harshly and consecutive clips shift subtly in black level and tint.

- **Do NOT apply heavy S-curve contrast or high saturation** — viewers immediately read that as an artificial "over-HDR" filter.
- **Instead, build restrained Rec.709-native 33³ `.cube` LUTs** (installed in `/opt/resolve/LUT/<Project>/` and refreshed via `project.RefreshLUTList()`):
  - **Soft highlight shoulder roll-off:** Gently compress the top 15% of luminance so bright windows, practical lamps, and pale skin highlights stop blowing out.
  - **Velvety non-crushed blacks:** Keep shadow floor smooth and natural.
  - **Chapter Color Groups (3–4 groups):** Group clips by lighting world (e.g. *Daylight*, *Warm Interiors*, *Night/Rain*, *Thriller Chiaroscuro*) so interiors stay warm/natural while night exteriors share a subtle cool slate harmony — always protecting skin tones and signature accent colors.
- **Test with a 15–20s Before | After Split-Screen** (`RAW` left vs. `GRADED` right) before rendering the full cut so the director can judge the exact intensity with their own eyes.

---

## 3. Neural 4K Upscaling & Codec Selection (YouTube + Social)
Even if raw video clips are `1344x768`, **ALWAYS export a native `4K` (`3840x2160`) master for YouTube**:
- Enable Resolve **Neural `Super Scale = 2`** (`SuperScaleNoiseReduction: 0.12`, `SuperScaleSharpness: 0.18`) on every V1 clip.
- Layer **true native `4K` Track V2** (`3840x2160` ProRes 4444 RGBA) on top so all text, hairlines, and cards are 100% razor-sharp native 4K.
- **Why 4K matters even for 1080p viewers:** YouTube allocates dramatically higher `VP9`/`AV1` bitrates to 4K uploads, preventing dark nocturnal scenes and subtle film grain from turning into compression mush.

### Recommended Delivery Trio
| Deliverable | Codec & Settings | Purpose |
| :--- | :--- | :--- |
| **YouTube 4K Master** | `AV1` (`AV1YUV420_10_NVIDIA`, ~60–115 Mbps) + `AAC 320k` + `+faststart` | Near-lossless YouTube 4K ingest (minimal generational loss on YouTube re-encode) |
| **Compact 4K Master** | `H.265 / HEVC` (`H265_NVIDIA`, ~20–40 Mbps) + `AAC 320k` + `+faststart` | Smaller 4K file with broad TV/Mac/mobile compatibility |
| **1080p Social Master** | `H.264` (`H264_NVIDIA`, ~18–24 Mbps) + `AAC 320k` + `+faststart` | Native upload to X, Telegram, Discord, instant browser playback |

> **Linux Resolve Audio Muxing Gotcha:** Resolve Studio on Linux may silently mux `FLAC` audio inside `.mp4` even when `AAC` is requested. Always run a 1-second lossless video stream-copy remux to universal `AAC 320k` + `+faststart`:
> ```bash
> ffmpeg -y -i resolve_out.mp4 -map 0:v:0 -map 0:a:0 -c:v copy -c:a aac -b:a 320k -movflags +faststart final_master.mp4
> ```

---

## 4. Thumbnails & Publishing Checklist
- **Thumbnails (`1280x720`, `< 2 MB`):** Extract clean, un-subtitled hero frames directly from your locked BF16 takes and apply the exact same `.cube` LUT so the thumbnail matches the film 1:1. Always test legibility at **tiny mobile feed scale (`~300px` wide)** with a simulated duration badge in the bottom-right corner (`4:47`) to guarantee zero text collision.
- **YouTube Studio Settings:**
  - **Audience:** `"No, it's not made for kids"` (unless genuinely made for children as primary audience).
  - **Altered / Synthetic Content:** Select **`Yes`** for photorealistic AI video/audio (zero reach penalty; adds only a quiet disclosure in the expanded description).
  - **Language & Title/Description Language:** Explicitly set to the video's spoken/written language (critical if your Studio UI is in another language!).
  - **Category:** `Music` (for music videos).
- **X (Twitter) Distribution:** Upload native `1080p` video in Post 1 and put the YouTube `4K` link in Reply 1 (avoids external-link downranking).
