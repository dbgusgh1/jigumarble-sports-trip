# 말레이시아 쌍둥이 빌딩과 둘레 고층 건물 무늬를 그립니다: python3 atlas.py <저장할 폴더>
# 유리는 진짜 반사 대신 저녁 하늘빛(위는 푸르고 아래는 금빛)을 섞어 칠합니다. 회사 이름이나 상표는 넣지 않습니다.
# 광장 바닥(my_pave.jpg, 이어 붙여 쓰는 512 그림)도 함께 만듭니다.
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw
out = sys.argv[1]; S = 2; N = 1024*S; random.seed(60); rng = np.random.default_rng(60)
SV, SD, DK = (222, 230, 240), (150, 156, 164), (26, 30, 38)   # 은빛 강철, 그늘진 강철, 어둠
im = Image.new('RGB', (N, N), SV); d = ImageDraw.Draw(im)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def mix(a, b, t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def glass(x, y, w, h, top, bot, n=6):   # 하늘빛이 비친 유리(위에서 아래로 색이 변함)
    for i in range(n): box(x, y+h*i/n, w, h/n+.5, tone(mix(top, bot, i/(n-1)), random.uniform(-5, 5)))
# facade: 쌍둥이 빌딩 벽 여덟 층. 층마다 은빛 띠(가로 줄무늬)와 유리 띠, 세로 창살
for f in range(8):
    y = f*64; box(0, y, 128, 26, SV); [box(0, y+3+k*5, 128, 1.2, tone(SV, -38)) for k in range(4)]; box(0, y, 128, 2, tone(SV, 26)); box(0, y+24, 128, 2, tone(SD, -30))
    lit = random.random() < .3; glass(0, y+26, 128, 38, (84, 128, 180), (140, 168, 196)); 
    for k in range(4): box(k*32-1.5, y+26, 3, 38, tone(SV, -6)); 
    for k in range(4):
        if random.random() < .22: box(k*32+3, y+30, 26, 30, (250, 222, 160))
box(128, 0, 128, 256, SV); [box(128, k*8, 128, 1.5, tone(SV, -30)) for k in range(32)]                    # steel: 가로 줄무늬 강철
def grid(x0, y0, w, h, fl, bays, wall, top, bot, sp=.3, mul=2, lit=.15):                                   # 유리 건물 한 장
    box(x0, y0, w, h, wall); fh = h/fl; bw = w/bays
    for f in range(fl):
        for k in range(bays):
            c = (250, 220, 160) if random.random() < lit else tone(mix(top, bot, (f+.5)/fl), random.uniform(-10, 10)); box(x0+k*bw+mul/2, y0+f*fh+fh*sp, bw-mul, fh*(1-sp)-1, c)
grid(256, 0, 256, 256, 8, 6, (150, 170, 186), (96, 140, 176), (190, 170, 140), .22, 2)                     # glassA: 푸른 유리 건물
grid(512, 0, 256, 256, 8, 8, (222, 208, 186), (60, 74, 92), (110, 100, 90), .5, 12, .2)                    # concB: 아파트(창과 난간)
for f in range(8): box(512, f*32+27, 256, 4, (238, 228, 210)); box(512, f*32+31, 256, 1.2, (150, 138, 120))
grid(768, 0, 256, 256, 6, 1, (236, 236, 232), (70, 96, 124), (150, 136, 116), .48, 0, 0)                   # officeC: 흰 사무실(띠창)
for k in range(12): box(768+k*21.3, 0, 1.5, 256, (228, 228, 224))
grid(128, 256, 128, 256, 8, 4, (92, 78, 62), (120, 104, 84), (204, 160, 104), .2, 3, .12)                  # glassD: 구릿빛 유리 건물
box(256, 256, 128, 128, (140, 140, 138)); [box(256+random.uniform(0, 110), 256+random.uniform(0, 110), 14, 10, (116, 116, 116)) for k in range(10)]   # roof
box(384, 256, 128, 128, DK)                                                                                # dark
box(512, 256, 256, 128, (196, 188, 174)); [box(512+k*64, 256, 1.5, 128, (150, 142, 128)) for k in range(4)]; box(512, 256, 256, 6, (220, 212, 198)); box(512, 372, 256, 12, (160, 152, 138))   # curb: 연못 둘레 돌
box(256, 384, 256, 128, SV); glass(256, 396, 256, 44, (84, 128, 180), (140, 168, 196)); glass(256, 452, 256, 44, (84, 128, 180), (140, 168, 196)); [box(256+k*16-1, 396, 2, 100, tone(SV, -10)) for k in range(17)]; box(256, 440, 256, 12, SV); [box(256, 384+k*3, 256, 1, tone(SV, -30)) for k in range(4)]   # deck: 하늘다리 옆면(두 층)
box(768, 256, 256, 256, (206, 198, 184)); [box(768+k*32, 256, 1.2, 256, (170, 162, 148)) for k in range(8)]; [box(768, 256+k*32, 256, 1.2, (170, 162, 148)) for k in range(8)]   # plaza: 계단과 화단 돌
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am*np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s-s.mean())/s.std()
n1 = fb(1024, 7); streak = np.asarray(Image.fromarray(rng.random((1024, 6)).astype(np.float32)).resize((1024, 1024), 3))-.5
a *= (1+(.03*n1+.012*rng.normal(0, 1, (1024, 1024))+.04*streak)[..., None])
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out+'/my_atlas.jpg', quality=88)
# 광장 바닥: 밝은 화강암 판을 깔고, 네 장마다 짙은 띠를 두른 무늬(가장자리가 이어짐)
P = 512; pv = Image.new('RGB', (P*2, P*2), (150, 140, 126)); q = ImageDraw.Draw(pv); n = 8; L = P*2/n
for r in range(n):
    for c in range(n):
        v = random.uniform(-9, 9); edge = (r % 4 == 0 or c % 4 == 0); base = (192, 178, 160) if edge else (216, 204, 186); q.rectangle([c*L+2, r*L+2, (c+1)*L-2, (r+1)*L-2], fill=tuple(int(k+v) for k in base))
b = np.asarray(pv.resize((P, P), Image.LANCZOS)).astype(np.float32); t = rng.random((64, 64)).astype(np.float32); t = np.asarray(Image.fromarray(np.tile(t, (2, 2))).resize((P*2, P*2), 3))[:P, :P]; b *= (.93+.14*t)[..., None]; b += rng.normal(0, 3, (P, P, 1))
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(out+'/my_pave.jpg', quality=86)
