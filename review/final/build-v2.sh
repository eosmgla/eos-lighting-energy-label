#!/usr/bin/env bash
# V2 50-second review edit per CLAUDE-EDIT-V2.md. Review only — not for publishing.
# 0–4.50 s: original hook footage (assets/new-footage/hook.mp4) from the first frame; flash at 4.29 s (frame 103).
# 4.50–50 s: render_v2.py (bloom of the existing flash -> illustrated burned/intact cutaway -> card, comparison,
#            label close-ups, QR scan matched into the real EOS page capture, lab gauges, two-logo closing).
# Audio: original seller call; Flow hook ambience + its own pop, reinforced with a synthesized dry crack and low thump;
#        synthesized whoosh / QR click / lab lead-in; owner-supplied Egyptian VO (assets/voiceover/vo-01..09.wav).
set -euo pipefail
cd "$(dirname "$0")"
R=../..
HOOK=$R/assets/new-footage/hook.mp4
VOD=$R/assets/voiceover
OUT=lamp-awareness-50s-edit-v2.mp4
T=$(mktemp -d)
ENC="-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 24"

ffmpeg -v error -y -i "$HOOK" -vf "select=eq(n\,107)" -vsync 0 -frames:v 1 "$T/hook_last.png"
ffmpeg -v error -y -i "$HOOK" -t 4.5 -an $ENC "$T/hook.mp4"
python3 render_v2.py "$R" page-capture-eos-7839.png "$T/hook_last.png" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - $ENC "$T/rest.mp4"
printf "file '%s'\n" "$T/hook.mp4" "$T/rest.mp4" > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -c copy "$T/v.mp4"

ST="aformat=sample_rates=48000:channel_layouts=stereo"
ms() { python3 -c "print(int(round($1*1000)))"; }
# --- VO (placements must match VO{} in render_v2.py) ---
VO_LIST="01:4.95 07:7.05 02:11.75 03:15.35 08:20.30 04:23.40 09:28.50 05:35.80 06:43.00"
for e in $VO_LIST; do n=${e%%:*}; at=${e##*:}; m=$(ms $at)
  ffmpeg -v error -y -i "$VOD/vo-$n.wav" -af "$ST,afade=t=in:d=0.01,loudnorm=I=-16:TP=-2,aresample=48000,adelay=$m|$m" "$T/vo$n.wav"; done
# --- hook: seller call (dips under the pop, never cut mid-word), Flow ambience + Flow's own pop ---
ffmpeg -v error -y -i $R/videoplayback.m4a -af "$ST,loudnorm=I=-16:TP=-2,aresample=48000,atrim=0:5.2,asetpts=N/SR/TB,\
volume='if(between(t\,4.26\,4.46)\,0.5\,if(lt(t\,4.84)\,1\,if(lt(t\,4.98)\,1-(t-4.84)/0.14\,0)))':eval=frame" "$T/call.wav"
ffmpeg -v error -y -i "$HOOK" -vn -af "$ST,atrim=0:4.75,asetpts=N/SR/TB,volume='if(lt(t\,4.27)\,0.35\,1.0)':eval=frame,afade=t=out:st=4.5:d=0.25" "$T/flow.wav"
ffmpeg -v error -y -i "$HOOK" -vn -af "$ST,atrim=0.3:1.9,asetpts=N/SR/TB,volume=0.28,afade=t=in:d=0.15,afade=t=out:st=0.9:d=0.7,adelay=4600|4600" "$T/amb.wav"
# --- synthesized sfx ---
ffmpeg -v error -y -f lavfi -i "aevalsrc='exp(-t*95)*(random(0)*2-1)':s=48000:d=0.14" -af "highpass=f=1800,volume=0.9,$ST,adelay=$(ms 4.29)|$(ms 4.29)" "$T/crack.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='sin(2*PI*(62-50*t)*t)*exp(-t*13)':s=48000:d=0.4" -af "lowpass=f=220,volume=0.9,$ST,adelay=$(ms 4.29)|$(ms 4.29)" "$T/thump.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='(random(0)*2-1)*pow(sin(PI*t/0.42)\,2)':s=48000:d=0.42" -af "highpass=f=900,lowpass=f=7000,volume=0.16,$ST,adelay=$(ms 6.02)|$(ms 6.02)" "$T/whoosh.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='sin(2*PI*3000*t)*exp(-t*260)':s=48000:d=0.06" -af "volume=0.3,$ST,adelay=$(ms 29.0)|$(ms 29.0)" "$T/click.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='(0.5*sin(2*PI*110*t)+0.25*sin(2*PI*220*t))*sin(PI*t/1.3)':s=48000:d=1.3" -af "volume=0.07,$ST,adelay=$(ms 34.8)|$(ms 34.8)" "$T/hum.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='sin(2*PI*1320*t)*exp(-t*14)':s=48000:d=0.35" -af "volume=0.12,$ST,adelay=$(ms 35.3)|$(ms 35.3)" "$T/beep.wav"

ins=""; refs=""; i=0
for f in call flow amb crack thump whoosh click hum beep vo01 vo07 vo02 vo03 vo08 vo04 vo09 vo05 vo06; do ins="$ins -i $T/$f.wav"; refs="$refs[$i:a]"; i=$((i+1)); done
ffmpeg -v error -y $ins -filter_complex "anullsrc=r=48000:cl=stereo,atrim=0:50[z];[z]${refs}amix=inputs=$((i+1)):normalize=0:duration=first,\
aresample=192000,alimiter=limit=0.79:level=false,aresample=48000,apad=whole_dur=50,atrim=0:50[a]" -map "[a]" -c:a pcm_s16le "$T/mix.wav"

ffmpeg -v error -y -i "$T/v.mp4" -i "$T/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 50 -movflags +faststart "$OUT"
rm -rf "$T"
echo built $OUT
