"""素材選び用のコマ一覧を作る。
DJIの低解像度プロキシ（.LRF）から2秒ごとにコマを抜き、「クリップ番号:秒」付きで並べた画像（dense_0.jpg …）を書き出す。
ブレ（輪郭の強さ）と揺れ（前のコマとの差）の数値も dense/metrics.json に残す。
使い方: python3 make_contact_sheets.py <素材フォルダ>
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

src = sys.argv[1] if len(sys.argv) > 1 else ".."
os.makedirs("dense", exist_ok=True)
W, H = 90, 160
res = {}
for f in sorted(f for f in os.listdir(src) if f.endswith("_D.LRF")):
    c = f.split("_")[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(src, f), "-vf", f"fps=2,scale={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
    np.save(f"dense/{c}.npy", a)
    g = a.mean(3)
    lap = np.abs(g[:, 1:-1, 1:-1] * 4 - g[:, :-2, 1:-1] - g[:, 2:, 1:-1] - g[:, 1:-1, :-2] - g[:, 1:-1, 2:]).mean((1, 2))
    diff = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]
    res[c] = {"lap": lap.round(1).tolist(), "diff": diff.round(1).tolist()}
    print(c, len(a), flush=True)
json.dump(res, open("dense/metrics.json", "w"))

# 1クリップごとに行を改めて、15列で並べる
rows, row = [], []
for f in sorted(x for x in os.listdir("dense") if x.endswith(".npy")):
    c = int(f[:4])
    a = np.load("dense/" + f)
    for i in range(0, len(a), 4):
        row.append((c, i / 2, a[i]))
        if len(row) == 15:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
        row = []
TW, TH, PER = 72, 128, 10
for n, s in enumerate(range(0, len(rows), PER)):
    im = Image.new("RGB", (15 * TW, PER * TH), "black")
    d = ImageDraw.Draw(im)
    for r, rw in enumerate(rows[s:s + PER]):
        for k, (c, t, a) in enumerate(rw):
            im.paste(Image.fromarray(a).resize((TW, TH)), (k * TW, r * TH))
            d.rectangle([k * TW, r * TH, k * TW + 40, r * TH + 11], fill="black")
            d.text((k * TW + 1, r * TH), f"{c}:{int(t)}", fill="yellow")
    im.save(f"dense_{n}.jpg", quality=85)
