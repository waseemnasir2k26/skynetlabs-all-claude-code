#!/usr/bin/env python3
"""
cinematic-reel :: build_cut.py
Single-pass cinematic cut from one source clip. Config-driven, reusable.

  python build_cut.py reel.config.json

Design rules (learned the hard way -- see references/pipeline-notes.md):
  * ALL drawtext overlays chained into ONE -filter_complex => ONE encode (never N serial passes).
  * Encoder "auto": try h264_nvenc, fall back to libx264 if the driver/API is too old.
  * Audio forced to 48kHz STEREO; single-pass loudnorm (two-pass + looped BGM hangs).
  * Fonts referenced relative to fonts_dir; ffmpeg runs with cwd = config dir.

CONFIG (JSON) -- only "source" + "overlays" are required, everything else has defaults:
{
  "source": "source/clip.mp4",
  "output": "renders/cut.mp4",
  "width": 1080, "height": 1920, "fps": 30,
  "grade": "eq=brightness=0.05:contrast=1.07:saturation=1.10,colortemperature=temperature=6800:mix=0.55",
  "fonts_dir": "assets/fonts",
  "encoder": "auto",                      // auto | nvenc | libx264
  "overlays": [
    {"text":"GOLDEN HOUR","color":"0xF7E043","size":90,"y":0.18,"t_in":112.3,"hold":4.5,
     "font":"impact.ttf","fade_in":0.5,"fade_out":0.8}
  ],
  "audio": {                              // omit entire block for source-audio passthrough / silent
    "vo": "audio/vo.mp3",                 // optional voiceover, plays from t=0
    "bgm": "audio/bgm.mp3",               // optional music, loops to fill
    "vo_under_vol": 0.16, "bgm_after_vol": 0.30, "vo_handoff": 62,
    "loudness_I": -14, "loudness_LRA": 7, "loudness_TP": -1.5
  }
}
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def probe_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True,
    )
    return float(r.stdout.strip())


def nvenc_ok():
    """h264_nvenc present AND driver new enough (a 1-frame test encode)."""
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True)
    if "h264_nvenc" not in enc.stdout:
        return False
    test = subprocess.run(
        ["ffmpeg", "-hide_banner", "-y", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=0.1",
         "-c:v", "h264_nvenc", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    return test.returncode == 0


def system_font_dirs():
    if sys.platform.startswith("win"):
        root = os.environ.get("WINDIR") or os.environ.get("SystemRoot") or r"C:\Windows"
        return [Path(root) / "Fonts"]
    if sys.platform == "darwin":
        return [Path("/System/Library/Fonts/Supplemental"), Path("/Library/Fonts"),
                Path.home() / "Library/Fonts"]
    return [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".fonts"]


def ensure_font(fonts_path, name):
    """Font files are not shipped with this skill. Copy the named font from the
    system font folder into the project-local fonts dir (relative, colon-free
    path for ffmpeg) the first time it is needed."""
    target = fonts_path / name
    if target.is_file():
        return
    for d in system_font_dirs():
        if not d.is_dir():
            continue
        hits = [p for p in d.rglob("*") if p.is_file() and p.name.lower() == name.lower()]
        if hits:
            fonts_path.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(hits[0], target)
            print(f"[font] copied {hits[0]} -> {target}")
            return
    sys.exit(f"[x] font '{name}' not found in {fonts_path} or the system font folders. "
             f"Put any .ttf there and name it in the overlay's \"font\" field.")


def drawtext(ov, font_path):
    fi = ov.get("fade_in", 0.5)
    fo = ov.get("fade_out", 0.8)
    t_in = ov["t_in"]
    end_hold = t_in + fi + ov["hold"]
    end_full = end_hold + fo
    # commas escaped \, so they don't break the filter chain
    alpha = (
        f"if(lt(t\\,{t_in})\\,0\\,"
        f"if(lt(t\\,{t_in+fi})\\,(t-{t_in})/{fi}\\,"
        f"if(lt(t\\,{end_hold})\\,1\\,"
        f"if(lt(t\\,{end_full})\\,({end_full}-t)/{fo}\\,0))))"
    )
    text = str(ov["text"]).replace("'", "’")  # avoid quote-escaping pain
    return (
        f"drawtext=fontfile={font_path}:text='{text}'"
        f":fontcolor={ov.get('color','white')}:fontsize={ov.get('size',80)}"
        f":x=(w-text_w)/2:y=h*{ov.get('y',0.18)}:bordercolor=black:borderw={ov.get('borderw',4)}"
        f":alpha='{alpha}'"
    )


def main():
    if len(sys.argv) < 2:
        print("usage: python build_cut.py reel.config.json"); sys.exit(2)
    cfg_path = Path(sys.argv[1]).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    root = cfg_path.parent

    src = (root / cfg["source"]).resolve()
    out = (root / cfg.get("output", "renders/cut.mp4")).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    W, H, FPS = cfg.get("width", 1080), cfg.get("height", 1920), cfg.get("fps", 30)
    fonts_dir = cfg.get("fonts_dir", "assets/fonts")
    grade = cfg.get("grade", "eq=brightness=0.04:contrast=1.06:saturation=1.08")
    dur = cfg.get("duration") or probe_duration(src)

    # --- video chain ---
    vf = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{grade}"
    for ov in cfg.get("overlays", []):
        font_name = ov.get('font', 'impact.ttf')
        ensure_font(root / fonts_dir, font_name)
        font_path = f"{fonts_dir}/{font_name}"
        vf += "," + drawtext(ov, font_path)
    vf += "[v]"

    inputs = ["-i", str(src)]
    maps = ["-map", "[v]"]
    filter_complex = vf
    audio = cfg.get("audio")
    acodec = []

    if audio and (audio.get("vo") or audio.get("bgm")):
        I = audio.get("loudness_I", -14); LRA = audio.get("loudness_LRA", 7); TP = audio.get("loudness_TP", -1.5)
        ln = f"loudnorm=I={I}:LRA={LRA}:TP={TP},aresample=48000,aformat=channel_layouts=stereo:sample_rates=48000"
        idx = 1
        parts = []
        mix_labels = []
        if audio.get("vo"):
            inputs += ["-i", str((root / audio["vo"]).resolve())]
            parts.append(f"[{idx}:a]volume=1.0,apad=pad_dur=200[vo]")
            mix_labels.append("[vo]")
            vo_idx = idx; idx += 1
        if audio.get("bgm"):
            inputs += ["-stream_loop", "-1", "-i", str((root / audio["bgm"]).resolve())]
            handoff = audio.get("vo_handoff", 62)
            under = audio.get("vo_under_vol", 0.16)
            after = audio.get("bgm_after_vol", 0.30)
            if audio.get("vo"):
                parts.append(f"[{idx}:a]volume={under},afade=t=in:st=0:d=2,afade=t=out:st={dur-3}:d=3[bl]")
                parts.append(f"[{idx}:a]volume={after},afade=t=in:st={handoff}:d=4,afade=t=out:st={dur-3}:d=3[bh]")
                mix_labels += ["[bl]", "[bh]"]
            else:
                parts.append(f"[{idx}:a]volume={after},afade=t=in:st=0:d=2,afade=t=out:st={dur-3}:d=3[bh]")
                mix_labels.append("[bh]")
            idx += 1
        n = len(mix_labels)
        amix = "".join(mix_labels) + f"amix=inputs={n}:duration=longest:dropout_transition=0:normalize=0,alimiter=limit=0.93,{ln}[a]"
        filter_complex += ";" + ";".join(parts) + ";" + amix
        maps += ["-map", "[a]"]
        acodec = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

    # --- encoder selection (auto-fallback) ---
    want = cfg.get("encoder", "auto")
    use_nvenc = (want == "nvenc") or (want == "auto" and nvenc_ok())

    def vcodec(nv):
        if nv:
            return ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr",
                    "-cq", "19", "-b:v", "12M", "-maxrate", "20M", "-bufsize", "24M",
                    "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS)]
        return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS)]

    def run(nv):
        cmd = (["ffmpeg", "-y"] + inputs + ["-filter_complex", filter_complex]
               + maps + vcodec(nv) + acodec + ["-movflags", "+faststart", "-shortest", str(out)])
        print(f"=== render ({'nvenc' if nv else 'libx264'}) ===")
        return subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)

    r = run(use_nvenc)
    if r.returncode != 0 and use_nvenc:
        print("nvenc failed, falling back to libx264. tail:\n", r.stderr[-800:])
        r = run(False)
    if r.returncode != 0:
        print("FFMPEG FAILED. tail:\n", r.stderr[-2500:]); sys.exit(1)

    print("OK ->", out)
    subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                    "format=duration,size:stream=codec_name,width,height,channels,sample_rate",
                    "-of", "default=noprint_wrappers=1", str(out)])


if __name__ == "__main__":
    main()
