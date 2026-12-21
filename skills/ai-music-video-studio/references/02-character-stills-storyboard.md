# Stages 2 & 3 — Character Canon, Keyframes & Beat-Locked Storyboard

A music video lives or dies on **visual continuity** and **shot diversity**. AI video models amplify whatever flaws exist in your start frames (*trash still in, trash video out*).

---

## 1. Lock the Visual Bible & Multi-Angle Face Sheet
Before generating any scene keyframes:
1. Write a short, concrete **Character Canon** (exact age, face geometry, eye color, skin texture like freckles/scars, hairstyle, signature asymmetrical accents with explicit **viewer's left / viewer's right** placement).
2. Generate a **multi-angle Character Face Reference Sheet** (`refs/character-face-sheet.jpg`: front close-up, 3/4 left, 3/4 right, neutral expression, sharp natural skin texture) using your image model (e.g., Nano Banana / Gemini image gen).
3. Design **3–5 cohesive Wardrobe / Lighting Chapters** mapped to the song's emotional arc (e.g., Daylight Opening → Warm Interior → Night Exterior → Thriller Chiaroscuro → Dawn Finale). This gives the film visual progression without feeling random.

---

## 2. Beat-Locked Pacing & Shotlist (`shots/shotlist.json`)
- Map every cut to exact **bar/beat boundaries** (`0.00 ms` beat error at `24 fps`).
- Use **variable shot lengths (`2.8s – 8.5s`)**, averaging ~`9–11 shots/min` (`~45–55` shots for a 4–5 minute song). Avoid monotonous identical 4-second cuts.
- **Avoid location repetition:** Never reuse the same architectural facade or doorway across 2–3 separate sections unless intentionally telling a callback story. Vary scale and setting deliberately (intimate sidewalk terrace, narrow covered alley, tight car interior, sweeping exterior).
- **Avoid AI crowd slop:** Unless crowds are essential to the story, enforce **zero background extras/crowds** in prompts. Empty streets, cafes, and halls look intentional, noir, and infinitely cleaner than warped AI bystanders.

---

## 3. Cinematography That Avoids the "Flat AI Look"
Bake optical physics into your still and video prompts:
- Specify **vintage cinema primes** (`35mm`, `50mm`, `85mm` shot wide open at `T1.4 / f/1.4`) for natural shallow depth of field.
- Use **motivated foreground depth & rack-focus pulls** (rain-speckled glass, coffee cup, doorway ironwork → focus onto subject's eyes).
- Prefer **organic Steadicam glide or subtle handheld drift** over robotic linear zooms.
- Keep **action continuous** inside each shot — never ask a single 6-second clip to contain a jump cut or teleportation.

---

## 4. Keyframe QC Before Video Rendering
Inspect **every single start frame** in a master contact sheet (`build/storyboard_master.jpg`) before spending GPU hours on video:
- Check **left/right asymmetry** (hair streaks, pins, jewelry, text on props — flip horizontally or regenerate if reversed).
- Check **text on props** (handwritten cards, signs, sashes must be 100% legible and spelled cleanly in the start frame).
- Check **continuity across consecutive pairs** (if Shot A and Shot B happen in the same cafe or room, feed Shot A as a visual reference when generating Shot B's start frame so furniture, lighting, and wardrobe match pixel-for-pixel).
- Check **expression fit:** If the shot starts on a silent/choir beat, generate the start frame with **lips naturally closed** so the video model doesn't start mid-syllable.
