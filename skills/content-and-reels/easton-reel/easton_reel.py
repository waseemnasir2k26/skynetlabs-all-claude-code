#!/usr/bin/env python3
"""
easton_reel.py — turn a raw vertical talking-head clip into an "Easton"
finance-bro style reel: kinetic ONE-WORD red-serif punch captions snapped to
speech, cinematic crushed-black grade, 9:16 1080x1920, NVENC (libx264 fallback).

Pipeline:
  1. faster-whisper transcribe -> word-level timestamps
  2. build .ass : one word per beat, big red Times-Bold, red glow, scale-punch
  3. ffmpeg : cover-crop 9:16 -> grade -> burn .ass -> encode

Usage:
  python easton_reel.py INPUT.mp4 [-o OUT.mp4] [--model small] [--size 110]
                        [--style red|yellow] [--no-grade] [--keep]
                        [--marginv 430] [--upper]   # upper = caption in top third

Requires: faster-whisper, ffmpeg on PATH, Times New Roman / Arial Bold fonts.
"""
import argparse, os, subprocess, sys, tempfile, shutil

# ---- ASS colour is &HAABBGGRR (alpha,blue,green,red), 00 alpha = opaque ----
STYLES = {
    # bright red fill, darker-red glow border  (the Easton look)
    "red":    dict(font="Times New Roman", primary="&H000000FF&",
                   outline="&H000022AA&", border=4, blur=9, bold=-1),
    # CapCut-style yellow sans (the b-roll / CTA lines)
    "yellow": dict(font="Arial",           primary="&H0000F2FF&",
                   outline="&H00000000&",  border=5, blur=0, bold=-1),
}


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr[-3000:] + "\n")
        raise SystemExit(f"FAILED: {' '.join(cmd[:4])} ...")
    return p


def ts(sec):
    cs = int(round(sec * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def text_words(text, dur, lead=0.25):
    """Manual caption mode: split script into one-word-per-beat, evenly spaced.
    Use '|' in the text to insert a longer hold (a beat pause)."""
    toks = [t for t in text.replace("|", " | ").split() if t]
    beats = [t for t in toks if t != "|"]
    if not beats:
        raise SystemExit("--text had no words.")
    span = max(dur - lead - 0.2, 0.5)
    slice_ = span / len(beats)
    out, i = [], 0
    for t in toks:
        if t == "|":
            continue
        s = lead + i * slice_
        out.append((s, s + slice_, t))
        i += 1
    return out


def has_audio(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a",
                        "-show_entries", "stream=codec_name", "-of",
                        "default=nk=1:nw=1", path], capture_output=True, text=True)
    return bool(p.stdout.strip())


def transcribe(path, model_name):
    from faster_whisper import WhisperModel
    print(f"[1/3] transcribe ({model_name}) ...", flush=True)
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(path, word_timestamps=True, vad_filter=True)
    words = []
    for s in segs:
        for w in (s.words or []):
            t = w.word.strip()
            if t:
                words.append((w.start, w.end, t))
    if not words:
        raise SystemExit("No speech detected — nothing to caption.")
    print(f"      {len(words)} words")
    return words


def build_ass(words, st, size, marginv, upper, dur):
    align = 8 if upper else 2          # 8=top-centre, 2=bottom-centre
    mv = marginv if upper else 230
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: E,{st['font']},{size},{st['primary']},{st['outline']},&H64000000&,{st['bold']},0,1,{st['border']},0,{align},60,60,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    n = len(words)
    for i, (a, b, txt) in enumerate(words):
        start = a
        end = words[i + 1][0] if i + 1 < n else min(b + 0.35, dur)  # hold to next word
        if end <= start:
            end = start + 0.12
        txt = txt.strip(" .,!?;:\"()[]—-").replace("{", "(").replace("}", ")").upper()
        if not txt:
            continue
        blur = f"\\blur{st['blur']}" if st["blur"] else ""
        # punch: fade + scale 78->100 in 90ms
        eff = (f"{{\\fad(20,40){blur}\\fscx78\\fscy78"
               f"\\t(0,90,\\fscx100\\fscy100)}}")
        lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},E,,0,0,0,,{eff}{txt}")
    return head + "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--out")
    ap.add_argument("--text", help="manual caption script (skips transcription); "
                    "one word per beat, '|' = pause. Use for silent b-roll/timelapse.")
    ap.add_argument("--model", default="small")        # tiny/base/small/medium
    ap.add_argument("--size", type=int, default=110)
    ap.add_argument("--style", default="red", choices=list(STYLES))
    ap.add_argument("--marginv", type=int, default=430)
    ap.add_argument("--upper", action="store_true",
                    help="place caption in upper third (Easton default)")
    ap.add_argument("--no-grade", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep the .ass file")
    a = ap.parse_args()

    inp = os.path.abspath(a.input)
    if not os.path.exists(inp):
        raise SystemExit(f"not found: {inp}")
    out = a.out or os.path.splitext(inp)[0] + "_easton.mp4"
    out = os.path.abspath(out)

    # duration
    dur = float(run(["ffprobe", "-v", "error", "-show_entries",
                      "format=duration", "-of",
                      "default=nk=1:nw=1", inp]).stdout.strip())

    if a.text:
        print("[1/3] manual caption mode (no transcription)")
        words = text_words(a.text, dur)
    else:
        words = transcribe(inp, a.model)
    ass = build_ass(words, STYLES[a.style], a.size, a.marginv,
                    a.upper or a.style == "red", dur)

    ass_path = os.path.splitext(out)[0] + ".ass"
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(ass)
    print(f"[2/3] captions -> {os.path.basename(ass_path)}")

    # ---- filter chain : cover-crop 9:16 -> grade -> burn subs ----
    fdir = ass_path.replace("\\", "/")
    fdir = fdir.replace(":", "\\:")            # escape windows drive colon for ffmpeg
    vf = ["scale=1080:1920:force_original_aspect_ratio=increase",
          "crop=1080:1920"]
    if not a.no_grade:
        # crushed blacks, warm key, teal shadow, light contrast
        vf.append("eq=contrast=1.10:saturation=1.06:brightness=-0.02")
        vf.append("curves=b='0/0.03 0.5/0.47 1/0.97':r='0/0 0.5/0.53 1/1'")
    vf.append(f"subtitles='{fdir}'")
    vfs = ",".join(vf)

    aud = (["-c:a", "aac", "-b:a", "160k"] if has_audio(inp) else ["-an"])
    # force yuv420p — filters (eq/curves/subtitles) can promote to yuv444p,
    # which Windows Media Player / Photos refuse (0x80004005 unsupported encoding)
    base = ["ffmpeg", "-y", "-i", inp, "-vf", vfs, "-pix_fmt", "yuv420p",
            *aud, "-movflags", "+faststart"]
    nv = base + ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21", out]
    x264 = base + ["-c:v", "libx264", "-preset", "medium", "-crf", "20", out]

    print("[3/3] render (nvenc) ...", flush=True)
    p = subprocess.run(nv, capture_output=True, text=True)
    if p.returncode != 0:
        print("      nvenc failed -> libx264 fallback")
        run(x264)
    if not a.keep:
        os.remove(ass_path)
    print(f"\nDONE -> {out}")


if __name__ == "__main__":
    main()
