#!/usr/bin/env bash
# 50-second review reel per CLAUDE-FULL-VIDEO.md. Review only — not for publishing.
# 0–5.00 s: picture + audio straight from review/hook-v3/hook-10s-v3.mp4 (cart, seller call, pop up to the burn-out).
# 5.00–50 s: frames from render_frames.py (black 0.25 s, then original label / EOS logo / drawn graphics / real EOS page capture).
# Voice: owner-supplied Egyptian VO (assets/voiceover/vo-01..09.wav), one voice throughout; no audio or picture from the old videos.
set -euo pipefail
cd "$(dirname "$0")"
R=../..
V3=../hook-v3/hook-10s-v3.mp4
T=$(mktemp -d)
ENC="-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 24"

ffmpeg -v error -y -i "$V3" -t 5.0 -an $ENC "$T/hook.mp4"
python3 render_frames.py "$R" page-capture-eos-7839.png | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - $ENC "$T/rest.mp4"
printf "file '%s'\n" "$T/hook.mp4" "$T/rest.mp4" > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -c copy "$T/v.mp4"

# vo <file> <place_at_seconds> — owner-supplied Egyptian voiceover, loudness-matched to the hook
VO=$R/assets/voiceover
vo() { ms=$(python3 -c "print(int($2*1000))"); ffmpeg -v error -y -i "$VO/$1.wav" -af "aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.01,loudnorm=I=-16:TP=-1.5,aresample=48000,adelay=$ms|$ms" "$T/$1.wav"; }
vo vo-01  5.30   # اللمبة طفت؟ هتشتري غيرها؟
vo vo-07  7.30   # قبل ما تشتري، دوّر على بطاقة كفاءة الطاقة
vo vo-02 11.30   # عايز نفس النور؟ اللومن… («اللومن» at 12.66 = lumen badge)
vo vo-03 15.40   # ولو اللمبتين… قارن استهلاك الكهربا («قارن» at 17.42 = consumption bars)
vo vo-08 20.30   # البطاقة بتورّيك درجة كفاءة اللمبة
vo vo-04 24.20   # وهنا استهلاك الكهربا لكل ١٠٠٠ ساعة تشغيل («لكل» at 25.52 = close cut)
vo vo-09 29.40   # امسح الكود… طابق الماركة ورقم الموديل… («الماركة» 32.34, «الموديل» 33.12)
vo vo-05 38.40   # في معمل الهيئة… نور قد إيه (40.02) وبتسحب كهربا (41.02)…
vo vo-06 45.30   # قبل ما تدفع: قارن النور (46.32)، شوف البطاقة (47.28)، واتأكد من الموديل (48.38)
ffmpeg -v error -y -i "$V3" -t 5.0 -vn -af "aformat=sample_rates=48000:channel_layouts=stereo" "$T/hook.wav"

ins=""; refs=""; i=1
for f in vo-01 vo-07 vo-02 vo-03 vo-08 vo-04 vo-09 vo-05 vo-06; do ins="$ins -i $T/$f.wav"; refs="$refs[$i:a]"; i=$((i+1)); done
ffmpeg -v error -y -i "$T/hook.wav" $ins \
  -filter_complex "anullsrc=r=48000:cl=stereo,atrim=0:50[z];[z][0:a]${refs}amix=inputs=11:normalize=0:duration=first,alimiter=limit=0.89,apad=whole_dur=50,atrim=0:50[a]" \
  -map "[a]" -c:a aac -b:a 192k "$T/a.m4a"

ffmpeg -v error -y -i "$T/v.mp4" -i "$T/a.m4a" -map 0:v -map 1:a -c:v copy -c:a copy -t 50 -movflags +faststart lamp-awareness-50s-review.mp4
rm -rf "$T"
echo built lamp-awareness-50s-review.mp4
