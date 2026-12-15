#!/usr/bin/env bash
# V3 + Flow clip 98, 50 s, per the latest update of CLAUDE-EDIT-V3-STORY.md. Review only — not for publishing.
# 0–5.083 s : original hook (assets/new-footage/hook.mp4 frames 0–121), seller call + pop unchanged.
# 5.083–50 s: render_v3_flow.py (macro burned→new bulb, cuts from assets/new-footage/flow-98.mp4 built by
#              flow_inserts.py with the original label tracked onto the box, product QR → real EOS page capture,
#              end card: Ministry right, EOS left, two text lines, small original label, EOS QR).
# Flow audio is muted. Narration identical to build-v3.sh.
# Narration: assets/voiceover/v3/lamp_energy_card_vo.wav only, cut at its own pauses, no speed change.
set -euo pipefail
cd "$(dirname "$0")"
R=../..
HOOK=$R/assets/new-footage/hook.mp4
VO=$R/assets/voiceover/v3/lamp_energy_card_vo.wav
OUT=${OUT:-lamp-awareness-50s-v3-flow.mp4}
T=$(mktemp -d)
ENC="-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 24"

mkdir -p "$T/cart"
ffmpeg -v error -y -i "$HOOK" -vf "select=between(n\,2\,48)" -vsync 0 -start_number 2 "$T/cart/%03d.png"
ffmpeg -v error -y -i "$HOOK" -frames:v 122 -an $ENC "$T/hook.mp4"
python3 flow_inserts.py "$R" flow98-tracks "$T/ins"      # MOTION=1 in the environment switches on the motion layer
python3 render_v3_flow.py "$R" page-capture-eos-7839.png "$T/cart" "$T/ins" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - $ENC "$T/rest.mp4"
printf "file '%s'\n" "$T/hook.mp4" "$T/rest.mp4" > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -c copy "$T/v.mp4"

ST="aformat=sample_rates=48000:channel_layouts=stereo"
ms() { python3 -c "print(int(round(($1)*1000)))"; }
# --- narration: segment = src_start src_end src_first_word out_first_word (must match VO{} in render_v3.py) ---
ffmpeg -v error -y -i "$VO" -af "$ST,loudnorm=I=-16:TP=-2,aresample=48000" "$T/vo_n.wav"
SEGS="A:0.00:5.40:0.00:4.95 B:5.78:12.40:5.89:11.00 C:12.70:19.20:12.82:18.60 D:19.35:27.95:19.47:25.60 E:28.05:35.30:28.22:35.00 F:35.42:38.43:35.60:43.50"
for e in $SEGS; do IFS=: read n a b w o <<<"$e"
  d=$(python3 -c "print(round($b-$a,3))"); st=$(ms "$o-($w-$a)")
  ffmpeg -v error -y -i "$T/vo_n.wav" -af "atrim=$a:$b,asetpts=N/SR/TB,afade=t=in:d=0.02,afade=t=out:st=$(python3 -c "print($d-0.06)"):d=0.06,adelay=$st|$st" "$T/vo$n.wav"; done
# --- hook audio (same as V2): seller call, Flow ambience + Flow pop, reinforced crack/thump ---
ffmpeg -v error -y -i $R/videoplayback.m4a -af "$ST,loudnorm=I=-16:TP=-2,aresample=48000,atrim=0:5.2,asetpts=N/SR/TB,\
volume='if(between(t\,4.26\,4.46)\,0.5\,if(lt(t\,4.84)\,1\,if(lt(t\,4.98)\,1-(t-4.84)/0.14\,0)))':eval=frame" "$T/call.wav"
ffmpeg -v error -y -i "$HOOK" -vn -af "$ST,atrim=0:5.2,asetpts=N/SR/TB,volume='if(lt(t\,4.27)\,0.35\,1.0)':eval=frame,afade=t=out:st=4.6:d=0.5" "$T/flow.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='exp(-t*95)*(random(0)*2-1)':s=48000:d=0.14" -af "highpass=f=1800,volume=0.9,$ST,adelay=$(ms 4.29)|$(ms 4.29)" "$T/crack.wav"
ffmpeg -v error -y -f lavfi -i "aevalsrc='sin(2*PI*(62-50*t)*t)*exp(-t*13)':s=48000:d=0.4" -af "lowpass=f=220,volume=0.9,$ST,adelay=$(ms 4.29)|$(ms 4.29)" "$T/thump.wav"
# --- action sfx (quiet, under the narration) ---
sfx() { # name expr dur filter at
  ffmpeg -v error -y -f lavfi -i "aevalsrc='$2':s=48000:d=$3" -af "$4,$ST,adelay=$(ms $5)|$(ms $5)" "$T/$1.wav"; }
sfx sizzle "(random(0)*2-1)*exp(-t*1.6)*(0.6+0.4*sin(2*PI*7*t))" 2.2 "highpass=f=3000,volume=0.05,afade=t=in:d=0.3" 5.0
sfx sw1    "(random(0)*2-1)*exp(-t*400)+sin(2*PI*1800*t)*exp(-t*300)" 0.05 "volume=0.35" 8.74
sfx swell  "(0.5*sin(2*PI*110*t)+0.3*sin(2*PI*165*t))*sin(PI*t/1.6)" 1.6 "volume=0.06" 8.80
sfx cash   "(random(0)*2-1)*(0.5+0.5*sin(2*PI*23*t))*sin(PI*t/0.5)" 0.5 "highpass=f=2500,volume=0.09" 12.55
sfx cash0  "(random(0)*2-1)*(0.5+0.5*sin(2*PI*23*t))*sin(PI*t/0.5)" 0.5 "highpass=f=2500,volume=0.07" 11.25
sfx sw3    "(random(0)*2-1)*exp(-t*400)+sin(2*PI*1800*t)*exp(-t*300)" 0.05 "volume=0.3" 21.68
sfx box    "(random(0)*2-1)*(0.5+0.5*sin(2*PI*11*t))*sin(PI*t/0.6)" 0.6 "bandpass=f=1800:w=1500,volume=0.12" 26.75
sfx whoosh "(random(0)*2-1)*pow(sin(PI*t/0.45)\,2)" 0.45 "highpass=f=900,lowpass=f=7000,volume=0.12" 27.85
sfx shut   "sin(2*PI*3000*t)*exp(-t*260)+(random(0)*2-1)*exp(-t*500)*0.5" 0.06 "volume=0.3" 36.99
sfx beep   "sin(2*PI*1320*t)*exp(-t*14)" 0.35 "volume=0.12" 37.82
sfx sw2    "(random(0)*2-1)*exp(-t*400)+sin(2*PI*1800*t)*exp(-t*300)" 0.05 "volume=0.35" 43.33
sfx logo   "(random(0)*2-1)*pow(sin(PI*t/0.7)\,2)" 0.7 "highpass=f=600,lowpass=f=5000,volume=0.10" 46.35

if [ "${MOTION:-}" != "1" ]; then
ins=""; refs=""; i=0
for f in call flow crack thump sizzle sw1 swell cash0 cash sw3 box whoosh shut beep sw2 logo voA voB voC voD voE voF; do ins="$ins -i $T/$f.wav"; refs="$refs[$i:a]"; i=$((i+1)); done
ffmpeg -v error -y $ins -filter_complex "anullsrc=r=48000:cl=stereo,atrim=0:50[z];[z]${refs}amix=inputs=$((i+1)):normalize=0:duration=first,\
aresample=192000,alimiter=limit=0.79:level=false,aresample=48000,apad=whole_dur=50,atrim=0:50[a]" -map "[a]" -c:a pcm_s16le "$T/mix.wav"
else
# --- MOTION=1 (CLAUDE-V3-PREHOOK-MOTION.md): motion sfx on their own bus, ducked under the narration ---
# a soft tick replaces each money rustle (same moment), one scan beep replaces shutter + page beep,
# light up/down sweeps for the graphics, two light pulses for the faster meter and one softer for the slower.
sfx tick1  "sin(2*PI*2400*t)*exp(-t*90)+0.4*sin(2*PI*1200*t)*exp(-t*60)" 0.12 "volume=0.16" 11.25
sfx tick2  "sin(2*PI*2400*t)*exp(-t*90)+0.4*sin(2*PI*1200*t)*exp(-t*60)" 0.12 "volume=0.16" 12.55
sfx gath   "(random(0)*2-1)*pow(sin(PI*t/0.5)\,2)" 0.5 "highpass=f=700,lowpass=f=4500,volume=0.07" 13.86
sfx less   "(random(0)*2-1)*pow(sin(PI*t/0.45)\,2)" 0.45 "highpass=f=700,lowpass=f=4500,volume=0.06" 23.08
sfx mtr    "(random(0)*2-1)*pow(sin(PI*t/0.45)\,2)" 0.45 "highpass=f=700,lowpass=f=4500,volume=0.06" 30.48
sfx p1     "sin(2*PI*660*t)*exp(-t*28)" 0.2 "volume=0.10" 32.05
sfx p2     "sin(2*PI*660*t)*exp(-t*28)" 0.2 "volume=0.10" 32.45
sfx p3     "sin(2*PI*440*t)*exp(-t*22)" 0.25 "volume=0.06" 32.95
sfx sbeep  "sin(2*PI*1320*t)*exp(-t*14)" 0.3 "volume=0.12" 36.99
ins=""; i=0; B=""; V=""; M=""
for f in call flow crack thump sizzle sw1 swell sw3 box whoosh sw2 logo; do ins="$ins -i $T/$f.wav"; B="$B[$i:a]"; i=$((i+1)); done; nb=$i
for f in voA voB voC voD voE voF; do ins="$ins -i $T/$f.wav"; V="$V[$i:a]"; i=$((i+1)); done
for f in tick1 tick2 gath less mtr p1 p2 p3 sbeep; do ins="$ins -i $T/$f.wav"; M="$M[$i:a]"; i=$((i+1)); done
ffmpeg -v error -y $ins -filter_complex "anullsrc=r=48000:cl=stereo,atrim=0:50[z];[z]${B}amix=inputs=$((nb+1)):normalize=0:duration=first[b];\
${V}amix=inputs=6:normalize=0:duration=longest,apad=whole_dur=50,asplit[v][key];\
${M}amix=inputs=9:normalize=0:duration=longest,apad=whole_dur=50[m];[m][key]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=300[md];\
[b][v][md]amix=inputs=3:normalize=0:duration=first,\
aresample=192000,alimiter=limit=0.79:level=false,aresample=48000,apad=whole_dur=50,atrim=0:50[a]" -map "[a]" -c:a pcm_s16le "$T/mix.wav"
fi

ffmpeg -v error -y -i "$T/v.mp4" -i "$T/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 50 -movflags +faststart "$OUT"
rm -rf "$T"
echo built $OUT
