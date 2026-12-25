# 인도네시아 보로부두르 무늬(안산암 돌, 부조 띠, 난간과 감실, 종 모양 탑의 마름모 구멍, 계단, 바닥 돌)를 그립니다: python3 atlas.py <저장할 폴더>
# 부조는 사람 모습 없이 연꽃, 덩굴, 물결 같은 무늬로만 표현합니다.
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw
out = sys.argv[1]; S = 2; N = 1024*S; random.seed(62); rng = np.random.default_rng(62)
ST, JN, DK, PV = (134, 126, 112), (84, 78, 68), (30, 28, 26), (168, 160, 144)   # 안산암, 틈, 어둠, 밝은 바닥 돌
im = Image.new('RGB', (N, N), ST); d = ImageDraw.Draw(im)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def blocks(x, y, w, h, rows, cols, base=ST, jn=JN, jit=12, g=.7):
    box(x, y, w, h, jn); H = h/rows
    for r in range(rows):
        L = w/cols*random.choice((.8, 1, 1.25)); q = x-random.uniform(0, L)
        while q < x+w:
            a, b = max(q+g, x), min(q+L-g, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+g)*S, b*S, (y+(r+1)*H-g)*S], fill=tone(base, random.uniform(-jit, jit*.7)))
            q += L
def lotus(cx, cy, r, c):   # 연꽃 무늬
    for k in range(8): a = k*math.pi/4; d.ellipse([(cx+math.cos(a)*r*.55-r*.32)*S, (cy+math.sin(a)*r*.55-r*.32)*S, (cx+math.cos(a)*r*.55+r*.32)*S, (cy+math.sin(a)*r*.55+r*.32)*S], fill=c, outline=tone(c, -34))
    d.ellipse([(cx-r*.28)*S, (cy-r*.28)*S, (cx+r*.28)*S, (cy+r*.28)*S], fill=tone(c, 14), outline=tone(c, -34))
def scroll(x, y, w, h, c):   # 덩굴 무늬
    n = max(2, int(w/h))
    for k in range(n): cx = x+(k+.5)*w/n; r = h*.4; d.arc([(cx-r)*S, (y+h/2-r)*S, (cx+r)*S, (y+h/2+r)*S], 200 if k % 2 else 20, 520 if k % 2 else 340, fill=c, width=int(2.2*S)); d.ellipse([(cx-r*.3)*S, (y+h/2-r*.3)*S, (cx+r*.3)*S, (y+h/2+r*.3)*S], fill=c)
# wall: 부조 벽 한 칸(아래 굽, 무늬 판, 위 처마)
blocks(0, 0, 256, 256, 10, 4)
box(0, 0, 256, 16, tone(ST, 14)); box(0, 16, 256, 4, tone(JN, -20)); box(0, 20, 256, 10, tone(ST, -6)); scroll(4, 20, 248, 10, tone(ST, 40)); box(0, 30, 256, 4, tone(JN, -24))
box(6, 44, 244, 150, tone(ST, -22)); box(10, 48, 236, 142, tone(ST, -4))
for k in range(3):
    x0 = 14+k*78; box(x0, 52, 72, 134, tone(ST, -34)); box(x0+3, 55, 66, 128, tone(ST, -8)); lotus(x0+36, 92, 22, tone(ST, 36)); scroll(x0+6, 128, 60, 16, tone(ST, 40))
    for j in range(3): d.arc([(x0+8)*S, (150+j*9)*S, (x0+36)*S, (172+j*9)*S], 200, 340, fill=tone(ST, 42), width=int(2*S)); d.arc([(x0+36)*S, (150+j*9)*S, (x0+64)*S, (172+j*9)*S], 200, 340, fill=tone(ST, 42), width=int(2*S))   # 물결
    d.polygon([((x0+36)*S, 58*S), ((x0+46)*S, 68*S), ((x0+26)*S, 68*S)], fill=tone(ST, 36))
box(0, 200, 256, 5, tone(JN, -24)); box(0, 205, 256, 14, tone(ST, 12)); [d.polygon([((8+i*16)*S, 219*S), ((16+i*16)*S, 219*S), ((12+i*16)*S, 228*S)], fill=tone(ST, 12)) for i in range(16)]; box(0, 232, 256, 24, tone(ST, -12)); blocks(0, 232, 256, 24, 1, 5, tone(ST, -10))
# balu: 난간(감실 둘, 위의 작은 장식)
blocks(256, 0, 256, 128, 5, 4); box(256, 112, 256, 16, tone(ST, 10)); box(256, 108, 256, 4, tone(JN, -20))
for k in range(2):
    x0 = 256+24+k*128; box(x0, 14, 80, 92, tone(ST, 12)); d.pieslice([(x0+12)*S, 22*S, (x0+68)*S, 78*S], 180, 360, fill=tone(DK, 24)); box(x0+12, 50, 56, 52, tone(DK, 24)); d.arc([(x0+12)*S, 22*S, (x0+68)*S, 78*S], 180, 360, fill=tone(ST, 26), width=int(3*S)); d.polygon([((x0+40)*S, 4*S), ((x0+58)*S, 16*S), ((x0+22)*S, 16*S)], fill=tone(ST, 18)); box(x0+8, 100, 64, 6, tone(ST, 36))
blocks(256, 128, 256, 128, 5, 4, tone(ST, -8))                                      # stone2(어두운 쪽)
blocks(512, 0, 256, 256, 10, 4)                                                    # stone
blocks(768, 0, 256, 256, 5, 3, tone(ST, 10), JN, 9, 1)                             # floor
blocks(0, 256, 256, 256, 12, 5, tone(ST, 4), JN, 8)                                # lattice: 종 모양 탑의 몸통(마름모 구멍)
for j in range(3):
    for i in range(4): cx = i*64+(32 if j % 2 else 0)+16; cy = 256+52+j*72; d.polygon([(cx*S, (cy-24)*S), ((cx+18)*S, cy*S), (cx*S, (cy+24)*S), ((cx-18)*S, cy*S)], fill=DK, outline=tone(ST, 40))
box(256, 256, 128, 256, ST)                                                        # stair: 계단(디딤판과 챌판)
for j in range(8): box(256, 256+j*32, 128, 20, tone(ST, 12+random.uniform(-6, 6))); box(256, 256+j*32+20, 128, 12, tone(ST, -34)); [box(256+i*43+random.uniform(-6, 6), 256+j*32, 1.2, 20, JN) for i in range(1, 3)]
box(384, 256, 128, 128, DK); blocks(384, 384, 128, 128, 5, 2, tone(ST, 18))        # dark, cap(밝은 돌)
blocks(512, 256, 256, 256, 6, 4, PV, tone(JN, 20), 9, 1.2)                         # path: 길과 경기장 둘레의 바닥 돌
blocks(768, 256, 256, 256, 8, 3, tone(ST, 6)); lotus(896, 384, 70, tone(ST, 36))   # lotus: 큰 탑 받침의 연꽃 돌
blocks(0, 512, 1024, 512, 20, 16)                                                  # (빈 자리: 돌)
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am*np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s-s.mean())/s.std()
n1, n2, n3 = fb(1024, 7), fb(1024, 5, 2), fb(1024, 6, 3); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); streak = np.asarray(Image.fromarray(rng.random((10, 384)).astype(np.float32)).resize((1024, 1024), 3))-.5
a *= (1+(.09*n1+.05*gr+.06*streak)[..., None]); li = np.clip(n2*.9-.55, 0, 1)[..., None]; a = a*(1-li*.5)+np.array((150, 152, 120), np.float32)*li*.5   # 이끼와 지의류(밝은 풀빛)
dk = np.clip(n3*.8-.5+streak*1.4, 0, 1)[..., None]; a = a*(1-dk*.3)+np.array((62, 58, 52), np.float32)*dk*.3                                        # 빗물 자국
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out+'/id_atlas.jpg', quality=87)
