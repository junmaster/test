"""表紙のタイトルの後ろに敷く、上下がぼけた半透明の黒帯（cover_grad.png, 1080x1920）を作る。"""
import math
from PIL import Image

W, H = 1080, 1920
im = Image.new("RGBA", (W, H))
px = im.load()
for y in range(H):
    a = int(150 * math.exp(-((y - 860) / 380) ** 2))
    for x in range(W):
        px[x, y] = (0, 0, 0, a)
im.save("cover_grad.png")
