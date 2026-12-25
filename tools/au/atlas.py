# 호주 시드니 무늬: 오페라하우스(흰 타일 지붕, 안쪽 콘크리트 갈빗대, 유리 벽, 분홍빛 화강암 받침, 계단)와 하버 브리지(돌 탑, 상판)를 그립니다. python3 atlas.py <저장할 폴더>
# 다리 철골은 따로 비치는 그림(au_iron.png)으로 만듭니다(에펠탑과 같은 방식. 가는 철골이 멀리서 깜빡이지 않습니다).
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw
out = sys.argv[1]; S = 2; N = 1024*S; random.seed(61); rng = np.random.default_rng(61)
im = Image.new('RGB', (N, N), (238, 236, 226)); d = ImageDraw.Draw(im)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
box(0, 0, 256, 256, (240, 238, 228))                                               # tile: 지붕 타일(반짝이는 흰 타일과 무광 크림색 테두리 줄)
for j in range(16):
    for i in range(16): box(i*16+1, j*16+1, 14, 14, tone((244, 243, 236), random.uniform(-7, 5)))
box(0, 0, 4, 256, (214, 208, 190)); box(252, 0, 4, 256, (214, 208, 190)); [box(0, k*64, 256, 1.6, (222, 216, 200)) for k in range(4)]
box(256, 0, 256, 256, (200, 190, 172)); [box(256+k*32, 0, 6, 256, (168, 158, 140)) for k in range(8)]; [box(256+k*32+6, 0, 3, 256, (216, 206, 190)) for k in range(8)]   # rib: 안쪽 콘크리트 갈빗대
box(512, 0, 256, 256, (70, 62, 52))                                                # glass: 구릿빛 유리 벽(하늘이 조금 비침)과 창살
for i in range(8):
    for j in range(6): t = j/5; c = (int(96+40*t), int(118+26*t), int(140-10*t)); box(512+i*32+2, j*42.6+2, 28, 39, tone(c, random.uniform(-8, 8)))
box(768, 0, 256, 256, (196, 168, 148)); [box(768+k*64, 0, 1.5, 256, (150, 126, 110)) for k in range(4)]; [box(768, k*85, 256, 1.5, (150, 126, 110)) for k in range(3)]   # granite: 받침의 분홍빛 화강암 판
box(0, 256, 256, 256, (206, 182, 162))                                             # stair: 넓은 계단
for j in range(16): box(0, 256+j*16, 256, 10, tone((212, 188, 168), random.uniform(-5, 5))); box(0, 256+j*16+10, 256, 6, (150, 128, 112))
box(256, 256, 256, 256, (176, 166, 152))                                           # pylon: 다리 돌 탑
for r in range(12):
    q = 256-(21 if r % 2 else 0)
    while q < 512: a, b = max(q+.6, 256), min(q+42-.6, 512); d.rectangle([a*S, (256+r*21.3+.6)*S, b*S, (256+(r+1)*21.3-.6)*S], fill=tone((182, 172, 158), random.uniform(-10, 8))) if b > a else None; q += 42
box(512, 256, 256, 128, (84, 90, 98)); box(512, 256, 256, 18, (110, 116, 124)); [box(512+k*16, 256, 2, 30, (70, 76, 84)) for k in range(16)]; box(512, 300, 256, 6, (60, 64, 70))   # deck: 다리 상판 옆면
box(512, 384, 128, 128, (40, 44, 50)); box(640, 384, 128, 128, (86, 92, 100))      # dark, steel
box(768, 256, 256, 256, (214, 204, 186)); [box(768+k*32, 256, 1.2, 256, (180, 170, 152)) for k in range(8)]; [box(768, 256+k*32, 256, 1.2, (180, 170, 152)) for k in range(8)]   # plaza: 받침 위 바닥
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am*np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s-s.mean())/s.std()
n1 = fb(1024, 7); a *= (1+(.03*n1+.012*rng.normal(0, 1, (1024, 1024)))[..., None])
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out+'/au_atlas.jpg', quality=88)
# 철골(비치는 그림): truss = 위아래 굵은 줄 사이의 X 모양 버팀, plate = 막힌 철판
P = 512*2; ir = Image.new('RGBA', (P, P), (0, 0, 0, 0)); q = ImageDraw.Draw(ir); C = (92, 100, 108, 255)
q.rectangle([0, 0, P//2-1, 70], fill=C); q.rectangle([0, P//2-70, P//2-1, P//2-1], fill=C); q.rectangle([0, 0, 44, P//2-1], fill=C); q.rectangle([P//2-44, 0, P//2-1, P//2-1], fill=C); q.line([(0, 0), (P//2, P//2)], fill=C, width=64); q.line([(0, P//2), (P//2, 0)], fill=C, width=64)
q.rectangle([P//2+8, 8, P-8, P//2-8], fill=C)
q.rectangle([0, P//2, P//2-1, P//2+56], fill=C); q.rectangle([0, P-56, P//2-1, P-1], fill=C); q.line([(0, P//2), (P//2, P)], fill=C, width=56); q.line([(0, P), (P//2, P//2)], fill=C, width=56)   # lat: 위쪽 가로 버팀
ir = ir.resize((512, 512), Image.LANCZOS); A = np.asarray(ir).astype(np.float32).copy(); A[..., 3] = np.where(A[..., 3] > 127, 255, 0); A[..., :3] = np.array(C[:3], np.float32); Image.fromarray(A.astype(np.uint8)).quantize(16, method=Image.Quantize.FASTOCTREE).save(out+'/au_iron.png')
