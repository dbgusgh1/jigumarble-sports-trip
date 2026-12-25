# 파리 거리 건물 무늬(석회암 벽, 창, 가게, 발코니 쇠 난간, 아연 지붕)와 에펠탑 철골 무늬를 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(21); rng = np.random.default_rng(21)
ST, JN, ZN, IR, GL = (226, 214, 190), (168, 154, 132), (118, 128, 138), (34, 34, 38), (44, 54, 66)   # 석회암, 줄눈, 아연 지붕, 쇠, 유리
im = Image.new('RGB', (N, N), ST); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def ashlar(x, y, w, h, rows, cols, gap=.6, jit=7):
    box(x, y, w, h, JN); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+gap, x), min(q+L-gap, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+gap)*S, b*S, (y+(r+1)*H-gap)*S], fill=tone(ST, random.uniform(-jit, jit*.6)))
            q += L
def glass(x, y, w, h, lit=0):   # 유리: 위는 하늘이 비치고 아래는 어둡게
    for i in range(int(h)): t = i/h; c = (int(GL[0]+70*(1-t)**2), int(GL[1]+86*(1-t)**2), int(GL[2]+104*(1-t)**2)); box(x, y+i, w, 1, c if not lit else (int(150-40*t), int(120-40*t), int(70-20*t)))
def window(x, y, w, h, curtain, arch=False):   # 프랑스 창: 흰 창틀, 두 짝, 가로 살
    box(x, y, w, h, tone(ST, -30)); m = 5; glass(x+m, y+m, w-2*m, h-m)
    if curtain: box(x+m, y+m, (w-2*m)*.34, h-m, (226, 222, 212)); box(x+w-m-(w-2*m)*.34, y+m, (w-2*m)*.34, h-m, (220, 216, 206))
    F = (236, 234, 228); box(x+m, y+m, w-2*m, 3, F); box(x+m, y+m, 3, h-m, F); box(x+w-m-3, y+m, 3, h-m, F); box(x+w/2-2, y+m, 4, h-m, F)
    for k in range(1, 4): box(x+m, y+m+(h-m)*k/4-1, w-2*m, 2, F)
    box(x+m, y+h-4, w-2*m, 4, tone(F, -20))
ashlar(0, 0, 512, 256, 8, 4); box(0, 256, 512, 128, tone(ST, -6))                                         # stone, rust(가로 홈이 깊은 1층 벽)
for i in range(6): yy = 256+i*128/6; box(0, yy, 512, 4, tone(JN, -40)); box(0, yy+4, 512, 2, tone(ST, 12))
window(512, 0, 128, 256, 0); window(640, 0, 128, 256, 1)                                                  # win, win2
box(768, 0, 256, 256, (38, 58, 50)); glass(782, 60, 228, 150, 1); box(768, 0, 256, 44, (30, 46, 40))       # shop: 짙은 초록 가게 앞
for i in range(5): box(782+i*57-1, 60, 3, 150, (28, 44, 38))
box(768, 210, 256, 46, (30, 46, 40)); [box(800+i*14, 14, 8, 16, (196, 170, 110)) for i in range(14) if i % 5 != 4]
box(512, 256, 128, 256, (40, 70, 92)); [box(512+12+i*56, 256+30+j*108, 46, 92, (32, 58, 78)) for i in range(2) for j in range(2)]; box(574, 256, 4, 256, (24, 44, 60)); box(566, 380, 6, 14, (190, 160, 90))   # door: 큰 대문
box(640, 256, 384, 64, tone(ST, -70))                                                                    # iron: 발코니 난간(그늘진 벽 앞의 검은 쇠)
box(640, 256, 384, 4, IR); box(640, 314, 384, 6, IR)
for i in range(48):
    x0 = 640+i*8; box(x0+3, 260, 1.6, 54, IR)
    if i % 2 == 0: d.ellipse([(x0+1)*S, 276*S, (x0+15)*S, 298*S], outline=IR, width=S)
box(640, 320, 384, 64, tone(ST, 4))                                                                      # band: 처마 띠와 까치발
for yy, hh, v in ((320, 8, 14), (328, 3, -48), (331, 16, 0), (347, 3, -40), (350, 12, 8), (362, 4, -50), (366, 18, -8)): box(640, yy, 384, hh, tone(ST, v))
for i in range(24): box(640+i*16+3, 364, 8, 16, tone(ST, -30)); box(640+i*16+3, 364, 8, 3, tone(ST, 10))
box(0, 384, 512, 256, ZN)                                                                                # zinc: 아연 지붕(세로 이음)
for i in range(16): box(i*32, 384, 2.5, 256, tone(ZN, -34)); box(i*32+2.5, 384, 2, 256, tone(ZN, 22))
for j in range(3): box(0, 384+60+j*80, 512, 2, tone(ZN, -22))
box(512, 512, 128, 128, tone(ST, -4)); window(528, 524, 96, 108, 0); box(512, 512, 128, 10, tone(ST, 12))   # dormer: 다락 창
for k, (c1, c2) in enumerate((((168, 44, 40), (236, 226, 208)), ((36, 84, 60), (36, 84, 60)), ((30, 50, 96), (236, 226, 208)))):   # awn: 차양 세 가지
    for i in range(16): box(640+k*128+i*8, 384, 8, 128, c1 if i % 2 == 0 else c2)
    box(640+k*128, 496, 128, 16, tone(c1, -30))
box(640, 512, 128, 128, (150, 96, 76)); [box(640, 512+i*11, 128, 1.5, (190, 176, 160)) for i in range(12)]; [box(648+i*30, 512, 18, 26, (168, 110, 84)) for i in range(4)]   # chim: 굴뚝
box(768, 512, 256, 128, (82, 86, 92))                                                                    # top: 지붕 꼭대기
box(0, 640, 128, 384, tone(ST, 8)); box(0, 640, 128, 22, tone(ST, 18)); box(0, 662, 128, 4, tone(JN, -20)); box(44, 666, 40, 30, tone(ST, -14))   # pil: 창 둘레 돌
box(128, 640, 384, 128, (112, 112, 116))                                                                 # asph(예비)
ashlar(128, 768, 384, 256, 6, 3, .8, 5)                                                                  # stone2: 큰 돌
box(512, 640, 512, 384, tone(ST, -10))                                                                   # plain
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1, n2 = fb(1024, 7), fb(1024, 6, 2); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); streak = np.asarray(Image.fromarray(rng.random((10, 384)).astype(np.float32)).resize((1024, 1024), 3)) - .5
m = np.ones((1024, 1024, 1), np.float32); m[0:256, 512:1024] = .25; m[256:512, 512:640] = .3; m[384:512, 640:] = .3     # 창과 차양은 때를 덜 입힙니다
soot = np.clip(n2*.45-.2+streak*1.2, 0, 1)[..., None]*m; a = a*(1-soot*.22) + np.array((120, 116, 110), np.float32)*soot*.22
a *= (1 + (.04*n1 + .02*gr + .05*streak)[..., None]*m)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/fr_atlas.jpg', quality=88)
# ── 에펠탑 철골: 비치는 격자(알파) ──
T_ = 512*S; ir = Image.new('RGBA', (T_, T_), (0, 0, 0, 0)); e = ImageDraw.Draw(ir); C = (104, 84, 68, 255); C2 = (80, 64, 52, 255)
def ln(x0, y0, x1, y1, w, c=C): e.line([x0*S, y0*S, x1*S, y1*S], fill=c, width=int(w*S))
def cell(x, y, w, h, t=1.):   # 테두리 + X자 + 가운데 가로대
    for q in (0, 1): ln(x, y+q*h, x+w, y+q*h, 26*t); ln(x+q*w, y, x+q*w, y+h, 30*t)
    ln(x, y, x+w, y+h, 18*t); ln(x+w, y, x, y+h, 18*t); ln(x, y+h/2, x+w, y+h/2, 13*t, C2)
cell(0, 0, 256, 256)                                                                                      # lat: 큰 격자 한 칸
e.rectangle([256*S, 0, 512*S-1, 256*S-1], fill=C); [ln(256, 32*i, 512, 32*i, 2, C2) for i in range(1, 8)]; [e.ellipse([(264+i*16)*S, (6+j*32)*S, (268+i*16)*S, (10+j*32)*S], fill=C2) for i in range(15) for j in range(8)]   # plate: 막힌 철판
e.rectangle([0, 256*S, 512*S-1, 286*S-1], fill=C); e.rectangle([0, 374*S, 512*S-1, 384*S-1], fill=C)        # frieze: 1층 둘레의 둥근 아치 장식
for i in range(8): x0 = i*64; e.rectangle([x0*S, 286*S, (x0+7)*S, 374*S], fill=C); e.arc([(x0+6)*S, 290*S, (x0+64)*S, 420*S], 180, 360, fill=C, width=7*S); ln(x0+7, 330, x0+64, 330, 3, C2)
for i in range(4):
    for j in range(2): cell(i*128, 384+j*64, 128, 64, .55)                                                # fine: 촘촘한 격자
ir = ir.resize((512, 512), Image.LANCZOS); A = np.asarray(ir).astype(np.float32); nz = np.round(fb(512, 3, 2)*4)[..., None]/4; A[..., :3] = np.clip(np.array(C[:3], np.float32)*(1+.06*nz), 0, 255); A[..., 3] = np.where(A[..., 3] > 127, 255, 0); ir = Image.fromarray(A.astype(np.uint8)).quantize(24, method=Image.Quantize.FASTOCTREE); ir.save(out + '/fr_iron.png')
