# 헝가리 국회의사당과 세체니 다리 무늬를 그립니다: python3 atlas.py <저장할 폴더>
# 위쪽 절반(0~512)은 낮의 색, 아래쪽 절반(512~1024)은 같은 자리의 '밤에 켜지는 창문 불빛'입니다. 셰이더가 아래 절반을 읽어 창을 밝힙니다.
# 강변 바닥 포석(hu_pave.jpg, 이어 붙여 쓰는 512 그림)도 함께 만듭니다.
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw
out = sys.argv[1]; S = 2; random.seed(36); rng = np.random.default_rng(36)
ST, JN, RF, DK, GD = (226, 208, 172), (168, 150, 118), (104, 52, 44), (26, 28, 36), (214, 170, 80)   # 석회암, 틈, 붉은 갈색 지붕, 어둠, 금
im = Image.new('RGB', (1024*S, 512*S), ST); em = Image.new('RGB', (1024*S, 512*S), (0, 0, 0)); d = ImageDraw.Draw(im); e = ImageDraw.Draw(em)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def box(x, y, w, h, c, D=None): (D or d).rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def ashlar(x, y, w, h, rows, cols, base=ST, jn=JN, jit=7):
    box(x, y, w, h, jn); H = h/rows
    for r in range(rows):
        L = w/cols; q = x-(L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+.5, x), min(q+L-.5, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+.5)*S, b*S, (y+(r+1)*H-.5)*S], fill=tone(base, random.uniform(-jit, jit*.6)))
            q += L
def pts(x, y, w, h):   # 뾰족아치 꼴
    yb = y+w*.866; P = [(x, y+h), (x, yb)]+[(x+w-w*math.cos(a/10*math.pi/3), yb-w*math.sin(a/10*math.pi/3)) for a in range(11)]+[(x+w*math.cos(a/10*math.pi/3), yb-w*math.sin(a/10*math.pi/3)) for a in range(10, -1, -1)]+[(x+w, yb), (x+w, y+h)]
    return [(px*S, py*S) for px, py in P]
def win(x, y, w, h, lit=None, frame=True):   # 뾰족아치 창: 돌 테두리, 가운데 창살, 밤에는 따뜻한 불빛
    lit = random.random() < .78 if lit is None else lit
    if frame: d.polygon(pts(x-2.5, y-3, w+5, h+3), fill=tone(ST, 16), outline=tone(JN, -30))
    d.polygon(pts(x, y, w, h), fill=(70, 62, 50) if lit else DK); c = (255, random.randint(176, 214), random.randint(96, 140))
    if lit: e.polygon(pts(x, y, w, h), fill=c)
    for D_, col in ((d, tone(ST, 6)), (e, (0, 0, 0))): box(x+w/2-.7, y+w*.4, 1.4, h-w*.4, col, D_); box(x, y+h*.55, w, 1.2, col, D_)
def bay(x0, y0, w, h):   # 벽 한 칸: 아래 아케이드, 높은 창 두 층, 위의 장식 띠
    ashlar(x0, y0, w, h, 26, 3); box(x0, y0, 10, h, tone(ST, 10)); box(x0+w-10, y0, 10, h, tone(ST, 10)); box(x0+10, y0, 1.5, h, tone(JN, -20)); box(x0+w-11.5, y0, 1.5, h, tone(JN, -20))
    for k in range(4): d.polygon([((x0+18+k*56+j*28)*S, (y0+30)*S) for j in (0,)]+[((x0+18+k*56)*S, (y0+30)*S), ((x0+46+k*56)*S, (y0+30)*S), ((x0+32+k*56)*S, (y0+6)*S)], fill=tone(ST, 14), outline=tone(JN, -30))   # 위의 작은 박공들
    box(x0, y0+30, w, 5, tone(ST, 18)); box(x0, y0+35, w, 2, tone(JN, -34))
    for k in range(3): win(x0+22+k*74, y0+56, 46, 150)
    box(x0, y0+222, w, 6, tone(ST, 18)); box(x0, y0+228, w, 2, tone(JN, -34))
    for k in range(3): win(x0+26+k*74, y0+250, 38, 104)
    box(x0, y0+370, w, 6, tone(ST, 18)); box(x0, y0+376, w, 2, tone(JN, -34))
    for k in range(3): d.polygon(pts(x0+20+k*74, y0+396, 50, 116), fill=(44, 40, 38), outline=tone(JN, -30)); e.polygon(pts(x0+20+k*74, y0+396, 50, 116), fill=(120, 80, 36))   # 아케이드(안쪽에 은은한 불빛)
bay(0, 0, 256, 512)
ashlar(256, 0, 128, 512, 26, 2); [win(256+44, 40+j*118, 40, 84) for j in range(4)]; box(256, 0, 8, 512, tone(ST, 12)); box(376, 0, 8, 512, tone(ST, 12))   # tower
ashlar(384, 0, 128, 256, 13, 2)                                                   # stone
box(384, 256, 128, 256, RF)                                                       # roof: 붉은 갈색 슬레이트
for j in range(20):
    for i in range(11): box(384+i*12+(6 if j % 2 else 0)-6, 256+j*13, 11, 12, tone(RF, random.uniform(-14, 12)))
box(384, 256, 128, 3, GD)
box(512, 0, 256, 256, tone(RF, 8))                                                # dome: 갈빗대가 있는 돔 한 쪽
for j in range(26): box(512, j*10, 256, 1.2, tone(RF, -22))
box(512, 0, 14, 256, (196, 170, 120)); box(754, 0, 14, 256, (196, 170, 120)); [d.ellipse([(512+3)*S, (10+j*24)*S, (512+11)*S, (18+j*24)*S], fill=GD) for j in range(10)]; [d.ellipse([(754+3)*S, (10+j*24)*S, (754+11)*S, (18+j*24)*S], fill=GD) for j in range(10)]
ashlar(512, 256, 128, 256, 16, 2, tone(ST, 4)); [d.polygon([((512+8+i*30)*S, (256+40+j*50)*S), ((512+22+i*30)*S, (256+40+j*50)*S), ((512+15+i*30)*S, (256+22+j*50)*S)], fill=tone(ST, -30)) for i in range(4) for j in range(5)]   # spire: 돌 첨탑(작은 돌기)
ashlar(640, 256, 128, 128, 6, 2); [d.polygon(pts(640+6+i*32, 264, 20, 70), fill=tone(ST, -70)) for i in range(4)]; box(640, 256, 128, 5, tone(ST, 16)); box(640, 340, 128, 4, tone(JN, -30)); [box(640+2+i*16, 348, 10, 36, tone(ST, -26)) for i in range(8)]   # para: 뚫린 난간 띠
box(640, 384, 64, 128, DK); box(704, 384, 64, 128, GD)                            # dark, gold
ashlar(768, 0, 256, 256, 9, 3, (196, 184, 160), (132, 122, 104), 10)               # quay: 강변 축대
ashlar(768, 256, 256, 256, 12, 3, (214, 202, 176), (150, 138, 114), 8); box(768, 256, 256, 10, tone(ST, 10)); box(768, 266, 256, 3, tone(JN, -30))   # pier: 다리 탑의 돌
a = np.asarray(im.resize((1024, 512), Image.LANCZOS)).astype(np.float32)
def fb(w, h, o=5, k0=3):
    s = np.zeros((h, w), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am*np.asarray(Image.fromarray(rng.random((max(2, k//2), k)).astype(np.float32)).resize((w, h), 3)); am *= .6
    return (s-s.mean())/s.std()
n1, n2 = fb(1024, 512, 7), fb(1024, 512, 5, 2); streak = np.asarray(Image.fromarray(rng.random((6, 384)).astype(np.float32)).resize((1024, 512), 3))-.5
a *= (1+(.05*n1+.02*rng.normal(0, 1, (512, 1024))+.05*streak)[..., None]); soot = np.clip(n2*.4-.2+streak, 0, 1)[..., None]; a = a*(1-soot*.14)+np.array((120, 104, 84), np.float32)*soot*.14
full = np.zeros((1024, 1024, 3), np.uint8); full[:512] = np.clip(a, 0, 255).astype(np.uint8); full[512:] = np.asarray(em.resize((1024, 512), Image.LANCZOS))
Image.fromarray(full).save(out+'/hu_atlas.jpg', quality=88)
# 강변 포석: 작은 화강암 돌을 줄지어 깐 바닥(가장자리가 이어지게 그립니다)
P = 512; pv = Image.new('RGB', (P*2, P*2), (92, 88, 82)); q = ImageDraw.Draw(pv); rows = 16; H = P*2/rows
for r in range(rows):
    x = -(H*.8 if r % 2 else 0); cols = 10; L = P*2/cols
    for c in range(cols+1): v = random.uniform(-16, 14); q.rounded_rectangle([x+c*L+3, r*H+3, x+(c+1)*L-3, (r+1)*H-3], 5, fill=(int(150+v), int(144+v), int(134+v)))
    if r % 2: v = random.uniform(-16, 14); q.rounded_rectangle([x+cols*L+3+L, r*H+3, x+(cols+2)*L-3, (r+1)*H-3], 5, fill=(int(150+v), int(144+v), int(134+v)))
b = np.asarray(pv.resize((P, P), Image.LANCZOS)).astype(np.float32); t = rng.random((64, 64)).astype(np.float32); t = np.asarray(Image.fromarray(np.tile(t, (2, 2))).resize((P*2, P*2), 3))[:P, :P]; b *= (.9+.2*t)[..., None]; b += rng.normal(0, 4, (P, P, 1))
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(out+'/hu_pave.jpg', quality=86)
