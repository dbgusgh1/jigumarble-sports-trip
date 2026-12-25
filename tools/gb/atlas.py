# 영국 국회의사당과 빅벤 무늬(꿀빛 석회암, 고딕 창과 살, 시계판, 슬레이트 지붕, 금빛 장식)를 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import glob
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(44); rng = np.random.default_rng(44)
ST, JN, GL, SL, GD = (214, 188, 138), (150, 122, 80), (34, 40, 52), (78, 84, 92), (214, 170, 64)   # 석회암, 틈, 유리, 슬레이트, 금
im = Image.new('RGB', (N, N), ST); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def lancet(x, y, w, h, fill, frame=True, bars=2):   # 뾰족 아치 창(위는 두 원호가 만나는 모양)
    r = w; pts = []
    for i in range(13): a = i/12*math.pi/3; pts.append((x+w-r*math.cos(a), y+h*0+w*.87-r*math.sin(a)))
    for i in range(13): a = (12-i)/12*math.pi/3; pts.append((x+r*math.cos(a), y+w*.87-r*math.sin(a)))
    poly = [(x, y+h), (x, y+w*.87)]+pts+[(x+w, y+w*.87), (x+w, y+h)]; d.polygon([(px*S, py*S) for px, py in poly], fill=fill)
    if frame: d.line([(px*S, py*S) for px, py in poly+[poly[0]]], fill=tone(ST, 26), width=int(1.6*S))
    for k in range(1, bars): xx = x+w*k/bars; d.line([xx*S, (y+w*.5)*S, xx*S, (y+h)*S], fill=tone(ST, 10), width=int(1.4*S))
def ashlar(x, y, w, h, rows, cols):
    box(x, y, w, h, JN); H = h/rows
    for r in range(rows):
        L = w/cols; q = x - (L/2 if r % 2 else 0)
        while q < x+w:
            a, b = max(q+.6, x), min(q+L-.6, x+w)
            if b > a: d.rectangle([a*S, (y+r*H+.6)*S, b*S, (y+(r+1)*H-.6)*S], fill=tone(ST, random.uniform(-9, 6)))
            q += L
def panelled(x, y, w, h, cols, rows, win=None):   # 수직 양식: 세로 살과 가로 띠로 나눈 벽. win=창이 들어갈 줄
    box(x, y, w, h, tone(ST, -4)); cw = w/cols; rh = h/rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = x+c*cw, y+r*rh; iswin = win and r in win
            box(x0+2, y0+3, cw-4, rh-5, tone(ST, -16))
            lancet(x0+4, y0+6, cw-8, rh-10, GL if iswin else tone(ST, -30), True, 2 if iswin else 1)
            if iswin:
                for k in range(1, 5): yy = y0+6+(rh-10)*k/5; box(x0+4, yy, cw-8, 1.2, tone(ST, -6))
        box(x, y+r*rh, w, 3, tone(ST, 18)); box(x, y+r*rh+3, w, 1.5, tone(JN, -30))
        for c in range(cols*2): d.ellipse([(x+c*cw/2+cw/4-3)*S, (y+r*rh-1)*S, (x+c*cw/2+cw/4+3)*S, (y+r*rh+5)*S], fill=tone(ST, 26), outline=tone(JN, -20))   # 꽃 장식
    for c in range(cols+1): box(x+c*cw-2, y, 4, h, tone(ST, 16)); box(x+c*cw+2, y, 1, h, tone(JN, -30))
ashlar(0, 0, 256, 256, 10, 3)                                                    # stone
panelled(256, 0, 256, 512, 4, 4, win=(1, 2))                                     # wall: 의사당 벽 한 칸(아래 띠, 창 두 층, 위 띠)
panelled(512, 0, 256, 512, 3, 5)                                                 # shaft: 시계탑 몸통(막힌 살 무늬)
panelled(768, 0, 256, 256, 6, 1); box(768, 256, 256, 256, tone(ST, -8))          # butt(가는 살), para: 총안 난간
for i in range(8): box(768+i*32+4, 256, 16, 30, (150, 170, 196)); box(768+i*32, 286, 32, 4, tone(ST, 20)); lancet(768+i*32+6, 300, 20, 60, tone(ST, -50), True, 1)
box(768, 370, 256, 6, tone(ST, 22)); box(768, 376, 256, 3, tone(JN, -30))
for i in range(16): d.ellipse([(768+i*16+3)*S, 384*S, (768+i*16+13)*S, 394*S], outline=tone(ST, 28), width=S)
box(0, 256, 256, 256, SL)                                                        # roof: 슬레이트(마름모 무늬)
for j in range(22):
    for i in range(14): cx, cy = i*20+(10 if j % 2 else 0), 256+j*12; d.polygon([(cx*S, (cy-7)*S), ((cx+10)*S, cy*S), (cx*S, (cy+7)*S), ((cx-10)*S, cy*S)], outline=tone(SL, -30), fill=tone(SL, random.uniform(-10, 10)))
box(0, 256, 256, 1, SL)
# 시계판: 우윳빛 유리, 검은 로마 숫자, 금빛 테두리
CX, CY, RR = 256, 768, 236; box(0, 512, 512, 512, tone(ST, -8)); box(10, 522, 492, 492, tone(ST, -34)); box(16, 528, 480, 480, tone(ST, 2)); [d.pieslice([(cx_-70)*S, (cy_-70)*S, (cx_+70)*S, (cy_+70)*S], a0, a0+90, fill=tone(GD, -20)) for cx_, cy_, a0 in ((16, 528, 0), (496, 528, 90), (496, 1008, 180), (16, 1008, 270))]; d.ellipse([(CX-RR)*S, (CY-RR)*S, (CX+RR)*S, (CY+RR)*S], fill=GD); d.ellipse([(CX-RR+14)*S, (CY-RR+14)*S, (CX+RR-14)*S, (CY+RR-14)*S], fill=(24, 26, 30)); d.ellipse([(CX-RR+22)*S, (CY-RR+22)*S, (CX+RR-22)*S, (CY+RR-22)*S], fill=(240, 236, 220))
for k in range(60): a = k/60*2*math.pi; r0, r1 = RR-22, RR-(40 if k % 5 == 0 else 32); d.line([(CX+math.sin(a)*r0)*S, (CY-math.cos(a)*r0)*S, (CX+math.sin(a)*r1)*S, (CY-math.cos(a)*r1)*S], fill=(24, 26, 30), width=int((4 if k % 5 == 0 else 1.6)*S))
d.ellipse([(CX-RR+96)*S, (CY-RR+96)*S, (CX+RR-96)*S, (CY+RR-96)*S], outline=(24, 26, 30), width=3*S); d.ellipse([(CX-60)*S, (CY-60)*S, (CX+60)*S, (CY+60)*S], outline=GD, width=4*S)
for k in range(12): a = k/12*2*math.pi; d.line([(CX+math.sin(a)*62)*S, (CY-math.cos(a)*62)*S, (CX+math.sin(a)*138)*S, (CY-math.cos(a)*138)*S], fill=(190, 184, 160), width=2*S)
F = ImageFont.truetype(sorted(glob.glob('/usr/share/fonts/**/*Serif*Bold*.ttf', recursive=True) or glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True))[0], 46*S)
for k, t in enumerate(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):   # 숫자는 시계 방향으로, 글자의 아래가 가운데를 보게
    a = k/12*2*math.pi; tw = int(d.textlength(t, font=F))+8*S; L = Image.new('RGBA', (tw, 56*S), (0, 0, 0, 0)); ImageDraw.Draw(L).text((tw/2, 28*S), t, font=F, fill=(20, 22, 26, 255), anchor='mm'); L = L.rotate(-math.degrees(a), expand=True, resample=Image.BICUBIC)
    px, py = (CX+math.sin(a)*166)*S, (CY-math.cos(a)*166)*S; im.paste(L, (int(px-L.width/2), int(py-L.height/2)), L)
d = ImageDraw.Draw(im)
box(512, 512, 256, 256, tone(ST, -30))                                           # belfry: 종루의 뚫린 아치와 빗살
for i in range(4): lancet(512+i*64+8, 530, 48, 230, (26, 28, 34), True, 1); [box(512+i*64+10, 575+j*22, 44, 5, (64, 60, 52)) for j in range(9)]
box(768, 512, 256, 256, (52, 58, 66))                                            # spire: 어두운 지붕 + 금빛 줄
for i in range(5): box(768+i*64-2, 512, 4, 256, GD)
for j in range(4): box(768, 512+40+j*60, 256, 3, tone(GD, -30)); [lancet(768+i*64+22, 512+52+j*60, 20, 34, GD, False, 1) for i in range(4) if j % 2 == 0]
box(512, 768, 256, 128, GD); box(512, 896, 128, 128, (30, 32, 36)); box(640, 896, 128, 128, (74, 118, 96)); [box(640+i*16, 896, 2, 128, (54, 92, 74)) for i in range(8)]; box(640, 896, 128, 10, (96, 140, 116))   # gold, dark, green(다리의 초록 쇠)
box(768, 768, 256, 256, tone(ST, 6)); ashlar(768, 768, 256, 256, 6, 2)           # stone2: 강가 축대의 큰 돌
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1, n2 = fb(1024, 7), fb(1024, 6, 2); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); streak = np.asarray(Image.fromarray(rng.random((10, 384)).astype(np.float32)).resize((1024, 1024), 3)) - .5
m = np.ones((1024, 1024, 1), np.float32); m[512:, :512] = .15; m[768:896, 512:768] = .3
soot = np.clip(n2*.45-.15+streak*1.3, 0, 1)[..., None]*m; a = a*(1-soot*.26) + np.array((110, 100, 86), np.float32)*soot*.26
a *= (1 + (.05*n1 + .025*gr + .06*streak)[..., None]*m)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/gb_atlas.jpg', quality=88)
