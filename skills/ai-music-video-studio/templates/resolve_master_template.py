#!/usr/bin/env python3
"""
Song-agnostic DaVinci Resolve Studio Python API timeline builder, grader, and 4K/1080p renderer.

Key production safeguards baked in:
  - Imports into fresh timestamped bins (NEVER calls ReplaceClip(), preventing modal hangs)
  - Places V1 video-only clips at exact 24 fps beat boundaries (respecting min head trim + trim_nudge)
  - Places standalone transparent ProRes 4444 RGBA UI/lyrics on V2 and lossless master WAV on A1
  - Assigns chapter Color Groups, enables Neural Super Scale 2x, applies Rec.709 35mm LUTs
  - Renders to a visible mounted Media Storage folder (e.g. ~/Videos/<Project>/), avoiding Linux dot-path errors
  - Optionally remuxes to universal AAC 320k + faststart MP4 with zero video re-encoding

Prerequisites:
  1. Open DaVinci Resolve Studio with Preferences -> System -> General -> External scripting: Local.
  2. Run:
     python3 resolve_master_template.py \
       --root /path/to/project \
       --shotlist shots/shotlist.json \
       --takes-dir takes \
       --ui-mov build/ui_alpha_2160p.mov \
       --audio-wav build/master_audio.wav \
       --project MyMusicVideo \
       --4k --apply-grade \
       --render-dir ~/Videos/MyMusicVideo \
       --render-name Master_4K_AV1 \
       --codec AV1YUV420_10_NVIDIA
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

RESOLVE_API_DIR = os.environ.get("RESOLVE_SCRIPT_API", "/opt/resolve/Developer/Scripting")
RESOLVE_MODULES_DIR = f"{RESOLVE_API_DIR}/Modules"
RESOLVE_LIB = os.environ.get("RESOLVE_SCRIPT_LIB", "/opt/resolve/libs/Fusion/fusionscript.so")


def connect_resolve():
    os.environ.setdefault("RESOLVE_SCRIPT_API", RESOLVE_API_DIR)
    os.environ.setdefault("RESOLVE_SCRIPT_LIB", RESOLVE_LIB)
    if RESOLVE_MODULES_DIR not in sys.path:
        sys.path.insert(0, RESOLVE_MODULES_DIR)
    import DaVinciResolveScript as dvr  # type: ignore

    resolve = dvr.scriptapp("Resolve")
    if resolve is None:
        sys.exit(
            "ERROR: Could not connect to DaVinci Resolve Studio. "
            "Ensure Resolve is open with External scripting = Local."
        )
    return resolve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True, help="Project root directory")
    ap.add_argument("--shotlist", type=Path, default=Path("shots/shotlist.json"))
    ap.add_argument("--takes-dir", type=Path, default=Path("takes"))
    ap.add_argument("--take-filename", default="raw.mp4", help="Video filename inside takes/<SHOT_ID>/")
    ap.add_argument("--ui-mov", type=Path, default=None, help="Optional transparent ProRes 4444 RGBA Track V2")
    ap.add_argument("--audio-wav", type=Path, required=True, help="Lossless 24-bit 48 kHz master audio WAV")
    ap.add_argument("--project", default="AI_Music_Video")
    ap.add_argument("--timeline", default="Master_Timeline")
    ap.add_argument("--4k", dest="is_4k", action="store_true")
    ap.add_argument("--apply-grade", action="store_true")
    ap.add_argument("--lut-map", default="", help="Optional JSON string mapping color_group -> relative LUT path")
    ap.add_argument("--default-lut", default="", help="Fallback relative LUT path inside Resolve LUT dir")
    ap.add_argument("--render-dir", type=Path, default=None, help="Visible mounted Media Storage dir (e.g. ~/Videos/MyProject)")
    ap.add_argument("--render-name", default="", help="Unique output filename stem (no extension)")
    ap.add_argument("--codec", default="", help="e.g. H264_NVIDIA, H265_NVIDIA, AV1YUV420_10_NVIDIA")
    ap.add_argument("--remux-aac-to", type=Path, default=None, help="Optional final universal MP4 path (video copy + AAC 320k)")
    args = ap.parse_args()

    root = args.root.resolve()
    sl = json.loads((root / args.shotlist).read_text())
    fps = int(sl.get("fps", 24))
    min_trim_sec = float(sl.get("trim_first_frames", 2)) / float(fps)
    width, height = (3840, 2160) if args.is_4k else (1920, 1080)
    lut_map = json.loads(args.lut_map) if args.lut_map else {}

    shots = sl["shots"]
    clip_paths: dict[str, Path] = {}
    for s in shots:
        sid = s["id"]
        cand = root / args.takes_dir / sid / args.take_filename
        if cand.exists():
            clip_paths[sid] = cand
        else:
            print(f"WARN: Missing take for {sid}: {cand}", file=sys.stderr)

    resolve = connect_resolve()
    pm = resolve.GetProjectManager()
    project = pm.LoadProject(args.project) or pm.CreateProject(args.project)
    if project is None:
        sys.exit(f"ERROR: Could not open or create Resolve project '{args.project}'")

    project.SetSetting("timelineFrameRate", str(fps))
    project.SetSetting("timelineResolutionWidth", str(width))
    project.SetSetting("timelineResolutionHeight", str(height))
    project.SetSetting("videoMonitorFormat", f"UHD 2160p {fps}" if args.is_4k else f"HD 1080p {fps}")

    mp = project.GetMediaPool()
    root_folder = mp.GetRootFolder()

    def get_or_create_bin(name: str):
        for sub in root_folder.GetSubFolderList() or []:
            if sub.GetName() == name:
                return sub
        return mp.AddSubFolder(root_folder, name)

    stamp = time.strftime("%H%M%S")
    bin_clips = get_or_create_bin(f"01_Raw_{stamp}")
    bin_ui = get_or_create_bin(f"02_UI_{stamp}")
    bin_audio = get_or_create_bin("03_Audio")

    # Fresh import into timestamped bin (never call ReplaceClip!)
    mp.SetCurrentFolder(bin_clips)
    imported = mp.ImportMedia([str(p.resolve()) for p in clip_paths.values()]) or []
    by_path = {c.GetClipProperty("File Path"): c for c in imported}

    ui_item = None
    if args.ui_mov:
        ui_p = (root / args.ui_mov) if not args.ui_mov.is_absolute() else args.ui_mov
        mp.SetCurrentFolder(bin_ui)
        ui_clips = mp.ImportMedia([str(ui_p.resolve())]) or []
        ui_item = ui_clips[0] if ui_clips else None

    aud_p = (root / args.audio_wav) if not args.audio_wav.is_absolute() else args.audio_wav
    mp.SetCurrentFolder(bin_audio)
    aud_clips = [c for c in (bin_audio.GetClipList() or []) if c.GetClipProperty("File Path") == str(aud_p.resolve())]
    if not aud_clips:
        aud_clips = mp.ImportMedia([str(aud_p.resolve())]) or []
    aud_item = aud_clips[0] if aud_clips else None

    # Create unique timeline
    existing_tls = {project.GetTimelineByIndex(i).GetName() for i in range(1, project.GetTimelineCount() + 1)}
    tl_name = args.timeline
    if tl_name in existing_tls:
        tl_name = f"{args.timeline}_{stamp}"
    mp.SetCurrentFolder(root_folder)
    timeline = mp.CreateEmptyTimeline(tl_name)
    project.SetCurrentTimeline(timeline)
    timeline.SetStartTimecode("00:00:00:00")
    while timeline.GetTrackCount("video") < 2:
        timeline.AddTrack("video")
    tl_start = int(timeline.GetStartFrame())

    # Create lighting-chapter Color Groups from shotlist
    existing_groups = {g.GetName(): g for g in (project.GetColorGroupsList() or [])}
    color_groups = {}
    for s in shots:
        gname = s.get("color_group")
        if gname and gname not in color_groups:
            color_groups[gname] = existing_groups.get(gname) or project.AddColorGroup(gname)

    sid_to_group_name = {s["id"]: s.get("color_group", "") for s in shots}

    for s in shots:
        sid = s["id"]
        if sid not in clip_paths:
            continue
        item = by_path.get(str(clip_paths[sid].resolve()))
        if item is None:
            continue
        trim_nudge = float(s.get("trim_nudge", 0.0))
        trim_start = max(min_trim_sec, round(float(s["t0"]) - float(s.get("window_t0", s["t0"])) + trim_nudge, 4))
        start_f = int(round(trim_start * fps))
        rec_f0 = int(round(float(s["t0"]) * fps))
        rec_f1 = int(round(float(s["t1"]) * fps))
        end_f = start_f + max(1, rec_f1 - rec_f0) - 1

        added = mp.AppendToTimeline([{
            "mediaPoolItem": item,
            "startFrame": start_f,
            "endFrame": end_f,
            "mediaType": 1,
            "trackIndex": 1,
            "recordFrame": tl_start + rec_f0,
        }]) or []
        gname = sid_to_group_name.get(sid)
        if added and gname in color_groups and color_groups[gname] is not None:
            try:
                added[0].AssignToColorGroup(color_groups[gname])
            except Exception:
                pass
        timeline.AddMarker(rec_f0, "Orange" if s.get("vocal_role") == "lead" else "Blue", sid, s.get("lyric", "")[:60], 1)

    if ui_item is not None:
        mp.AppendToTimeline([{"mediaPoolItem": ui_item, "mediaType": 1, "trackIndex": 2, "recordFrame": tl_start}])
    if aud_item is not None:
        mp.AppendToTimeline([{"mediaPoolItem": aud_item, "mediaType": 2, "trackIndex": 1, "recordFrame": tl_start}])

    if args.apply_grade:
        project.RefreshLUTList()
        for ti in timeline.GetItemListInTrack("video", 1) or []:
            try:
                mpi = ti.GetMediaPoolItem()
                mpi.SetClipProperty("Super Scale", 2)
                mpi.SetClipProperty("SuperScaleNoiseReduction", 0.12)
                mpi.SetClipProperty("SuperScaleSharpness", 0.18)
                sid_guess = Path(mpi.GetClipProperty("File Path")).parent.name
                lut_rel = lut_map.get(sid_to_group_name.get(sid_guess, ""), args.default_lut)
                if lut_rel:
                    ti.SetLUT(1, lut_rel)
            except Exception:
                pass

    pm.SaveProject()
    print(f"Built timeline '{tl_name}' ({width}x{height} @ {fps} fps)", flush=True)

    if args.render_dir and args.render_name:
        out_dir = args.render_dir.expanduser().resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        project.DeleteAllRenderJobs()
        codec = args.codec or ("AV1YUV420_10_NVIDIA" if args.is_4k else "H264_NVIDIA")
        project.SetCurrentRenderFormatAndCodec("mp4", codec)
        bitrate = 60000 if args.is_4k else 24000
        project.SetRenderSettings({
            "SelectAllFrames": True,
            "TargetDir": str(out_dir),
            "CustomName": args.render_name,
            "FormatWidth": width,
            "FormatHeight": height,
            "FrameRate": fps,
            "VideoQuality": bitrate,
            "ExportAudio": True,
            "AudioCodec": "aac",
            "AudioBitRate": 320,
            "AudioSampleRate": 48000,
        })
        jid = project.AddRenderJob()
        t0 = time.time()
        project.StartRendering(jid)
        while project.IsRenderingInProgress():
            st = project.GetRenderJobStatus(jid)
            print(f"  Render: {st.get('CompletionPercentage', 0)}% ({time.time() - t0:.1f}s)...", flush=True)
            time.sleep(1.5)
        raw_out = out_dir / f"{args.render_name}.mp4"
        print(f"Rendered -> {raw_out} in {time.time() - t0:.1f}s", flush=True)

        if args.remux_aac_to:
            final_p = (root / args.remux_aac_to) if not args.remux_aac_to.is_absolute() else args.remux_aac_to
            final_p.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(raw_out), "-map", "0:v:0", "-map", "0:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart",
                str(final_p),
            ], check=True)
            print(f"Universal AAC+faststart master -> {final_p}", flush=True)


if __name__ == "__main__":
    main()
