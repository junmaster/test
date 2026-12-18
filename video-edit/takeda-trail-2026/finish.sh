#!/usr/bin/env bash
# カットの部品を無劣化でつなぎ、BGMを重ねて完成版を書き出す
# 使い方: ./finish.sh music.mp3 "武田の杜トレイル2026_BGM版.mp4"
set -euo pipefail
MUSIC="${1:-music.mp3}"
OUT="${2:-武田の杜トレイル2026_BGM版.mp4}"

ls seg/*.mp4 | sed "s/^/file '/; s/$/'/" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy video.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
FO=$(python3 -c "print($D-3)")
# 最後の3秒でフェードアウト、SNS向けに音量をそろえる（-14 LUFS）
ffmpeg -v error -y -i video.mp4 -i "$MUSIC" -map 0:v -map 1:a -c:v copy \
  -af "atrim=0:$D,afade=t=out:st=$FO:d=3,loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of compact "$OUT"
