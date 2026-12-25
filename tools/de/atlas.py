# 노이슈반슈타인성과 알프스 오두막 무늬(흰 석회암, 둥근 아치 창, 푸른 슬레이트 지붕, 붉은 벽돌 성문, 바위, 통나무, 눈)를 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(61); rng = np.random.default_rng(61)
ST, JN, SL, BR, DK, SN, LG = (232, 228, 216), (178, 172, 158), (72, 96, 128), (172, 86, 60), (28, 32, 40), (240, 245, 250), (104, 72, 46)   # 석회암, 틈, 슬레이트, 벽돌, 어둠, 눈, 통나무
im = Image.new('RGB', (N, N), ST); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def ashlar(x, y, w, h, rows, cols, base=ST, jn=JN, g=.5, jit=7):
    box(x, y, w, h, jn); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+g, x), min(q+L-g, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+g)*S, b*S, (y+(r+1)*H-g)*S], fill=tone(base, random.uniform(-jit, jit*.6)))
            q += L
def arch(x, y, w, h, fill, edge=None, ew=2.5):   # 둥근 아치 창
    d.pieslice([x*S, y*S, (x+w)*S, (y+w)*S], 180, 360, fill=fill); d.rectangle([x*S, (y+w/2)*S, (x+w)*S, (y+h)*S], fill=fill)
    if edge: d.arc([x*S, y*S, (x+w)*S, (y+w)*S], 180, 360, fill=edge, width=int(ew*S)); d.line([x*S, (y+w/2)*S, x*S, (y+h)*S], fill=edge, width=int(ew*S)); d.line([(x+w)*S, (y+w/2)*S, (x+w)*S, (y+h)*S], fill=edge, width=int(ew*S))
def twin(x, y, w, h):   # 가운데 기둥이 있는 쌍둥이 아치 창
    box(x-3, y-3, w+6, h+6, tone(ST, 12)); arch(x, y, w/2-1.5, h, DK, tone(JN, -30)); arch(x+w/2+1.5, y, w/2-1.5, h, DK, tone(JN, -30)); box(x+w/2-1.5, y+w/4, 3, h-w/4, tone(ST, 16)); box(x-5, y+h+3, w+10, 4, tone(ST, 18)); box(x-5, y+h+7, w+10, 2, tone(JN, -30))
ashlar(0, 0, 256, 256, 12, 4)                                                    # stone
ashlar(256, 0, 256, 512, 24, 4)                                                  # palas: 큰 건물 벽 한 칸(창 세 층)
for r in range(3):
    for c in range(2): twin(256+26+c*128, 34+r*170, 76, 76 if r < 2 else 60)
    box(256, r*170, 256, 5, tone(ST, 16)); box(256, r*170+5, 256, 2, tone(JN, -36))
ashlar(512, 0, 256, 256, 12, 4); [twin(512+22+c*128, 30+r*128, 84, 62) for r in range(2) for c in range(2)]; box(512, 124, 256, 4, tone(ST, 16))   # wall2: 낮은 건물(창 두 층)
ashlar(768, 0, 128, 512, 24, 2); [arch(768+52, 40+j*128, 24, 56, DK, tone(JN, -30)) for j in range(4)]   # tower: 둥근 탑의 띠(좁은 창)
ashlar(896, 0, 128, 256, 22, 3, BR, (208, 196, 176), .5, 14)                     # brick
ashlar(896, 256, 128, 256, 22, 3, BR, (208, 196, 176), .5, 14); box(896+18, 330, 92, 182, tone(ST, 8)); arch(896+26, 338, 76, 174, DK); [box(896+30+i*12, 380, 3, 132, (70, 56, 44)) for i in range(6)]; [box(896+26, 400+j*30, 76, 3, (70, 56, 44)) for j in range(4)]   # gate: 성문
box(0, 256, 256, 256, SL)                                                        # slate: 푸른 슬레이트(비늘 모양)
for j in range(18):
    for i in range(13): cx = i*20+(10 if j % 2 else 0); cx = min(cx, 246); d.pieslice([(cx-10)*S, (256+j*14-8)*S, (cx+10)*S, (256+j*14+16)*S], 0, 180, fill=tone(SL, random.uniform(-14, 12)), outline=tone(SL, -34))
box(0, 256, 256, 2, SL)
box(512, 256, 256, 128, SN); box(512, 384, 128, 128, DK)                         # snow, dark
box(640, 384, 128, 128, ST); [arch(640+4+i*32, 400, 24, 70, tone(ST, -40), tone(JN, -20), 2) for i in range(4)]; box(640, 384, 128, 12, tone(ST, 14)); box(640, 474, 128, 6, tone(JN, -24)); [box(640+i*16+4, 482, 8, 30, tone(ST, -24)) for i in range(8)]   # band: 탑 꼭대기의 아치 띠와 까치발
box(0, 512, 512, 256, (158, 156, 152))                                           # rock: 절벽 바위
box(512, 512, 256, 256, LG)                                                      # log: 통나무 벽
for j in range(10): yy = 512+j*25.6; box(512, yy, 256, 3, tone(LG, -44)); box(512, yy+3, 256, 5, tone(LG, 18)); box(512, yy+17, 256, 8, tone(LG, -18))
box(768, 512, 256, 256, LG)                                                      # logwin: 통나무 벽 + 덧문 달린 창(따뜻한 불빛)
for j in range(10): yy = 512+j*25.6; box(768, yy, 256, 3, tone(LG, -44)); box(768, yy+3, 256, 5, tone(LG, 18)); box(768, yy+17, 256, 8, tone(LG, -18))
box(768+78, 590, 100, 96, (236, 226, 204)); box(768+84, 596, 88, 84, (255, 206, 120)); box(768+126, 596, 4, 84, (236, 226, 204)); box(768+84, 636, 88, 4, (236, 226, 204)); box(768+44, 590, 32, 96, (52, 98, 70)); box(768+180, 590, 32, 96, (52, 98, 70)); [box(768+48+k*136, 600+j*14, 24, 3, (36, 72, 52)) for j in range(6) for k in range(2)]; box(768+70, 688, 116, 8, tone(LG, -40)); box(768+74, 696, 108, 14, (176, 60, 60))
box(0, 768, 512, 256, SN)                                                        # snowroof: 지붕에 쌓인 눈
ashlar(512, 768, 256, 256, 7, 3, (150, 146, 140), (96, 92, 88), 1.4, 16)         # base: 막돌 밑단
box(768, 768, 256, 256, tone(LG, 16)); [box(768+i*32, 768, 2.5, 256, tone(LG, -34)) for i in range(8)]   # plank: 세로 널
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1, n2, n3 = fb(1024, 7), fb(1024, 6, 2), fb(1024, 5, 4); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); streak = np.asarray(Image.fromarray(rng.random((10, 384)).astype(np.float32)).resize((1024, 1024), 3)) - .5
m = np.ones((1024, 1024, 1), np.float32); m[256:384, 512:768] = .3; m[768:, :512] = .25; a *= (1 + (.045*n1 + .022*gr + .05*streak)[..., None]*m)
soot = np.clip(n2*.4-.2+streak*1.2, 0, 1)[..., None]*m; a = a*(1-soot*.16) + np.array((150, 150, 148), np.float32)*soot*.16
rk = np.zeros((1024, 1024, 1), np.float32); rk[512:768, :512] = 1; cr = np.abs(fb(1024, 6, 3)); crack = np.clip(1-cr*9, 0, 1)[..., None]; snowp = np.clip(n3*1.2-.5, 0, 1)[..., None]; a = a*(1-rk) + rk*((a*(.92+.12*n1[..., None])*(1-crack*.3))*(1-snowp*.8)+np.array(SN, np.float32)*snowp)   # 바위: 금과 눈 낀 자리
sl = np.zeros((1024, 1024, 1), np.float32); sl[256:512, :256] = 1; yy = (np.arange(1024)[:, None]-256)/256.; sn = np.clip((.16-yy)*4+n2*.45, 0, 1)[..., None]*sl; a = a*(1-sn*.85) + np.array(SN, np.float32)*sn*.85   # 지붕 위쪽에 쌓인 눈
sr = np.zeros((1024, 1024, 1), np.float32); sr[768:, :512] = 1; a = a*(1-sr) + sr*(np.array(SN, np.float32)*(1-.05*np.clip(n2, -1, 1)[..., None])-np.array((10, 6, 0), np.float32)*np.clip(n3, 0, 1)[..., None])
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/de_atlas.jpg', quality=88)
