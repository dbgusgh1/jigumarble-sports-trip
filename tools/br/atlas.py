# 브라질 리우 무늬(구세주 그리스도상의 밝은 돌, 받침돌, 해변 건물 세 가지)와 해변 산책로 물결무늬(br_wave.jpg, 이어 붙이는 512 그림)를 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw
out = sys.argv[1]; S = 2; N = 1024*S; random.seed(55); rng = np.random.default_rng(55)
im = Image.new('RGB', (N, N), (228, 226, 214)); d = ImageDraw.Draw(im)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def flats(x0, y0, w, h, fl, bays, wall, rail, glass=(86, 120, 150), awn=None):   # 발코니가 층층이 있는 해변 건물
    box(x0, y0, w, h, wall); fh = h/fl; bw = w/bays
    for f in range(fl):
        y = y0+f*fh; box(x0, y+fh*.12, w, fh*.62, tone(wall, -46))                 # 발코니 안쪽 그늘
        for k in range(bays): box(x0+k*bw+bw*.18, y+fh*.16, bw*.64, fh*.56, tone(glass, random.uniform(-14, 14)) if random.random() > .12 else (238, 226, 196)); box(x0+k*bw-1, y, 2, fh, wall)
        box(x0, y+fh*.62, w, fh*.14, rail); box(x0, y+fh*.76, w, fh*.24, wall); box(x0, y+fh*.98, w, 1, tone(wall, -40))
        if awn and f == fl-1: box(x0, y+fh*.5, w, fh*.5, awn); [box(x0+k*16, y+fh*.5, 8, fh*.5, (244, 244, 240)) for k in range(int(w/16)+1)]
flats(0, 0, 256, 256, 8, 6, (244, 240, 230), (226, 232, 236))                       # hotelA: 흰 호텔
flats(256, 0, 256, 256, 8, 5, (236, 214, 178), (250, 244, 232), (70, 104, 128))     # hotelB: 모래빛 아파트
flats(512, 0, 256, 256, 6, 4, (226, 196, 176), (244, 238, 228), (80, 110, 130), (60, 140, 110))   # aptC: 분홍빛 낮은 건물(아래층 차양)
box(768, 0, 256, 256, (232, 230, 220))                                              # stone: 그리스도상의 밝은 돌(작은 세모 조각을 붙인 느낌)
for j in range(32):
    for i in range(33): x = 768+i*8-(4 if j % 2 else 0); y = j*8; d.polygon([(x*S, (y+8)*S), ((x+8)*S, (y+8)*S), ((x+4)*S, y*S)], fill=tone((232, 230, 220), random.uniform(-9, 7)))
box(0, 256, 256, 256, (226, 224, 212))                                              # robe: 옷 주름(세로 결)
for i in range(22): x = i*12+random.uniform(-2, 2); box(x, 256, 3.5, 256, (196, 194, 184)); box(x+3.5, 256, 3, 256, (240, 238, 228))
box(256, 256, 256, 256, (120, 112, 104)); [box(256+random.uniform(0, 250), 256+random.uniform(0, 250), random.uniform(3, 9), random.uniform(3, 9), tone((120, 112, 104), random.uniform(-24, 24))) for k in range(900)]; [box(256, 256+k*64, 256, 2, (84, 78, 72)) for k in range(4)]   # ped: 받침돌
box(512, 256, 128, 128, (150, 146, 140)); box(640, 256, 128, 128, (40, 44, 50))     # roof, dark
box(768, 256, 256, 256, (238, 232, 218)); [box(768+k*32, 256, 1.2, 256, (200, 194, 180)) for k in range(8)]   # curb
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am*np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s-s.mean())/s.std()
n1 = fb(1024, 7); streak = np.asarray(Image.fromarray(rng.random((8, 384)).astype(np.float32)).resize((1024, 1024), 3))-.5
a *= (1+(.035*n1+.012*rng.normal(0, 1, (1024, 1024))+.05*streak)[..., None])
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out+'/br_atlas.jpg', quality=88)
# 해변 산책로: 검은 돌과 흰 돌로 깐 물결무늬(작은 돌 조각 느낌)
P = 512; yy, xx = np.mgrid[0:P, 0:P].astype(np.float32); ph = (yy/P*4 + .32*np.sin(xx/P*2*np.pi*2)) % 1.0; w = (np.abs(ph-.5) < .25).astype(np.float32); w = np.asarray(Image.fromarray((w*255).astype(np.uint8)).resize((P, P), Image.BILINEAR)).astype(np.float32)/255
cell = rng.random((64, 64)).astype(np.float32); cell = np.asarray(Image.fromarray(np.tile(cell, (1, 1))).resize((P, P), Image.NEAREST)); gx = ((xx % 8) < 1) | ((yy % 8) < 1)
img = (w[..., None]*np.array((236, 232, 222), np.float32)+(1-w[..., None])*np.array((46, 46, 50), np.float32))*(.9+.16*cell[..., None]); img[gx] = img[gx]*.82+np.array((120, 116, 108), np.float32)*.18
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out+'/br_wave.jpg', quality=88)
