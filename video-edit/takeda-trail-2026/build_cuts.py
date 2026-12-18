"""shots.py の拍数とビート位置から、各カットの切り替え時刻（cuts.json）を作る。
検出できたビートの後ろは 0.5秒間隔（120BPM）で延長する。
素材の長さが足りないカットがあれば OVER と表示する。
使い方: python3 build_cuts.py <素材フォルダ>
"""
import json, os, subprocess, sys
import numpy as np

exec(open("shots.py").read())
src_dir = sys.argv[1] if len(sys.argv) > 1 else "../.."

bt = np.array(json.load(open("beats.json"))["beats"])
tot = sum(s[0] for s in S)
ext = [bt[-1] + 0.5 * (i + 1) for i in range(max(tot + 2 - len(bt), 0))]
grid = np.r_[bt, ext]
grid[0] = 0.0
cuts = grid[np.cumsum([0] + [s[0] for s in S])]
print("beats", tot, "shots", len(S), "end", round(cuts[-1], 2))

durs = {}
for f in os.listdir(src_dir):
    if f.endswith("_D.MP4"):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              os.path.join(src_dir, f)], capture_output=True, text=True).stdout
        durs[int(f.split("_")[2])] = float(out)
for i, s in enumerate(S):
    d = cuts[i + 1] - cuts[i]
    need = s[2] + d * s[3]
    if s[1] in durs and need > durs[s[1]] - 0.05:
        print("OVER", i, s, round(need, 2), durs[s[1]])

json.dump(cuts.tolist(), open("cuts.json", "w"))
