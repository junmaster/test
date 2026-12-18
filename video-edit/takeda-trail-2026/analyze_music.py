"""BGMのビート位置と区間ごとの音量を調べる。
使い方: python3 analyze_music.py music.mp3
出力: beats.json（ビート時刻・テンポ・0.1秒ごとの音量）と、1小節ごとの音量の目安を表示
"""
import json, sys
import numpy as np
import librosa

path = sys.argv[1] if len(sys.argv) > 1 else "music.mp3"
y, sr = librosa.load(path, sr=22050, mono=True)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
bt = librosa.frames_to_time(beats, sr=sr)
rms = librosa.feature.rms(y=y, hop_length=2205)[0]  # 0.1秒ごと

print("tempo", np.round(tempo, 1), "beats", len(bt), "duration", round(len(y) / sr, 1))
bars = []
for i in range(0, len(bt) - 4, 4):
    bars.append((bt[i], rms[int(bt[i] * 10):int(bt[i + 4] * 10)].mean()))
mx = max(b[1] for b in bars)
line = ""
for k, (t, e) in enumerate(bars):
    line += f"{k}:{t:.1f}={int(9 * e / mx)} "
    if k % 8 == 7:
        print(line)
        line = ""
print(line)

json.dump({"tempo": float(np.atleast_1d(tempo)[0]), "beats": bt.tolist(), "rms01": rms.tolist()},
          open("beats.json", "w"))
