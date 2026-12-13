#!/usr/bin/env bash
# 50-second review reel per CLAUDE-FULL-VIDEO.md. Review only — not for publishing.
# 0–5.00 s: picture + audio straight from review/hook-v3/hook-10s-v3.mp4 (cart, seller call, pop up to the burn-out).
# 5.00–50 s: frames from render_frames.py (black 0.25 s, then original label / EOS logo / drawn graphics / real EOS page capture).
# Voice: audio-only clips cut at sentence boundaries from VID-20261201-WA0017.mp4 (no picture from it). Lines with no clip are on screen, flagged for recording.
set -euo pipefail
cd "$(dirname "$0")"
R=../..
V3=../hook-v3/hook-10s-v3.mp4
OLD=$R/VID-20261201-WA0017.mp4
T=$(mktemp -d)
ENC="-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 24"

ffmpeg -v error -y -i "$V3" -t 5.0 -an $ENC "$T/hook.mp4"
python3 render_frames.py "$R" page-capture-eos-7839.png | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - $ENC "$T/rest.mp4"
printf "file '%s'\n" "$T/hook.mp4" "$T/rest.mp4" > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -c copy "$T/v.mp4"

# clip <src_start> <src_end> <place_at_seconds> <name>
clip() { ffmpeg -v error -y -ss "$1" -to "$2" -i "$OLD" -vn -af "aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.04,areverse,afade=t=in:d=0.08,areverse,loudnorm=I=-16:TP=-1.5,aresample=48000,adelay=$(python3 -c "print(int($3*1000))")|$(python3 -c "print(int($3*1000))")" "$T/$4.wav"; }
clip 47.92 50.62  7.00 c1   # «دوّر على بطاقة كفاءة الطاقة.»
clip 50.66 55.78 20.00 c2   # «بطاقة كفاءة الطاقة بتوضح مستوى كفاءة المصباح،»
clip 81.00 89.90 29.05 c3   # «امسح الكيو آر كود … على موقع الهيئة المصرية العامة للمواصفات والجودة.»
clip 127.05 128.30 38.15 c4a # «كفاءة الطاقة»
clip 131.93 137.25 39.65 c4b # «يتم التحقق منها بالاختبارات المعملية طبقًا للمواصفات القياسية.»
ffmpeg -v error -y -i "$V3" -t 5.0 -vn -af "aformat=sample_rates=48000:channel_layouts=stereo" "$T/hook.wav"

ffmpeg -v error -y -i "$T/hook.wav" -i "$T/c1.wav" -i "$T/c2.wav" -i "$T/c3.wav" -i "$T/c4a.wav" -i "$T/c4b.wav" \
  -filter_complex "anullsrc=r=48000:cl=stereo,atrim=0:50[z];[z][0:a][1:a][2:a][3:a][4:a][5:a]amix=inputs=7:normalize=0:duration=first,alimiter=limit=0.89,apad=whole_dur=50,atrim=0:50[a]" \
  -map "[a]" -c:a aac -b:a 192k "$T/a.m4a"

ffmpeg -v error -y -i "$T/v.mp4" -i "$T/a.m4a" -map 0:v -map 1:a -c:v copy -c:a copy -t 50 -movflags +faststart lamp-awareness-50s-review.mp4
rm -rf "$T"
echo built lamp-awareness-50s-review.mp4
