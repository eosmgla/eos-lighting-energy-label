#!/usr/bin/env bash
# 10-second hook test v3 — per «اعمل من هنا فقط» in CLAUDE-BRIEF.md.
# Picture: assets/new-footage/hook.mp4 only (+ the original label photo inside the blue frame). No added text.
# Run: bash review/hook-v3/build-v3.sh
set -euo pipefail
cd "$(dirname "$0")"
R=../..
HOOK=$R/assets/new-footage/hook.mp4
LABEL="$R/Screenshot_2026-12-13-13-46-53-819_cn.wps.moffice_eng~2.jpg"
CALL=$R/videoplayback.m4a

# Measured on hook.mp4:
#   flash frame = frame 103 (4.292s); Flow's own pop transient at 4.30s (kept, the only Flow audio used)
#   black 5.125–5.9s; blue frame visible from ~6.0s, about x 240–845, y 485–1420, centre ≈ (542,952)
# Audio: seller call 0–4.95s only (ends after «بعشرة جنيه»); black + label (5–10s) are silent.
# Label: enters at frame size (h 935) at 6.0s, eases up to h 1640 by 7.0s so it fully covers the frame, holds to 10s.
H="if(lt(t\,6)\,935\,935+705*(1-pow(1-min((t-6)/1\,1)\,3)))"
ffmpeg -v error -y -i "$HOOK" -loop 1 -framerate 24 -t 4 -i "$LABEL" -i "$CALL" -filter_complex "\
[1:v]setpts=PTS+6/TB,format=rgba,scale=w='trunc(($H)*544/1090/2)*2':h='trunc(($H)/2)*2':eval=frame:flags=lanczos,\
fade=t=in:st=6.0:d=0.25:alpha=1[card];\
[0:v][card]overlay=x='(W-w)/2+2':y='952-h/2':eof_action=pass:eval=frame,format=yuv420p[v];\
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-1.5,aresample=48000,atrim=0:10,asetpts=N/SR/TB,\
volume='if(lt(t\,4.84)\,1\,if(lt(t\,4.95)\,1-(t-4.84)/0.11\,0))':eval=frame[call];\
[0:a]atrim=4.28:4.75,asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.005,afade=t=out:st=0.17:d=0.30,\
volume=0.9,adelay=4280|4280[pop];\
[call][pop]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89,apad=whole_dur=10,atrim=0:10[a]" \
 -map "[v]" -map "[a]" -t 10 -r 24 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart hook-10s-v3.mp4
echo built hook-10s-v3.mp4
