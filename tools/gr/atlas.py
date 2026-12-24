# 파르테논 무늬 그림(대리석 기둥, 쌓은 돌, 트리글리프, 바닥, 바위)을 파이썬으로 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(8); rng = np.random.default_rng(8)
MB, PAT, GRY, DK = (232, 220, 196), (206, 170, 122), (150, 146, 138), (96, 84, 70)   # 펜텔리 대리석, 누런 녹, 잿빛 때, 틈
im = Image.new('RGB', (N, N), MB); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def blocks(x, y, w, h, rows, cols, gap=1.1, jit=10, stag=True):   # 가지런히 쌓은 돌
    box(x, y, w, h, DK); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if stag and r % 2 else 0)
        while q < x+w:
            a, b = max(q+gap, x), min(q+L-gap, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+gap)*S, b*S, (y+(r+1)*H-gap)*S], fill=tone(MB, random.uniform(-jit, jit*.6)))
            if b > a: d.line([a*S, (y+r*H+gap)*S, b*S, (y+r*H+gap)*S], fill=tone(MB, 14), width=S)
            q += L
box(0, 0, 256, 512, MB)                                                         # shaft: 기둥 몸. 북돌 이음매 6줄
for i in range(1, 6): yy = 512*i/6+random.uniform(-4, 4); box(0, yy-1.2, 256, 2.4, tone(DK, 30)); box(0, yy+1.2, 256, 1.2, tone(MB, 12))
blocks(256, 0, 512, 256, 6, 5); blocks(768, 0, 256, 256, 2, 2, 1.4, 7)          # block, step
box(512, 256, 256, 256, MB); box(768, 256, 256, 256, tone(MB, 10))              # plain, broken
box(0, 512, 512, 96, MB); box(0, 512, 512, 14, tone(MB, 8)); box(0, 526, 512, 2, tone(DK, 40))   # arch: 띠와 구타
for k in range(2):
    x0 = k*256+128-36; box(x0, 528, 72, 9, tone(MB, 4)); box(x0, 537, 72, 1.5, tone(DK, 50))
    for g in range(6): d.ellipse([(x0+5+g*11.4)*S, 538*S, (x0+12+g*11.4)*S, 546*S], fill=tone(MB, -6), outline=tone(DK, 60))
box(0, 608, 512, 128, tone(MB, -4))                                             # frieze: 트리글리프 + 메토프
for k in range(2):
    x0 = k*256+128-40; box(x0, 608, 80, 128, tone(MB, 2)); box(x0, 608, 80, 12, tone(MB, 10)); box(x0-1, 608, 1.6, 128, tone(DK, 30)); box(x0+80, 608, 1.6, 128, tone(DK, 30))
    for g in range(3):
        gx = x0+6+g*26.5
        if g < 2: box(gx+15, 622, 11, 114, tone(DK, 10)); box(gx+15, 622, 3, 114, tone(DK, -14)); box(gx+23, 622, 3, 114, tone(MB, -30))
    for sx in (x0, x0+75): box(sx, 622, 5, 114, tone(DK, 26))
    mx = (k*256+168+88) % 512                                                    # 메토프: 닳아 흐릿한 돋을새김
    lay = Image.new('L', (176*S, 110*S), 0); L = ImageDraw.Draw(lay)
    for _ in range(9): cx, cy = random.uniform(30, 146), random.uniform(25, 90); r = random.uniform(10, 26); L.ellipse([(cx-r)*S, (cy-r*1.3)*S, (cx+r)*S, (cy+r*1.3)*S], fill=random.randint(120, 255))
    lay = lay.filter(ImageFilter.GaussianBlur(5*S)); a = np.asarray(lay).astype(np.float32)/255; gy, gx_ = np.gradient(a); sh = np.clip((gx_*-1.2-gy*1.6)*26, -1, 1)*26
    X0 = (k*256+168) % 512; reg = np.asarray(im.crop((X0*S, 618*S, (X0+176)*S, 728*S))).astype(np.float32)
    if reg.shape[1] == 176*S: reg += sh[..., None]; im.paste(Image.fromarray(np.clip(reg, 0, 255).astype(np.uint8)), (X0*S, 618*S)); d = ImageDraw.Draw(im)
box(0, 736, 512, 64, MB); box(0, 736, 512, 10, tone(MB, 12)); box(0, 746, 512, 3, tone(DK, 40)); box(0, 790, 512, 10, tone(MB, -26))   # cornice
box(0, 800, 512, 64, tone(MB, -40))                                             # soffit: 무툴루스
for k in range(4):
    x0 = k*128+14; box(x0, 806, 84, 52, tone(MB, -18)); [d.ellipse([(x0+7+i*13)*S, (812+j*16)*S, (x0+14+i*13)*S, (819+j*16)*S], fill=tone(MB, -4), outline=tone(DK, 20)) for i in range(6) for j in range(3)]
blocks(512, 512, 512, 256, 4, 4, 1.2, 8, False)                                 # floor
box(512, 768, 512, 256, (176, 166, 148)); box(0, 864, 256, 160, (52, 46, 40)); box(256, 864, 256, 160, tone(MB, -8))   # rock, dark, capital
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1, n2, n3 = fb(1024, 7), fb(1024, 6, 2), fb(1024, 5, 4); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32)
streak = np.asarray(Image.fromarray(rng.random((10, 384)).astype(np.float32)).resize((1024, 1024), 3)) - .5        # 빗물 자국(세로)
pat = np.clip(n2*.55+.25, 0, 1)[..., None]; a = a*(1-pat*.42) + np.array(PAT, np.float32)*pat*.42                   # 누런 녹
soot = np.clip(n3*.6-.35+streak*1.4, 0, 1)[..., None]; a = a*(1-soot*.3) + np.array(GRY, np.float32)*soot*.3        # 잿빛 때
a *= (1 + .05*n1 + .028*gr + .07*streak)[..., None]
pit = (rng.random((1024, 1024)) > .9965).astype(np.float32); pit = np.asarray(Image.fromarray((pit*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255; a *= (1-pit*1.6)[..., None].clip(.55, 1)   # 얽은 자국
# 깨진 면: 결이 거칠고 조금 더 흼
br = np.zeros((1024, 1024, 1), np.float32); br[256:512, 768:] = 1; rid = (1-np.abs(fb(1024, 6, 3))*.9)[..., None]; a = a*(1-br) + br*(a*(.78+.3*rid)+gr[..., None]*7)
# 바위: 금이 간 석회암
rk = np.zeros((1024, 1024, 1), np.float32); rk[768:, 512:] = 1; cr = np.abs(fb(1024, 6, 2)); crack = np.clip(1-cr*9, 0, 1)[..., None]; a = a*(1-rk) + rk*(a*(.9+.16*n1[..., None])*(1-crack*.55)+gr[..., None]*6)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/gr_atlas.jpg', quality=86)
