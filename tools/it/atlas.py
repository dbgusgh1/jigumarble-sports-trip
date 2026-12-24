# 콜로세움 무늬 그림(트래버틴 돌, 로마 벽돌, 띠 장식, 어두운 안쪽, 관람석, 경기장 바닥)을 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(12); rng = np.random.default_rng(12)
TV, TD, BR, BM, DK = (214, 196, 164), (120, 104, 84), (156, 116, 92), (196, 184, 162), (34, 28, 24)   # 트래버틴, 틈, 벽돌, 줄눈, 어둠
im = Image.new('RGB', (N, N), TV); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def ashlar(x, y, w, h, rows, cols, holes=True):   # 큰 돌 쌓기 + 쇠 꺾쇠를 빼 간 구멍
    box(x, y, w, h, TD); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+1, x), min(q+L-1, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+1)*S, b*S, (y+(r+1)*H-1)*S], fill=tone(TV, random.uniform(-12, 8))); d.line([a*S, (y+r*H+1)*S, b*S, (y+r*H+1)*S], fill=tone(TV, 16), width=S)
            if holes and random.random() < .5 and b-a > 20: hx = q+random.choice((3, L-9)); hy = y+r*H+random.uniform(2, H-10); d.ellipse([hx*S, hy*S, (hx+random.uniform(4, 7))*S, (hy+random.uniform(5, 8))*S], fill=tone(DK, 30))
            q += L
def bricks(x, y, w, h, rows, cols):
    box(x, y, w, h, BM); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+.5, x), min(q+L-.5, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+.7)*S, b*S, (y+(r+1)*H-.7)*S], fill=tone(BR, random.uniform(-22, 18)))
            q += L
ashlar(0, 0, 512, 256, 6, 4); box(512, 0, 256, 256, tone(TV, 4)); bricks(768, 0, 256, 256, 26, 5)             # trav, plain, brick
box(0, 256, 512, 64, tone(TV, 2))                                                                              # band: 띠 장식(쇠시리)
for yy, hh, v in ((256, 9, 14), (265, 3, -50), (268, 14, -4), (282, 2, -40), (284, 16, 6), (300, 3, -46), (303, 12, -10), (315, 5, -60)): box(0, yy, 512, hh, tone(TV, v))
for i in range(64): box(i*8+1, 304, 4, 9, tone(TV, -36))                                                       # 이빨 장식
box(0, 320, 256, 256, DK)                                                                                      # dark: 어두운 안쪽에 멀리 보이는 둥근 문
lay = Image.new('L', (256*S, 256*S), 0); L = ImageDraw.Draw(lay); L.rectangle([92*S, 120*S, 164*S, 256*S], fill=150); L.ellipse([92*S, 84*S, 164*S, 156*S], fill=150); L.rectangle([104*S, 150*S, 152*S, 256*S], fill=40); L.ellipse([104*S, 126*S, 152*S, 174*S], fill=40)
lay = lay.filter(ImageFilter.GaussianBlur(3*S)); a = np.asarray(lay).astype(np.float32)[..., None]/255; reg = np.asarray(im.crop((0, 320*S, 256*S, 576*S))).astype(np.float32); reg = reg + a*np.array([96, 78, 56], np.float32); im.paste(Image.fromarray(np.clip(reg, 0, 255).astype(np.uint8)), (0, 320*S)); d = ImageDraw.Draw(im)
ashlar(256, 320, 256, 256, 7, 2, False)                                                                        # attic: 맨 위층 벽
box(512, 256, 512, 256, tone(TV, -22))                                                                         # seats: 닳은 계단 자리와 벽돌 밑동
for i in range(16): yy = 256+i*16; box(512, yy, 512, 3, tone(TV, 8)); box(512, yy+3, 512, 9, tone(TV, -30+random.uniform(-8, 8))); box(512, yy+12, 512, 4, tone(TD, -10))
for _ in range(26): x0 = 512+random.uniform(0, 480); y0 = 256+random.randint(0, 14)*16+3; d.rectangle([x0*S, y0*S, (x0+random.uniform(14, 60))*S, (y0+13)*S], fill=tone(BR, random.uniform(-40, -10)))
box(512, 512, 512, 256, tone(DK, 20))                                                                          # arena: 지하 통로의 벽
for i in range(9): box(512, 512+8+i*28, 512, 9, tone(BR, -20+random.uniform(-10, 10)))
for i in range(14): box(512+10+i*37, 512, 6, 256, tone(BR, -30))
box(512+200, 512+100, 112, 56, tone(DK, 8))
box(0, 576, 256, 256, tone(BR, -30))                                                                           # rough: 속이 드러난 깨진 벽(돌과 벽돌 섞임)
for _ in range(240): x0, y0 = random.uniform(0, 250), 576+random.uniform(0, 250); r = random.uniform(3, 11); d.polygon([((x0+math.cos(t*1.26+random.uniform(-.3, .3))*r)*S, (y0+math.sin(t*1.26)*r*.8)*S) for t in range(5)], fill=tone(random.choice((TV, BR, TD)), random.uniform(-30, 10)))
box(256, 576, 256, 128, tone(TV, 0))                                                                           # cap: 기둥머리(잎 장식을 어렴풋이)
for i in range(8):
    for j in range(2): cx, cy = 256+16+i*32, 600+j*44; d.pieslice([(cx-15)*S, (cy-20)*S, (cx+15)*S, (cy+26)*S], 200, 340, fill=tone(TV, -26)); d.pieslice([(cx-11)*S, (cy-14)*S, (cx+11)*S, (cy+26)*S], 200, 340, fill=tone(TV, 10))
box(256, 576, 256, 12, tone(TV, 14)); box(256, 588, 256, 3, tone(TD, 0))
box(256, 704, 256, 128, tone(TV, 2))                                                                           # vous: 아치 둘레의 쐐기돌
for i in range(8): box(256+i*32, 704, 1.6, 128, TD)
box(256, 704, 256, 5, tone(TV, 16)); box(256, 824, 256, 8, tone(TD, 10))
box(0, 832, 512, 192, (188, 160, 118)); BR = (176, 146, 118); bricks(512, 768, 512, 256, 14, 6)                                      # sand(경기장 모래), brick2(큰 벽돌)
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1, n2, n3 = fb(1024, 7), fb(1024, 6, 2), fb(1024, 5, 4); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); streak = np.asarray(Image.fromarray(rng.random((10, 384)).astype(np.float32)).resize((1024, 1024), 3)) - .5
soot = np.clip(n2*.5-.1+streak*1.5, 0, 1)[..., None]; a = a*(1-soot*.36) + np.array((92, 86, 80), np.float32)*soot*.36     # 검게 그을린 때
warm = np.clip(n3*.5+.2, 0, 1)[..., None]; a = a*(1-warm*.2) + np.array((206, 160, 104), np.float32)*warm*.2
a *= (1 + .06*n1 + .03*gr + .06*streak)[..., None]
pit = (rng.random((1024, 1024)) > .992).astype(np.float32); pit = np.asarray(Image.fromarray((pit*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)/255; m = np.ones((1024, 1024), np.float32); m[320:576, :256] = 0; a *= (1-pit*1.5*m)[..., None].clip(.5, 1)   # 트래버틴의 숭숭 뚫린 구멍
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/it_atlas.jpg', quality=86)
