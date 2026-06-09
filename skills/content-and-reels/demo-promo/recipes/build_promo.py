#!/usr/bin/env python3
"""
demo-promo build orchestrator (SkynetLabs).
Raw screen-recording -> branded landscape promo.
Edit CONFIG, then: python build_promo.py
Run from a WORKDIR that contains: impact.ttf, arialbd.ttf, bgm.mp3 (+ any insert PNGs).
Copy fonts/bgm in first (see SKILL.md). Requires ffmpeg, python, faster_whisper, ElevenLabs key.

Every value below is from the proven 2026-05-29 "claude-autopublish" build — change to taste.
"""
import subprocess, sys, os, json, urllib.request

# ============================== CONFIG ==============================
WORKDIR   = r"~/_vbuild"          # has impact.ttf, arialbd.ttf, bgm.mp3, insert pngs
RAW       = r"~/Videos/raw.mkv"   # source recording
POLISHED  = r"~/Videos/promo_POLISHED.mp4"
FINAL     = r"~/Videos/promo_FINAL.mp4"

# keeper segments [start,end] in seconds (dead air between them is dropped). Joined with a 0.5s dissolve.
SEGMENTS  = [(4, 70), (428, 468)]             # -> 66s + 40s
JOIN_XF   = 0.5                               # dissolve at each join

# brand
CREAM="0xF5EFE1"; EMER="0x0E7C5A"; MINT="0x8fe3c4"; BLACK="0x1A1A1A"; GREY="0x6b6b6b"
W,H,FPS = 1920,1080,60
ENC=["-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p","-r",str(FPS)]
GRADE="eq=brightness=0.05:contrast=1.08:saturation=0.95,colorbalance=rs=0.04:gs=0.02:bs=-0.02,unsharp=3:3:0.3"

# voiceover
EL_VOICE="onwK4e9ZLuTAKqWW03F9"   # Daniel UK. American alt: swap voice id.
VO_LEAD=2.5                        # seconds into the MAIN video before VO starts
VO_TEXT="""Watch this closely. No human is touching the keyboard.
...replace with your narration (~150 wpm; target words = (final_seconds-15))...
Follow at skynetlabs to see what it builds next."""

# cards
HOOK_DUR=3; OUTRO_DUR=4
HOOK = dict(eyebrow="CLAUDE CODE  |  ON AUTOPILOT",
            line1="NO HUMAN TOUCHED", line2="THE KEYBOARD",
            benefit="the setup that saves me 20+ hours every week")
OUTRO= dict(big="WANT THE BLUEPRINT?", small="DM me one word", word="P D F", handle="@skynetlabs")

# overlays on MAIN (times are MAIN-local seconds = VO_local + VO_LEAD)
# rotating top purpose-strap: (text, t_start, t_end)
STRAPS=[("AI RUNS MY WHOLE CONTENT PIPELINE", 0, 40),
        ("IMAGES AND VIDEOS, ON AUTOPILOT",  40, 62),
        ("PUBLISHED TO EVERY PLATFORM, LIVE",62,106)]
# image PiP inserts: (png, t_start, t_end, label)
PIPS=[("design.png", 30, 37, "GENERATED LIVE")]
# chip strip: (title, chips, t_start, t_end)
CHIP=("PUBLISHED EVERYWHERE IN REAL-TIME",
      "PINTEREST   |   INSTAGRAM x3   |   FACEBOOK   |   GOOGLE BUSINESS", 63, 74)
# benefit callout: (big, sub, t_start, t_end)
CALLOUT=("THIS SAVES 20+ HOURS", "EVERY SINGLE WEEK", 79, 86)

PHASES=["cut","vo","whisper","overlay","concat","audio","mux"]   # drop ones already done to iterate
# ===================================================================

os.chdir(WORKDIR)
def run(a,l):
    print("###",l); r=subprocess.run(a,stderr=subprocess.PIPE,text=True)
    if r.returncode!=0: print(r.stderr[-1800:]); sys.exit("FAIL "+l)
    print("ok")
def dur(f):
    return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
        "-of","default=noprint_wrappers=1:nokey=1",f],capture_output=True,text=True).stdout.strip())

# ---- 1) CUT + GRADE -> POLISHED (keeps original audio) ----
if "cut" in PHASES:
    parts=[]; v=[]; a=[]
    for i,(s,e) in enumerate(SEGMENTS):
        v.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS,{GRADE},format=yuv420p[v{i}]")
        a.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}]")
    fc=v+a
    # chain xfade/acrossfade across segments
    vlab=f"[v0]"; alab=f"[a0]"; off=0
    for i in range(1,len(SEGMENTS)):
        off+=(SEGMENTS[i-1][1]-SEGMENTS[i-1][0])-JOIN_XF
        fc.append(f"{vlab}[v{i}]xfade=transition=fade:duration={JOIN_XF}:offset={off}[vx{i}]"); vlab=f"[vx{i}]"
        fc.append(f"{alab}[a{i}]acrossfade=d={JOIN_XF}[ax{i}]"); alab=f"[ax{i}]"
    total=sum(e-s for s,e in SEGMENTS)-JOIN_XF*(len(SEGMENTS)-1)
    fc.append(f"{vlab}fade=t=in:d=0.4,fade=t=out:st={total-0.5}:d=0.5[v]")
    fc.append(f"{alab}afade=t=in:d=0.4,afade=t=out:st={total-0.5}:d=0.5[a]")
    open("fc_cut.txt","w",encoding="utf-8").write(";\n".join(fc))
    run(["ffmpeg","-y","-loglevel","error","-i",RAW,"-filter_complex_script","fc_cut.txt",
         "-map","[v]","-map","[a]",*ENC,"-c:a","aac","-b:a","192k","-movflags","+faststart",POLISHED],"cut+grade")
MAIN=dur(POLISHED) if os.path.exists(POLISHED) else sum(e-s for s,e in SEGMENTS)-JOIN_XF*(len(SEGMENTS)-1)
TOTAL=HOOK_DUR+MAIN+OUTRO_DUR
print(f"MAIN={MAIN:.2f}  TOTAL={TOTAL:.2f}")

# ---- 2) VO via ElevenLabs -> loudnorm stereo wav ----
if "vo" in PHASES:
    key=open(os.path.expanduser("~/.claude/secrets/elevenlabs.env")).read().split("=",1)[1].strip()
    body=json.dumps({"text":VO_TEXT,"model_id":"eleven_multilingual_v2",
        "voice_settings":{"stability":0.5,"similarity_boost":0.75,"style":0.0,"use_speaker_boost":True}}).encode()
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{EL_VOICE}",
        data=body,headers={"xi-api-key":key,"Content-Type":"application/json"})
    open("voice.mp3","wb").write(urllib.request.urlopen(req).read())
    run(["ffmpeg","-y","-loglevel","error","-i","voice.mp3",
         "-af","loudnorm=I=-15:TP=-1.5:LRA=11,aformat=channel_layouts=stereo:sample_rates=44100","voice_loud.wav"],"vo")

# ---- 3) whisper timestamps (print only; use to tune overlay times above) ----
if "whisper" in PHASES:
    try:
        from faster_whisper import WhisperModel
        segs,_=WhisperModel("small",device="cpu",compute_type="int8").transcribe("voice_loud.wav")
        print("=== VO segments (main_local = start + %.1f) ==="%VO_LEAD)
        for s in segs: print(f"{s.start:6.1f}-{s.end:6.1f}  {s.text.strip()}")
    except Exception as e: print("whisper skipped:",e)

# ---- helper: drawtext ----
def dt(text,font,size,color,x,y,box=None,bb=0,en=None):
    s=f"drawtext=fontfile={font}:text='{text}':fontcolor={color}:fontsize={size}:x={x}:y={y}"
    if box: s+=f":box=1:boxcolor={box}:boxborderw={bb}"
    if en: s+=f":enable='between(t,{en[0]},{en[1]})'"
    return s

# ---- 4) HOOK + OUTRO cards ----
if "overlay" in PHASES:
    hook_vf=",".join([
        dt(HOOK['eyebrow'],"arialbd.ttf",44,EMER,"(w-text_w)/2",300),
        dt(HOOK['line1'],"impact.ttf",118,BLACK,"(w-text_w)/2",400),
        dt(HOOK['line2'],"impact.ttf",118,BLACK,"(w-text_w)/2",535),
        dt(HOOK['benefit'],"arialbd.ttf",44,"white","(w-text_w)/2",730,box=EMER,bb=18),
        "fade=t=in:st=0:d=0.3"])
    run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"color=c={CREAM}:s={W}x{H}:d={HOOK_DUR}:r={FPS}",
         "-vf",hook_vf,*ENC,"-an","hook.mp4"],"hook")
    outro_vf=",".join([
        dt(OUTRO['big'],"impact.ttf",98,CREAM,"(w-text_w)/2",300),
        dt(OUTRO['small'],"arialbd.ttf",56,MINT,"(w-text_w)/2",470),
        dt(OUTRO['word'],"impact.ttf",180,CREAM,"(w-text_w)/2",560),
        dt(OUTRO['handle'],"arialbd.ttf",52,CREAM,"(w-text_w)/2",850),
        f"fade=t=in:st=0:d=0.3,fade=t=out:st={OUTRO_DUR-0.5}:d=0.5"])
    run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"color=c={EMER}:s={W}x{H}:d={OUTRO_DUR}:r={FPS}",
         "-vf",outro_vf,*ENC,"-an","outro.mp4"],"outro")

    # ---- MAIN overlays: PiP(s) + strap + chip + callout ----
    inputs=["-i",POLISHED]; idx=1; fc=[]; vlab="[0:v]"
    for png,ts,te,label in PIPS:
        inputs+=["-loop","1","-i",png]
        fc.append(f"[{idx}:v]scale=-1:620,format=yuva420p,pad=iw+16:ih+16:8:8:color=white,"
                  f"fade=t=in:st={ts}:d=0.3:alpha=1,fade=t=out:st={te-0.4}:d=0.4:alpha=1[pip{idx}]")
        fc.append(f"{vlab}[pip{idx}]overlay=x=W-w-60:y=380:eof_action=pass[ov{idx}]"); vlab=f"[ov{idx}]"
        idx+=1
    draws=[]
    for png,ts,te,label in PIPS:
        draws.append(dt(label,"arialbd.ttf",36,"white","w-360",335,box=EMER,bb=10,en=(ts,te)))
    for txt,ts,te in STRAPS:
        draws.append(dt(txt,"arialbd.ttf",42,"white","(w-text_w)/2",28,box=EMER,bb=22,en=(ts,te)))
    ct,cc,cs,ce=CHIP
    draws.append(f"drawbox=x=0:y=ih-150:w=iw:h=150:color=black@0.6:t=fill:enable='between(t,{cs},{ce})'")
    draws.append(dt(ct,"arialbd.ttf",36,MINT,"(w-text_w)/2","h-128",en=(cs,ce)))
    draws.append(dt(cc,"arialbd.ttf",46,"white","(w-text_w)/2","h-80",en=(cs,ce)))
    cb,csb,os_,oe=CALLOUT
    draws.append(dt(cb,"impact.ttf",82,"white","(w-text_w)/2",760,box=EMER,bb=20,en=(os_,oe)))
    draws.append(dt(csb,"arialbd.ttf",46,MINT,"(w-text_w)/2",880,box=BLACK,bb=14,en=(os_,oe)))
    fc.append(f"{vlab}"+",".join(draws)+"[vout]")
    open("fc_main.txt","w",encoding="utf-8").write(";\n".join(fc))
    run(["ffmpeg","-y","-loglevel","error",*inputs,"-filter_complex_script","fc_main.txt","-map","[vout]",*ENC,"-an","main_img.mp4"],"main_img")

# ---- 5) concat hook+main+outro (video only) ----
if "concat" in PHASES:
    run(["ffmpeg","-y","-loglevel","error","-i","hook.mp4","-i","main_img.mp4","-i","outro.mp4",
         "-filter_complex","[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]","-map","[v]",*ENC,"-an","silent.mp4"],"concat")

# ---- 6) audio bed: VO (delayed, padded, split) + looped dynaudnorm'd BGM, sidechain duck ----
if "audio" in PHASES:
    vo_off=int((HOOK_DUR+VO_LEAD)*1000)
    fc=(f"[0:a]adelay={vo_off}|{vo_off},apad,atrim=0:{TOTAL},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,asplit=2[vmix][vkey];"
        f"[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,dynaudnorm=f=250:g=8,afade=t=in:d=0.8,afade=t=out:st={TOTAL-1.5}:d=1.5,volume=0.28[bgm];"
        f"[bgm][vkey]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=350[bgmduck];"
        f"[vmix][bgmduck]amix=inputs=2:duration=longest:normalize=0,afade=t=out:st={TOTAL-0.7}:d=0.7,aresample=44100[aout]")
    open("fc_aud.txt","w",encoding="utf-8").write(fc)
    run(["ffmpeg","-y","-loglevel","error","-i","voice_loud.wav","-stream_loop","1","-i","bgm.mp3",
         "-filter_complex_script","fc_aud.txt","-map","[aout]","-c:a","aac","-b:a","192k","audio.m4a"],"audio")

# ---- 7) mux ----
if "mux" in PHASES:
    run(["ffmpeg","-y","-loglevel","error","-i","silent.mp4","-i","audio.m4a","-map","0:v","-map","1:a",
         "-c:v","copy","-c:a","copy","-shortest","-movflags","+faststart",FINAL],"mux")
    print("DONE ->",FINAL)
    print("VERIFY: ffprobe duration + volumedetect (intro/VO/callout/outro) + extract frames at each overlay beat.")
