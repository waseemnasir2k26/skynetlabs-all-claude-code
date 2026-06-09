import subprocess, sys, os
os.chdir(r"~/_vbuild")
POL=r"~/Videos/2026-05-29_claude-autopublish_POLISHED.mp4"
OUT=r"~/Videos/2026-05-29_claude-autopublish_FINAL.mp4"
CREAM="0xF5EFE1"; EMER="0x0E7C5A"; BLACK="0x1A1A1A"; GREY="0x6b6b6b"; MINT="0x8fe3c4"
ENC=["-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p","-r","60"]
def run(a,l):
    print("###",l); r=subprocess.run(a,stderr=subprocess.PIPE,text=True)
    if r.returncode!=0: print(r.stderr[-1600:]); sys.exit("FAIL "+l)
    print("ok")

# 1) HOOK 3s cream — purpose + save-hours benefit
hook_vf=(
 "drawtext=fontfile=arialbd.ttf:text='CLAUDE CODE  |  ON AUTOPILOT':fontcolor=%s:fontsize=44:x=(w-text_w)/2:y=300,"
 "drawtext=fontfile=impact.ttf:text='NO HUMAN TOUCHED':fontcolor=%s:fontsize=118:x=(w-text_w)/2:y=400,"
 "drawtext=fontfile=impact.ttf:text='THE KEYBOARD':fontcolor=%s:fontsize=118:x=(w-text_w)/2:y=535,"
 "drawtext=fontfile=arialbd.ttf:text='the setup that saves me 20+ hours every week':fontcolor=white:fontsize=44:box=1:boxcolor=%s:boxborderw=18:x=(w-text_w)/2:y=730,"
 "fade=t=in:st=0:d=0.3"%(EMER,BLACK,BLACK,EMER))
run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"color=c={CREAM}:s=1920x1080:d=3:r=60","-vf",hook_vf,*ENC,"-an","hook.mp4"],"hook")

# 2) OUTRO 4s emerald
outro_vf=(
 "drawtext=fontfile=impact.ttf:text='WANT THE BLUEPRINT?':fontcolor=%s:fontsize=98:x=(w-text_w)/2:y=300,"
 "drawtext=fontfile=arialbd.ttf:text='DM me one word':fontcolor=%s:fontsize=56:x=(w-text_w)/2:y=470,"
 "drawtext=fontfile=impact.ttf:text='P D F':fontcolor=%s:fontsize=180:x=(w-text_w)/2:y=560,"
 "drawtext=fontfile=arialbd.ttf:text='@skynetlabs':fontcolor=%s:fontsize=52:x=(w-text_w)/2:y=850,"
 "fade=t=in:st=0:d=0.3,fade=t=out:st=3.5:d=0.5"%(CREAM,MINT,CREAM,CREAM))
run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"color=c={EMER}:s=1920x1080:d=4:r=60","-vf",outro_vf,*ENC,"-an","outro.mp4"],"outro")

# 3) MAIN: top purpose-strap (rotating) + design PiP + chip strip + saves-hours callout
with open("fc_main.txt","w",encoding="utf-8") as f:
    f.write(
 "[1:v]scale=-1:620,format=yuva420p,pad=iw+16:ih+16:8:8:color=white,"
 "fade=t=in:st=30:d=0.3:alpha=1,fade=t=out:st=36.6:d=0.4:alpha=1[pip];"
 "[0:v][pip]overlay=x=W-w-60:y=380:eof_action=pass[v1];"
 # rotating TOP purpose-strap (Mike Chang style)
 "[v1]drawtext=fontfile=arialbd.ttf:text='AI RUNS MY WHOLE CONTENT PIPELINE':fontcolor=white:fontsize=42:box=1:boxcolor=%s:boxborderw=22:x=(w-text_w)/2:y=28:enable='between(t,0,40)',"
 "drawtext=fontfile=arialbd.ttf:text='IMAGES AND VIDEOS, ON AUTOPILOT':fontcolor=white:fontsize=42:box=1:boxcolor=%s:boxborderw=22:x=(w-text_w)/2:y=28:enable='between(t,40,62)',"
 "drawtext=fontfile=arialbd.ttf:text='PUBLISHED TO EVERY PLATFORM, LIVE':fontcolor=white:fontsize=42:box=1:boxcolor=%s:boxborderw=22:x=(w-text_w)/2:y=28:enable='between(t,62,106)',"
 # design PiP label
 "drawtext=fontfile=arialbd.ttf:text='GENERATED LIVE':fontcolor=white:fontsize=36:box=1:boxcolor=%s:boxborderw=10:x=w-360:y=335:enable='between(t,30,37)',"
 # publish chip strip
 "drawbox=x=0:y=ih-150:w=iw:h=150:color=black@0.6:t=fill:enable='between(t,63,74)',"
 "drawtext=fontfile=arialbd.ttf:text='PUBLISHED EVERYWHERE IN REAL-TIME':fontcolor=%s:fontsize=36:x=(w-text_w)/2:y=h-128:enable='between(t,63,74)',"
 "drawtext=fontfile=arialbd.ttf:text='PINTEREST   |   INSTAGRAM x3   |   FACEBOOK   |   GOOGLE BUSINESS':fontcolor=white:fontsize=46:x=(w-text_w)/2:y=h-80:enable='between(t,63,74)',"
 # saves-hours mid callout
 "drawtext=fontfile=impact.ttf:text='THIS SAVES 20+ HOURS':fontcolor=white:fontsize=82:box=1:boxcolor=%s:boxborderw=20:x=(w-text_w)/2:y=760:enable='between(t,79,86)',"
 "drawtext=fontfile=arialbd.ttf:text='EVERY SINGLE WEEK':fontcolor=%s:fontsize=46:box=1:boxcolor=%s:boxborderw=14:x=(w-text_w)/2:y=880:enable='between(t,79,86)'[vout]"
 %(EMER,EMER,EMER,EMER,MINT,EMER,MINT,BLACK))
run(["ffmpeg","-y","-loglevel","error","-i",POL,"-loop","1","-i","design.png","-filter_complex_script","fc_main.txt","-map","[vout]",*ENC,"-an","main_img.mp4"],"main_img")

# 4) concat
run(["ffmpeg","-y","-loglevel","error","-i","hook.mp4","-i","main_img.mp4","-i","outro.mp4","-filter_complex","[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]","-map","[v]",*ENC,"-an","silent.mp4"],"concat")

# 5) audio bed
with open("fc_aud.txt","w",encoding="utf-8") as f:
    f.write(
 "[0:a]adelay=5500|5500,apad,atrim=0:112.5,asetpts=PTS-STARTPTS,afade=t=in:d=0.3,asplit=2[vmix][vkey];"
 "[1:a]atrim=0:112.5,asetpts=PTS-STARTPTS,dynaudnorm=f=250:g=8,afade=t=in:d=0.8,afade=t=out:st=111:d=1.5,volume=0.28[bgm];"
 "[bgm][vkey]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=350[bgmduck];"
 "[vmix][bgmduck]amix=inputs=2:duration=longest:normalize=0,afade=t=out:st=111.8:d=0.7,aresample=44100[aout]")
run(["ffmpeg","-y","-loglevel","error","-i","voice_loud.wav","-stream_loop","1","-i","bgm.mp3","-filter_complex_script","fc_aud.txt","-map","[aout]","-c:a","aac","-b:a","192k","audio.m4a"],"audio")

# 6) mux
run(["ffmpeg","-y","-loglevel","error","-i","silent.mp4","-i","audio.m4a","-map","0:v","-map","1:a","-c:v","copy","-c:a","copy","-shortest","-movflags","+faststart",OUT],"mux")
print("DONE ->",OUT)
