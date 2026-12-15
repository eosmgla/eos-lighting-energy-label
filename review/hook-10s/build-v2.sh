#!/usr/bin/env bash
# 10-second hook test v2 — new Flow footage only, no frames or audio from the old reference videos.
# Run from anywhere: bash review/hook-10s/build-v2.sh
set -euo pipefail
cd "$(dirname "$0")"
R=../..
SHOP=$R/assets/new-footage/lamp-hook-new.mp4
LABEL="$R/Screenshot_2026-12-13-13-46-53-819_cn.wps.moffice_eng~2.jpg"
T=$(mktemp -d)
ENC="-c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 24 -an"

# 0–6: source 0.5–6.5 (starts on the hand move). Lamp goes out at source frame 96 = 4.000s -> edit 3.500s.
# Flow's audio track is dropped entirely (-an).
ffmpeg -v error -y -ss 0.5 -i "$SHOP" -t 6.0 -vf "scale=1080:1920,setsar=1,format=yuv420p" $ENC "$T/shop.mp4"

# 6–10: original label, unaltered, on a light background; eased zoom onto the efficiency row (A bar + black A indicator).
ffmpeg -v error -y -loop 1 -i "$LABEL" -t 4 -filter_complex "\
color=c=0xF4F6F8:s=2160x3840:r=24[bg];\
[0:v]scale=-1:3200:flags=lanczos[l];\
[bg][l]overlay=(W-w)/2:250,\
zoompan=z='1+0.5*(1-pow(1-min(on/70\,1)\,3))':x='max(0\,1091-iw/zoom/2)':y='max(0\,1283-ih/zoom/2)':d=1:s=1080x1920:fps=24,format=yuv420p" $ENC "$T/label.mp4"

printf "file '%s'\n" "$T/shop.mp4" "$T/label.mp4" > "$T/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -c copy "$T/v.mp4"

# Audio: seller call from videoplayback.m4a 7.47–9.97 ("اللمبة بعشرة جنيه اللي ١٢ وات") at 0.0; tick at 3.5 (lamp-off frame).
ffmpeg -v error -y -i $R/videoplayback.m4a -filter_complex "\
[0:a]atrim=7.47:9.97,asetpts=N/SR/TB,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st=2.42:d=0.08,loudnorm=I=-16:TP=-1.5,aresample=48000[s];\
aevalsrc='0.9*exp(-t*180)*sin(2*PI*2600*t)+0.5*exp(-t*300)*(random(0)*2-1)':s=48000:d=0.12,aformat=channel_layouts=stereo,volume=0.5,adelay=3500|3500[k];\
anullsrc=r=48000:cl=stereo,atrim=0:10[z];\
[z][s][k]amix=inputs=3:normalize=0:duration=first,atrim=0:10[out]" -map "[out]" -c:a aac -b:a 192k "$T/a.m4a"

python3 captions-v2.py "$T"
ffmpeg -v error -y -i "$T/v.mp4" -i "$T/a.m4a" -i "$T/c1.png" -i "$T/c2.png" -i "$T/c3.png" -i "$T/tag.png" -filter_complex "\
[0:v][2:v]overlay=(W-w)/2:330:enable='lt(t,2.5)'[v1];\
[v1][3:v]overlay=(W-w)/2:330:enable='between(t,3.58,6)'[v2];\
[v2][4:v]overlay=(W-w)/2:1400:enable='gte(t,6)'[v3];\
[v3][5:v]overlay=W-w-40:50,format=yuv420p[v]" -map "[v]" -map 1:a \
  -c:v libx264 -preset slow -crf 18 -c:a copy -t 10 -movflags +faststart hook-10s-test-v2.mp4
rm -rf "$T"
echo built hook-10s-test-v2.mp4
