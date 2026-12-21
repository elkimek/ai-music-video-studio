# Stage 6 — Coded UI Overlays & Cinema-Grade Lyrics (Track V2)

Never burn subtitles or HUD chrome directly into V1 video clips. Render them as a standalone **transparent RGBA ProRes 4444 `.mov`** (`yuva444p10le`) and lay it on **Track V2** in your NLE.

---

## 1. Design Philosophy: Restraint + Story Escalation
- **Avoid static wallpaper headers:** A tiny unchanging 1-line bar at the top edge disappears while the viewer watches faces and bottom lyrics. Make UI feel *alive* with subtle ~0.22s type-in reveals, ticking counters, progress bars, or timestamp clocks.
- **Avoid cyberpunk HUD clutter:** Never cover the subject's face, eyes, or primary action. Park translucent dark-glass cards (`rgba(8, 9, 12, 215)` with `1px` hairline border + `3px` accent bar) strictly in **verified negative space**.
- **Never double-stack text:** Whenever a floating card or segmented progress bar is displayed, hide the top subtitle line (`sub_left`) so the corner breathes cleanly.
- **Escalate accent color only at the dramatic climax:** Keep one restrained signature accent color across normal chapters, and shift to an alert accent (e.g. clinical red) ONLY during the peak crisis/climax sequence.
- **Leave choruses and the ending pure cinema:** Strip all top UI chrome during choruses and the final fade-out (`ui.mode = "chorus_clean"` / `"outro_credit"`). The contrast makes the UI hit twice as hard when it snaps back in on the verses.

---

## 2. Subtitle & Voice Styling Laws
- **Show ALL sung lyrics (lead AND backing/choir):** Never drop choir lyrics — choirs often carry the hook and thesis, and non-native listeners need every line.
- **Distinguish voices typographically, not by hiding them:**
  - Lead vocals → upright high-contrast editorial serif (e.g. `Cormorant Garamond`, weight `650`, `48px` scaled to frame width).
  - Choir / ethereal whispers → **matching-size & matching-weight italic serif** (`48px`, weight `650`). Never shrink or thin the italic font relative to upright!
- **Dual-pass drop shadow + smooth bottom scrim:** Pair a soft gradient bottom scrim (`~30%` height) with a tight (`2px`) + wide (`9px`) dark drop shadow so cream text stays 100% legible over both snow-bright daylight and pitch-black night.
- **Separate the final lyric from the closing credit:** Ensure the last lyric fades completely out (`>= 1.0s` gap) before dimming the frame to velvet black and fading in the closing credit.

---

## 3. Fast Native 4K Alpha Rendering (7x Speed Trick)
Running `GaussianBlur` on a full `3840x2160` RGBA canvas for every frame (`~7,000` frames) is painfully slow (`25+ min` on CPU).

**Fix:** Render and blur each unique lyric line ONLY inside a small bottom strip (`width x ~170*scale`) and **cache the composited RGBA strip in a dictionary keyed by `(width, height, lyric_text, is_italic)`**.
- You compute the Gaussian blur only **~75 times total** instead of **7,000 times**.
- Result: Full native `1080p` ProRes 4444 (`6,893` frames) renders in **`~1 min`**, and true native **`4K` (`3840x2160`) ProRes 4444** renders in **`~4.5 min`** on CPU, with pixel-identical crisp vector typography!

```bash
ffmpeg -y -f rawvideo -pix_fmt rgba -s 3840x2160 -r 24/1 -i - \
  -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 16 -vendor apl0 \
  build/ui_alpha_2160p.mov
```

Always inspect a **6-panel mockup board** over real bright + dark frames (checking bright lamps/windows behind pills and cards!) before exporting the full alpha track.
