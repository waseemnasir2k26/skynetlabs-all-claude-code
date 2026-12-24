#!/usr/bin/env bash
# comment-bait-reel engine — "Comment X for the links" lead-magnet reel
# Format: [b-roll + POV caption] -> [black + "Watch this" + real YouTube card] xN -> CTA
set -euo pipefail
cd "$(dirname "$0")"
WD=$(pwd -W 2>/dev/null || pwd)   # windows-style path for Chrome file:// URLs

OUT="reel.mp4"
SILENT="reel_silent.mp4"
MUSIC="music.m4a"                  # extracted from the reference reel
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
W=720; H=1280; FPS=30
FBLK="fonts/ariblk.ttf"; FBLD="fonts/arialbd.ttf"; FREG="fonts/arial.ttf"
# Font files are not shipped. Copy them once from the system font folder into the
# relative, colon-free fonts/ dir that ffmpeg needs (see SKILL.md, ffmpeg gotchas).
mkdir -p fonts
SYSFONTS="$(cygpath -u "${WINDIR:-C:\\Windows}" 2>/dev/null || echo /c/Windows)/Fonts"
for f in ariblk.ttf arialbd.ttf arial.ttf; do
  [ -f "fonts/$f" ] && continue
  if [ -f "$SYSFONTS/$f" ]; then cp "$SYSFONTS/$f" "fonts/$f"
  else echo "[x] fonts/$f missing and not in $SYSFONTS - put any .ttf at fonts/$f" >&2; exit 1; fi
done
mkdir -p segments thumbs
rm -f segments/*.mp4 segments/list.txt thumbs/card*.png thumbs/card*.html "$OUT" "$SILENT"
ENC="-y -c:v libx264 -pix_fmt yuv420p -r $FPS -g 60 -profile:v high -preset medium -crf 18 -an"
GRADE="eq=contrast=1.07:saturation=1.12:brightness=-0.015,vignette=PI/5"
FLASH="fade=t=in:st=0:d=0.07:color=white"
CHROME_PROFILE=$(mktemp -d)

pov() { echo "drawbox=x=0:y=72:w=$W:h=120:color=black@0.62:t=fill,drawtext=fontfile=$FBLD:text='$1':fontcolor=white:fontsize=34:shadowcolor=black@0.9:shadowx=2:shadowy=2:x=(w-text_w)/2:y=110"; }

# ======================= B-ROLL (creator only) =======================
# All three beats use the clean creator talking-head window (~26-30s), varied
# second + zoom — the reference reused ONE creator shot across all POV beats too.
# zoom helper baked inline: crop=W/z:H/z centered, then rescale.

# S1 HOOK : 26.2s, no zoom
ffmpeg -hide_banner -loglevel error -ss 26.2 -t 1.7 -i "../me-intro_then_aristotle.mp4" \
  -vf "scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,$GRADE,$(pov 'POV\: you are scared AI will replace you'),$FLASH,format=yuv420p" \
  $ENC segments/s1.mp4

# S2 : 27.9s, zoom 1.15
ffmpeg -hide_banner -loglevel error -ss 27.9 -t 1.7 -i "../me-intro_then_aristotle.mp4" \
  -vf "scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,crop=626:1113:47:83,scale=$W:$H,$GRADE,$(pov 'POV\: you want to learn Claude'),$FLASH,format=yuv420p" \
  $ENC segments/s2.mp4

# S3 : 26.2s, zoom 1.28 (tight = visually distinct from S1)
ffmpeg -hide_banner -loglevel error -ss 26.2 -t 1.7 -i "../me-intro_then_aristotle.mp4" \
  -vf "scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,crop=562:1000:79:140,scale=$W:$H,$GRADE,$(pov 'POV\: you want to build with AI'),$FLASH,format=yuv420p" \
  $ENC segments/s3.mp4

# ======================= THUMBNAIL CARDS (HTML + headless Chrome) =======================
# gen_card OUTPNG THUMBFILE TITLE CHANNEL AV_INITIAL AV_COLOR
gen_card() {
  local out="$1" thumb="$2" title="$3" chan="$4" avi="$5" avc="$6"
  local html="${out%.png}.html"
  cat > "$html" <<EOF
<!doctype html><meta charset="utf8">
<style>
*{margin:0;box-sizing:border-box;font-family:'Segoe UI',Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased}
body{width:720px;height:1280px;background:#000;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center}
.wt{font-size:60px;font-weight:800;letter-spacing:-1.5px;margin-bottom:56px}
.card{width:634px}
.thumb{width:634px;height:357px;border-radius:24px;background-size:cover;background-position:center;
  box-shadow:0 24px 70px rgba(0,0,0,.65);border:1px solid rgba(255,255,255,.06)}
.row{display:flex;gap:18px;margin-top:28px;align-items:flex-start}
.av{width:62px;height:62px;border-radius:50%;flex:0 0 62px;display:flex;align-items:center;
  justify-content:center;font-weight:800;font-size:30px;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.4)}
.meta{flex:1;min-width:0;padding-top:2px}
.title{font-size:31px;font-weight:700;line-height:1.26;display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden}
.chan{font-size:25px;color:#9aa0a6;margin-top:10px;display:flex;align-items:center;gap:12px}
.ply{width:28px;height:20px;background:#FF0000;border-radius:6px;position:relative;display:inline-block}
.ply::after{content:'';position:absolute;left:10px;top:5px;border-left:9px solid #fff;
  border-top:5px solid transparent;border-bottom:5px solid transparent}
</style><body>
<div class="wt">Watch this</div>
<div class="card">
  <div class="thumb" style="background-image:url('file:///$WD/$thumb')"></div>
  <div class="row">
    <div class="av" style="background:$avc">$avi</div>
    <div class="meta">
      <div class="title">$title</div>
      <div class="chan">$chan <span class="ply"></span></div>
    </div>
  </div>
</div></body>
EOF
  "$CHROME" --headless=new --disable-gpu --no-sandbox --user-data-dir="$CHROME_PROFILE" \
    --hide-scrollbars --force-device-scale-factor=2 --window-size=720,1280 \
    --default-background-color=000000ff --screenshot="$WD/$out" "file:///$WD/$html" >/dev/null 2>&1
}

gen_card thumbs/card1.png thumbs/rRrBbyv3ChM.jpg "FULL Claude Tutorial for Beginners 2026 (Become a PRO)" "AI Foundations" "A" "#E8A33D"
gen_card thumbs/card2.png thumbs/XuSFUvUdvQA.jpg "Anthropic's 7-Hour Claude Code Course in 27 Minutes" "David Ondrej" "D" "#5865F2"
gen_card thumbs/card3.png thumbs/gh2_PhgZGsM.jpg "Claude Code for Beginners — Full Course" "freeCodeCamp.org" "f" "#2EBD59"

# card png -> 2.0s segment w/ gentle zoom-in + white flash-cut
card_seg() {
  ffmpeg -hide_banner -loglevel error -loop 1 -i "$1" \
    -vf "scale=1440:2560,zoompan=z='min(zoom+0.0009,1.10)':d=60:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=${W}x${H}:fps=$FPS,$FLASH,format=yuv420p" \
    -frames:v 60 $ENC "$2"
}
card_seg thumbs/card1.png segments/t1.mp4
card_seg thumbs/card2.png segments/t2.mp4
card_seg thumbs/card3.png segments/t3.mp4

# ======================= CTA =======================
ffmpeg -hide_banner -loglevel error -f lavfi -i "color=c=black:s=${W}x${H}:d=3.3" \
  -vf "drawtext=fontfile=$FBLK:text='Comment \"CLAUDE\"':fontcolor=white:fontsize=60:x=(w-text_w)/2:y=500:alpha='if(lt(t,0.3),t/0.3,1)',\
drawtext=fontfile=$FBLK:text='It\'\\''s free':fontcolor=0xE8A33D:fontsize=52:x=(w-text_w)/2:y=590:alpha='if(lt(t,0.6),max(0\,(t-0.3)/0.3),1)',\
drawtext=fontfile=$FREG:text='I\'\\''ll DM you the full link list':fontcolor=0xE0E0E0:fontsize=28:x=(w-text_w)/2:y=672:alpha='if(lt(t,0.8),max(0\,(t-0.5)/0.3),1)',\
drawtext=fontfile=$FBLD:text='comment below':fontcolor=white:fontsize=30:x=(w-text_w)/2:y=772:alpha='if(lt(t,1.0),max(0\,(t-0.7)/0.3),0.45+0.55*abs(sin(2*PI*(t-1)/1.2)))',\
drawtext=fontfile=$FBLD:text='↓':fontcolor=white:fontsize=40:x=(w-text_w)/2:y=816:alpha='0.45+0.55*abs(sin(2*PI*(t-1)/1.2))',\
format=yuv420p" \
  $ENC segments/cta.mp4

# ======================= CONCAT + MUSIC =======================
printf "file '%s'\n" s1.mp4 t1.mp4 s2.mp4 t2.mp4 s3.mp4 t3.mp4 cta.mp4 > segments/list.txt
ffmpeg -hide_banner -loglevel error -f concat -safe 0 -y -i segments/list.txt -c copy "$SILENT"

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SILENT")
if [ -f "$MUSIC" ]; then
  FADE=$(awk "BEGIN{printf \"%.2f\", $DUR-0.6}")
  ffmpeg -hide_banner -loglevel error -i "$SILENT" -i "$MUSIC" \
    -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k \
    -af "afade=t=out:st=${FADE}:d=0.6" -shortest -y "$OUT"
  echo "BUILT (with reference music): $OUT"
else
  cp "$SILENT" "$OUT"; echo "BUILT (silent, no $MUSIC found): $OUT"
fi
rm -rf "$CHROME_PROFILE"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
