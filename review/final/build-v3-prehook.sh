#!/usr/bin/env bash
# V3 flow edit + pre-hook chase (CLAUDE-PREHOOK-90.md). Review only — not for publishing.
# 0–3.292 s : assets/new-footage/pre-hook-chase-90.mp4 frames 0–78 with its own sound («استنّى!» at 1.10–1.55 s).
#             Cut on his last stride before he turns in to the cart, so the stop at the cart happens once (in the hook).
# 3.292 s → : lamp-awareness-50s-v3-flow.mp4 unchanged (hook from its first frame: seller call, pop, story,
#             label, verification, end card with EOS QR), i.e. everything shifts by 3.292 s.
# Under the chase: the same seller's call (videoplayback.m4a 7.30–10.59 s, «اللمبة بعشرة جنيه اللي 12 وات… بعشرة جنيه»),
#   distant at first and growing as he nears the cart, dipped under «استنّى!», handing over to the hook's call at the cut.
# End card: original synthesized music + effects (end_sting.py) from the cut to the logos to the last frame.
# The hook is not trimmed: the seller's call starts 0.1 s into it and runs without a break.
set -euo pipefail
cd "$(dirname "$0")"
R=../..
PRE=$R/assets/new-footage/pre-hook-chase-90.mp4
OUT=${OUT_PRE:-lamp-awareness-v3-prehook.mp4}
T=$(mktemp -d)
# the 50 s edit is rebuilt here (same sources, current on-screen text style) without touching the committed V3 flow file
MAIN=$T/main50.mp4; OUT="$MAIN" ./build-v3-flow.sh
NPRE=79                                       # frames (3.2917 s at 24 fps)
DPRE=$(python3 -c "print($NPRE/24)")
ENC="-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 24"
ST="aformat=sample_rates=48000:channel_layouts=stereo"

# picture: pre-hook frames + the whole current review edit, one encode
ffmpeg -v error -y -i "$PRE" -i "$MAIN" -filter_complex \
 "[0:v]trim=end_frame=$NPRE,setpts=PTS-STARTPTS,format=yuv420p[a];[1:v]setpts=PTS-STARTPTS,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v]" \
 -map "[v]" $ENC "$T/v.mp4"
# sound: pre-hook natural sound (shout brought to the level of the seller's call, short tail fade at the cut),
#        then the current mix untouched
ffmpeg -v error -y -i "$PRE" -af "$ST,atrim=0:$DPRE,asetpts=N/SR/TB,volume=-5dB,afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print($DPRE-0.08)"):d=0.08" "$T/pre.wav"
ffmpeg -v error -y -i "$MAIN" -vn -af "$ST" "$T/main.wav"
CS=7.30
ffmpeg -v error -y -i $R/videoplayback.m4a -af "$ST,loudnorm=I=-16:TP=-2,aresample=48000,atrim=$CS:$(python3 -c "print($CS+$DPRE)"),asetpts=N/SR/TB,\
lowpass=f=4200,aecho=1.0:0.9:45|90:0.22|0.12,\
volume='(0.5+0.5*t/$DPRE)*if(between(t\,1.02\,1.62)\,0.4\,1)':eval=frame,afade=t=in:d=0.25,afade=t=out:st=$(python3 -c "print($DPRE-0.06)"):d=0.06" "$T/precall.wav"
ffmpeg -v error -y -i "$T/pre.wav" -i "$T/precall.wav" -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0:duration=first[a]" -map "[a]" "$T/pre2.wav"
mv "$T/pre2.wav" "$T/pre.wav"
END_MAIN=46.50                                # end card start in the main edit (S_END in render_v3_flow.py)
E=$(python3 -c "print(round($DPRE+$END_MAIN,4))"); EM=$(python3 -c "print(int(round($E*1000)))")
python3 end_sting.py "$T/sting.wav" $(python3 -c "print(round(50-$END_MAIN,3))")
ffmpeg -v error -y -i "$T/pre.wav" -i "$T/main.wav" -i "$T/sting.wav" -filter_complex \
 "[0:a][1:a]concat=n=2:v=0:a=1[c];[2:a]$ST,volume=0.85,adelay=$EM|$EM[s];[c][s]amix=inputs=2:normalize=0:duration=first,\
aresample=192000,alimiter=limit=0.79:level=false,aresample=48000[a]" -map "[a]" -c:a pcm_s16le "$T/mix.wav"
ffmpeg -v error -y -i "$T/v.mp4" -i "$T/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
rm -rf "$T"
echo built $OUT
