#!/usr/bin/env bash
# Builds the 10-second vertical hook test (1080x1920, 30fps). Run from repo root: bash review/hook-10s/build.sh
set -euo pipefail
cd "$(dirname "$0")"
R=../..
V=$R/VID-20261201-WA0017.mp4
LABEL="$R/Screenshot_2026-12-13-13-46-53-819_cn.wps.moffice_eng~2.jpg"
T=$(mktemp -d)
ENC="-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -an"

# A 0–2.5: shop shot (man thinking, no box/wattage visible), deliberate 9:16 crop on the subject + slow push
ffmpeg -v error -y -ss 9.0 -i "$V" -t 2.5 -vf "crop=261:464:150:0,scale=1080:1920:flags=lanczos,zoompan=z='1+0.0016*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,unsharp=5:5:0.6,format=yuv420p" $ENC "$T/a.mp4"

# B 2.5–3.0: lamp lit (reference end shot), framed on the lamp
ffmpeg -v error -y -ss 166.0 -i "$V" -t 0.5 -vf "crop=261:464:505:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,format=yuv420p" $ENC "$T/b.mp4"

# C 3.0–6.0: frozen frame of the same shot, lamp "off" on the tick (single hard cut, no flicker).
# Frozen so the reference's own logo transition never appears.
ffmpeg -v error -y -ss 166.3 -i "$V" -frames:v 1 "$T/off.png"
ffmpeg -v error -y -loop 1 -i "$T/off.png" -t 3.0 -vf "crop=261:464:505:0,scale=1080:1920:flags=lanczos,eq=brightness=-0.30:contrast=0.75:saturation=0.25:gamma=0.65,zoompan=z='1+0.0008*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,format=yuv420p" $ENC "$T/c.mp4"

# D 6.0–10.0: original label, untouched, on light background; zoom to the efficiency arrow (A)
ffmpeg -v error -y -loop 1 -i "$LABEL" -t 4 -filter_complex "\
color=c=0xF4F6F8:s=2160x3840:r=30[bg];\
[0:v]scale=-1:3200:flags=lanczos[l];\
[bg][l]overlay=(W-w)/2:250,\
zoompan=z='1+0.5*(1-pow(1-min(on/80\,1)\,3))':x='max(0\,1091-iw/zoom/2)':y='max(0\,1283-ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p" $ENC "$T/d.mp4"

printf "file '%s'\n" "$T/a.mp4" "$T/b.mp4" "$T/c.mp4" "$T/d.mp4" > "$T/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -c copy "$T/v.mp4"

# Audio: seller call 7.47–9.97 of videoplayback.m4a ("اللمبة بعشرة جنيه اللي ١٢ وات"), tick at 3.0s, VO slots left silent
ffmpeg -v error -y -i $R/videoplayback.m4a -filter_complex "\
[0:a]atrim=7.47:9.97,asetpts=N/SR/TB,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st=2.42:d=0.08,loudnorm=I=-16:TP=-1.5,aresample=48000[s];\
aevalsrc='0.9*exp(-t*180)*sin(2*PI*2600*t)+0.5*exp(-t*300)*(random(0)*2-1)':s=48000:d=0.12,aformat=channel_layouts=stereo,volume=0.5,adelay=3000|3000[k];\
anullsrc=r=48000:cl=stereo,atrim=0:10[z];\
[z][s][k]amix=inputs=3:normalize=0:duration=first,atrim=0:10[out]" -map "[out]" -c:a aac -b:a 192k "$T/a.m4a"

ffmpeg -v error -y -i "$T/v.mp4" -i "$T/a.m4a" -vf "subtitles=hook.ass:fontsdir=/usr/share/fonts/truetype/noto" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a copy -t 10 -movflags +faststart hook-10s-test.mp4
rm -rf "$T"
echo built hook-10s-test.mp4
