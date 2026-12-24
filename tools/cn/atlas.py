# 만리장성 무늬 그림(성벽 벽돌, 밑돌, 성 위 길, 어두운 창, 기와, 붉은 나무)을 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(31); rng = np.random.default_rng(31)
BK, MO, ST, DK = (164, 150, 128), (196, 188, 170), (150, 140, 124), (30, 26, 24)   # 벽돌, 줄눈(흰 회), 밑돌, 어둠
im = Image.new('RGB', (N, N), BK); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def bricks(x, y, w, h, rows, cols, base=BK, mortar=MO, g=.7, jit=16):
    box(x, y, w, h, mortar); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+g, x), min(q+L-g, x+w)
            if b > a: v = random.uniform(-jit, jit*.7); c = tone(base, v); c = (c[0]+random.randint(-4, 8), c[1], c[2]-random.randint(0, 8)); d.rectangle([a*S, (y+r*H+g)*S, b*S, (y+(r+1)*H-g)*S], fill=c)
            q += L
bricks(0, 0, 512, 384, 24, 8)                                                   # brick: 성벽 벽돌(가로 4m, 세로 3m쯤)
bricks(512, 0, 512, 192, 4, 4, ST, tone(ST, -44), 1.3, 12)                      # stone: 큰 밑돌
bricks(512, 192, 512, 192, 8, 8, tone(BK, -6), tone(BK, -46), .9, 10)           # walk: 성 위 길(네모 벽돌)
box(0, 384, 256, 256, DK)                                                       # dark: 창과 문 안쪽
box(256, 384, 256, 128, tone(BK, 8)); box(256, 384, 256, 10, tone(BK, 22)); box(256, 394, 256, 3, tone(BK, -50))   # cap: 여장 윗돌
bricks(256, 512, 256, 128, 6, 3, tone(BK, 4), MO, .7, 12)                       # merlon: 여장 벽돌
for i in range(8): y = 640+i*24; v = random.randint(-6, 6); box(0, y, 256, 24, (88+v, 92+v, 96+v)); box(0, y+19, 256, 5, (50, 54, 58)); box(0, y, 256, 3, (116, 120, 124))   # tile: 기와
for i in range(16): box(i*16+11, 640, 5, 192, (60, 64, 68))
box(256, 640, 256, 192, (132, 52, 38)); [box(256+i*32, 640, 2, 192, (80, 30, 22)) for i in range(8)]; box(256, 640, 256, 8, (60, 90, 80))   # wood: 붉은 널벽
box(512, 384, 512, 256, (120, 112, 100)); box(512, 640, 512, 384, tone(BK, -20))   # rock, rough
box(0, 832, 512, 192, tone(MO, -8))                                             # plaster
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1, n2, n3 = fb(1024, 7), fb(1024, 6, 2), fb(1024, 5, 4); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); streak = np.asarray(Image.fromarray(rng.random((10, 384)).astype(np.float32)).resize((1024, 1024), 3)) - .5
moss = np.clip(n2*.5-.25, 0, 1)[..., None]; a = a*(1-moss*.3) + np.array((104, 110, 84), np.float32)*moss*.3       # 이끼와 물때
warm = np.clip(n3*.5+.15, 0, 1)[..., None]; a = a*(1-warm*.22) + np.array((188, 156, 112), np.float32)*warm*.22   # 누런 흙빛
a *= (1 + .06*n1 + .035*gr + .07*streak)[..., None]
rk = np.zeros((1024, 1024, 1), np.float32); rk[384:640, 512:] = 1; rk[640:, 512:] = 1; cr = np.abs(fb(1024, 6, 2)); crack = np.clip(1-cr*8, 0, 1)[..., None]; a = a*(1-rk) + rk*(a*(.86+.2*n1[..., None])*(1-crack*.5)+gr[..., None]*8)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/cn_atlas.jpg', quality=86)
