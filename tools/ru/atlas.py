# 성 바실리 대성당과 붉은 광장 무늬(붉은 벽돌, 흰 돌 장식, 양파 지붕 여덟 가지, 초록 지붕, 눈)를 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(52); rng = np.random.default_rng(52)
BR, MO, WH, DK, GD, GN, CR = (166, 62, 44), (206, 186, 168), (238, 232, 220), (26, 28, 34), (222, 176, 62), (58, 122, 86), (226, 214, 190)   # 벽돌, 줄눈, 흰 돌, 어둠, 금, 초록 지붕, 크림색 벽
im = Image.new('RGB', (N, N), BR); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def bricks(x, y, w, h, rows, cols, base=BR, mortar=MO, g=.5, jit=16):
    box(x, y, w, h, mortar); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+g, x), min(q+L-g, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+g)*S, b*S, (y+(r+1)*H-g)*S], fill=tone(base, random.uniform(-jit, jit*.7)))
            q += L
def arch(x, y, w, h, fill, edge=None, ew=3):   # 둥근 아치 창
    d.pieslice([x*S, y*S, (x+w)*S, (y+w)*S], 180, 360, fill=fill); d.rectangle([x*S, (y+w/2)*S, (x+w)*S, (y+h)*S], fill=fill)
    if edge: d.arc([x*S, y*S, (x+w)*S, (y+w)*S], 180, 360, fill=edge, width=int(ew*S)); d.line([x*S, (y+w/2)*S, x*S, (y+h)*S], fill=edge, width=int(ew*S)); d.line([(x+w)*S, (y+w/2)*S, (x+w)*S, (y+h)*S], fill=edge, width=int(ew*S))
bricks(0, 0, 256, 256, 28, 7)                                                    # brick
bricks(256, 0, 128, 256, 28, 4); arch(256+34, 40, 60, 190, WH); arch(256+44, 54, 40, 176, DK)   # win: 흰 테두리의 좁은 창
bricks(384, 0, 128, 256, 28, 4); [d.polygon([((384+64)*S, (20+j*58)*S), ((384+108)*S, (72+j*58)*S), ((384+20)*S, (72+j*58)*S)], fill=WH) for j in range(4)]; [d.polygon([((384+64)*S, (34+j*58)*S), ((384+92)*S, (66+j*58)*S), ((384+36)*S, (66+j*58)*S)], fill=tone(BR, -10)) for j in range(4)]   # zig: 흰 세모 장식
box(512, 0, 256, 128, WH); [box(512, yy, 256, hh, tone(WH, v)) for yy, hh, v in ((0, 10, 8), (10, 3, -50), (13, 30, -4), (43, 3, -40), (46, 40, 4), (86, 4, -46), (90, 38, -12))]; [box(512+i*16+4, 92, 8, 30, tone(BR, 0)) for i in range(16)]   # band: 흰 띠와 벽돌 이빨
box(512, 128, 256, 128, BR); bricks(512, 128, 256, 128, 14, 7); [arch(512+i*64+6, 132, 52, 124, WH) for i in range(4)]; [arch(512+i*64+13, 142, 38, 114, tone(BR, -24)) for i in range(4)]; [arch(512+i*64+21, 156, 22, 100, tone(GN, 0)) for i in range(4)]   # koko: 겹겹의 둥근 박공(코코시니크)
box(768, 0, 256, 256, GN)                                                        # groof: 초록 지붕(세로 이음)
for i in range(16): box(768+i*16, 0, 2, 256, tone(GN, -30)); box(768+i*16+2, 0, 1.5, 256, tone(GN, 24))
# 양파 지붕 여덟 가지(예전 장면의 색 조합 그대로) + 금
CO = [((216, 64, 47), (242, 239, 230)), ((47, 127, 74), (240, 200, 58)), ((47, 111, 181), (244, 244, 240)), ((233, 160, 47), (47, 127, 74)), ((200, 58, 52), (47, 111, 181)), ((58, 154, 138), (232, 216, 160)), ((47, 127, 74), (216, 64, 47)), ((240, 200, 58), (47, 111, 181))]
for k, (c0, c1) in enumerate(CO):   # 한 칸씩 따로 그려 붙입니다(옆 칸으로 번지지 않게)
    T_ = Image.new('RGB', (128*S, 128*S), c0); e = ImageDraw.Draw(T_); kind = k % 3
    if kind == 0:   # 비스듬히 감긴 줄
        for i in range(-2, 5): e.polygon([(i*64*S, 128*S), ((i*64+32)*S, 128*S), ((i*64+96)*S, 0), ((i*64+64)*S, 0)], fill=c1)
    elif kind == 1:   # 마름모 돋을무늬
        for i in range(5):
            for jj in range(5): cx, cy = i*32+(16 if jj % 2 else 0), jj*32; e.polygon([(cx*S, (cy-15)*S), ((cx+15)*S, cy*S), (cx*S, (cy+15)*S), ((cx-15)*S, cy*S)], fill=c1); e.polygon([(cx*S, (cy-15)*S), ((cx+15)*S, cy*S), (cx*S, cy*S)], fill=tone(c1, 22)); e.polygon([(cx*S, (cy+15)*S), ((cx-15)*S, cy*S), (cx*S, cy*S)], fill=tone(c1, -30))
    else:   # 가로 줄과 세로 골
        for jj in range(4): e.rectangle([0, jj*32*S, 128*S, (jj*32+16)*S-1], fill=c1)
        for i in range(8): e.rectangle([i*16*S, 0, (i*16+1.5)*S, 128*S], fill=tone(c0, -40))
    im.paste(T_, ((k % 4)*128*S, (256+(k//4)*128)*S))
d = ImageDraw.Draw(im)
box(512, 256, 256, 128, GD); [box(512+i*16, 256, 2, 128, tone(GD, -40)) for i in range(16)]   # gold: 금빛 양파
box(768, 256, 256, 128, (176, 58, 44)); [box(768+i*32, 256, 5, 128, GN) for i in range(8)]; [box(768+i*32+5, 256, 2, 128, WH) for i in range(8)]; [box(768, 256+20+j*36, 256, 3, tone(WH, -10)) for j in range(3)]   # tent: 천막 지붕(붉은 바탕, 초록 갈빗대)
box(512, 384, 256, 128, (236, 242, 248)); box(768, 384, 256, 128, DK)             # snow, dark
bricks(0, 512, 512, 256, 8, 4, (196, 188, 174), (140, 132, 120), 1.2, 10)         # stone: 밑단의 큰 돌
box(512, 512, 256, 256, CR); [box(512, 512+yy, 256, hh, tone(CR, v)) for yy, hh, v in ((0, 8, 12), (8, 3, -44), (120, 6, 10), (126, 3, -40), (246, 10, -16))]   # gum: 크림색 긴 건물 한 칸(둥근 창 두 층)
for j in range(2):
    for i in range(3): arch(512+14+i*82, 512+22+j*120, 64, 92, tone(CR, 26)); arch(512+22+i*82, 512+30+j*120, 48, 84, (52, 62, 76))
bricks(768, 512, 256, 256, 26, 6); box(768, 512, 256, 26, WH); box(768, 538, 256, 3, tone(WH, -50))   # kwall: 성벽
CX, CY = 128, 896; box(0, 768, 256, 256, DK); d.ellipse([(CX-112)*S, (CY-112)*S, (CX+112)*S, (CY+112)*S], outline=GD, width=9*S)   # kclock: 탑의 시계(검은 판, 금빛 눈금). 12개 눈금만 그리고 숫자는 없습니다
for k in range(12): a = k/12*2*math.pi; d.line([(CX+math.sin(a)*78)*S, (CY-math.cos(a)*78)*S, (CX+math.sin(a)*98)*S, (CY-math.cos(a)*98)*S], fill=GD, width=(8 if k % 3 == 0 else 5)*S)
box(256, 768, 256, 256, (104, 106, 112)); [box(256+i*16+(8 if j % 2 else 0), 768+j*12, 15, 11, tone((104, 106, 112), random.uniform(-14, 12))) for i in range(-1, 16) for j in range(22)]   # cobble: 광장의 돌
box(512, 768, 512, 256, WH)                                                       # white
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1, n2 = fb(1024, 7), fb(1024, 6, 2); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); m = np.ones((1024, 1024, 1), np.float32); m[256:512, :768] = .35; m[768:, :256] = .2
a *= (1 + (.05*n1 + .025*gr)[..., None]*m); fr = np.clip(n2*.5-.2, 0, 1)[..., None]*m; a = a*(1-fr*.18) + np.array((236, 240, 246), np.float32)*fr*.18   # 서리
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/ru_atlas.jpg', quality=88)
