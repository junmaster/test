"""カットごとに、テロップ・表紙・フラッシュを焼き込んだ部品（seg/000.mp4 …）を書き出す。
書き出し済みのカットは飛ばすので、途中で止まっても同じコマンドで続きから再開できる。
使い方: python3 render.py <素材フォルダ> [制限秒数]
  例: python3 render.py "/Volumes/LOGITEC SSD/261213_武田の杜トレイル" 150
前提: shots.py, cuts.json（build_cuts.py で作成）, cover_grad.png（make_cover_grad.py で作成）
"""
import json, os, subprocess, sys, time

exec(open("shots.py").read())
src_dir = sys.argv[1] if len(sys.argv) > 1 else "../.."
deadline = time.time() + float(sys.argv[2]) if len(sys.argv) > 2 else 1e18
FONTS = "/usr/share/fonts/opentype/noto"  # Noto Sans CJK JP Bold のある場所

cuts = json.load(open("cuts.json"))
FPS = 30000 / 1001
fr = [round(c * FPS) for c in cuts]  # 累積フレーム数で切るので、長尺でもズレがたまらない
files = {int(f.split("_")[2]): f for f in os.listdir(src_dir) if f.endswith("_D.MP4")}
os.makedirs("seg", exist_ok=True)
os.makedirs("ass", exist_ok=True)

# 白フラッシュを入れるカット: サビ頭(START)・クライマックス頭・完走
FLASH = {24, 64}
for i, s in enumerate(S):
    if s[5] == "完走！":
        FLASH.add(i)

HDR = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Sans CJK JP,112,&H00FFFFFF,&H00FFFFFF,&H00202020,&H96000000,-1,0,0,0,100,100,2,0,1,4,5,2,60,60,420,1
Style: Label,Noto Sans CJK JP,72,&H005AF5C8,&H005AF5C8,&H00202020,&H96000000,-1,0,0,0,100,100,3,0,1,3,4,2,60,60,575,1
Style: CTop,Noto Sans CJK JP,56,&H005AF5C8,&H005AF5C8,&H00202020,&H96000000,-1,0,0,0,100,100,12,0,1,3,4,5,40,40,0,1
Style: CTitle,Noto Sans CJK JP,128,&H00FFFFFF,&H00FFFFFF,&H00202020,&HA0000000,-1,0,0,0,100,100,4,0,1,5,6,5,40,40,0,1
Style: CSub,Noto Sans CJK JP,54,&H00FFFFFF,&H00FFFFFF,&H00202020,&HA0000000,-1,0,0,0,100,100,6,0,1,3,4,5,40,40,0,1
Style: Credit,Noto Sans CJK JP,30,&H00FFFFFF,&H00FFFFFF,&H00202020,&H96000000,0,0,0,0,100,100,1,0,1,2,2,2,60,60,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ts(t):
    t = max(t, 0)
    return f"0:{int(t // 60):02d}:{t % 60:05.2f}"


# テロップの出方: ぼかし＋少し大きい状態から、イーズアウトでキュッと定位置へ
pop = r"\blur8\fscx118\fscy118\t(0,300,0.35,\blur0\fscx100\fscy100)"

for i, (b, c, st, sp, lab, main) in enumerate(S):
    out = f"seg/{i:03d}.mp4"
    if os.path.exists(out):
        continue
    if time.time() > deadline:
        print("stop", i)
        break
    n = fr[i + 1] - fr[i]
    d = n / FPS
    ev = []
    if lab == "TITLE":
        e = d - 0.02
        ev += [f"Dialogue: 0,{ts(0)},{ts(e)},CTop,,0,0,0,,{{\\pos(540,700)\\fad(0,250)}}TRAIL RUN 2026",
               f"Dialogue: 0,{ts(0)},{ts(e)},CTitle,,0,0,0,,{{\\pos(540,840)\\fad(0,250)}}武田の杜トレイル",
               f"Dialogue: 0,{ts(0)},{ts(e)},CSub,,0,0,0,,{{\\pos(540,990)\\fad(0,250)}}30km  |  2026.12.13"]
    elif lab == "END":
        ev += [f"Dialogue: 0,{ts(0.15)},{ts(d)},Main,,0,0,0,,{{\\fad(200,0){pop}}}おつかれさまでした",
               f"Dialogue: 0,{ts(0.6)},{ts(d)},Credit,,0,0,0,,{{\\fad(300,0)}}Music: \"High Voltage\" by ANtarcticbreeze (CC BY 3.0) / Jamendo"]
    else:
        if lab:
            ev.append(f"Dialogue: 0,{ts(0.10)},{ts(d - 0.05)},Label,,0,0,0,,{{\\fad(120,140){pop}}}{lab}")
        if main:
            ev.append(f"Dialogue: 0,{ts(0.20 if lab else 0.10)},{ts(d - 0.05)},Main,,0,0,0,,{{\\fad(120,140){pop}}}{main}")
    if i in FLASH:
        ev.append(f"Dialogue: 1,{ts(0)},{ts(0.35)},Main,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c&HFFFFFF&\\fad(0,300)}}m 0 0 l 1080 0 1080 1920 0 1920{{\\p0}}")
    af = f"ass/{i:03d}.ass"
    open(af, "w").write(HDR + "\n".join(ev) + "\n")

    src = os.path.join(src_dir, files[c])
    vf = f"setpts=(PTS-STARTPTS)/{sp},fps=30000/1001,scale=1080:1920:flags=lanczos,format=yuv420p,eq=contrast=1.05:saturation=1.12"
    inputs = ["-ss", str(st), "-t", str(d * sp + 0.5), "-i", src]
    if lab == "TITLE":
        inputs += ["-loop", "1", "-i", "cover_grad.png"]
        fc = (f"[0:v]{vf}[b];[1:v]format=rgba,fade=t=out:st={d - 0.3}:d=0.3:alpha=1[g];"
              f"[b][g]overlay=0:0:shortest=1,ass={af}:fontsdir={FONTS},format=yuv420p[v]")
    elif lab == "END":
        fc = f"[0:v]{vf},ass={af}:fontsdir={FONTS},fade=t=out:st={d - 0.9}:d=0.9,format=yuv420p[v]"
    else:
        fc = f"[0:v]{vf},ass={af}:fontsdir={FONTS},format=yuv420p[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]",
                    "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "16M", "-bufsize", "32M",
                    "-profile:v", "high", "-level", "4.2", "-r", "30000/1001", "-video_track_timescale", "30000",
                    out + ".tmp.mp4"], check=True)
    os.rename(out + ".tmp.mp4", out)
    print(i, end=" ", flush=True)
print()
