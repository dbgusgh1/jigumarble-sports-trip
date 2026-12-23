# 궁궐 무늬 그림(단청, 문살, 기와, 화강암)을 파이썬으로 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
out = sys.argv[1]; S = 2; N = 1024 * S; random.seed(4); rng = np.random.default_rng(4)
G, GD, R, RD, O, B, Y, W, K = (52,128,108), (28,82,72), (150,52,36), (104,34,26), (222,104,52), (44,92,160), (232,186,84), (240,234,218), (26,24,24)
im = Image.new('RGB', (N, N), RD); d = ImageDraw.Draw(im)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
def lotus(cx, cy, r, cols):  # 연꽃 무늬
    for k, (c, f) in enumerate(cols):
        n = 8; q = r * f
        for i in range(n):
            a = i / n * 6.283 + k * .39; x, y = cx + math.cos(a)*q*.62, cy + math.sin(a)*q*.62; e = q * .42
            d.ellipse([(x-e)*S, (y-e)*S, (x+e)*S, (y+e)*S], fill=c, outline=W, width=S)
    d.ellipse([(cx-r*.22)*S, (cy-r*.22)*S, (cx+r*.22)*S, (cy+r*.22)*S], fill=Y, outline=K, width=S)
def beam(x, y, w, h, n):  # 머리초가 양 끝에 있는 보
    box(x, y, w, h, G); box(x, y, w, h*.07, K); box(x, y+h*.93, w, h*.07, K); box(x, y+h*.07, w, h*.05, W); box(x, y+h*.88, w, h*.05, W)
    for i in range(n):
        x0 = x + w*i/n; L = w/n; cy = y + h/2
        for s in (0, 1):
            X = lambda t: x0 + (t if not s else L - t)
            for t, tw, c in [(0, .035, K), (.035, .03, O), (.065, .02, W), (.085, .045, B), (.13, .015, W), (.145, .035, Y), (.18, .012, K)]:
                a, b = X(t*L), X((t+tw)*L); d.rectangle([min(a,b)*S, (y+h*.12)*S, max(a,b)*S, (y+h*.88)*S], fill=c)
            for q, c in [(.40, O), (.35, W), (.32, R), (.24, Y), (.19, B)]:
                r = h*q; xx = X(.192*L); d.pieslice([(xx-r*1.5)*S, (cy-r)*S, (xx+r*1.5)*S, (cy+r)*S], -90 if not s else 90, 90 if not s else 270, fill=c)
        for t in (.42, .58):
            d.line([(x0+L*t)*S, (y+h*.3)*S, (x0+L*(.5))*S, (cy)*S, (x0+L*t)*S, (y+h*.7)*S], fill=GD, width=2*S)
beam(0, 0, 1024, 128, 2); beam(0, 128, 1024, 64, 6)
# 꽃살문
box(0, 192, 256, 384, RD); box(10, 200, 236, 368, R)
for k in range(2):
    x = 16 + k*114; box(x, 206, 110, 244, (24, 46, 42)); x1, y1, w1, h1 = x+4, 210, 102, 236; step = 17
    clip = Image.new('L', im.size, 0); ImageDraw.Draw(clip).rectangle([x1*S, y1*S, (x1+w1)*S, (y1+h1)*S], fill=255); lay = im.copy(); L = ImageDraw.Draw(lay)
    for q in range(-20, 36): 
        a = q*step; L.line([(x1+a)*S, y1*S, (x1+a+h1)*S, (y1+h1)*S], fill=(66,138,112), width=4*S); L.line([(x1+a)*S, y1*S, (x1+a-h1)*S, (y1+h1)*S], fill=(66,138,112), width=4*S)
    for j in range(0, 29):
        for i in range(0, 14):
            if (i+j) % 2 == 0: cx, cy = x1+i*step/2, y1+j*step/2; e = 4.6; L.ellipse([(cx-e)*S, (cy-e)*S, (cx+e)*S, (cy+e)*S], fill=O if (i//2+j)%2 else Y)
    im.paste(lay, (0, 0), clip); d = ImageDraw.Draw(im); d.rectangle([x*S, 206*S, (x+110)*S, 450*S], outline=GD, width=4*S)
    box(x, 458, 110, 104, G); d.rectangle([(x+5)*S, 463*S, (x+105)*S, 557*S], outline=W, width=2*S); lotus(x+55, 510, 34, [(B, 1), (O, .72)])
# 서까래 마구리
box(256, 192, 128, 128, G); d.ellipse([258*S, 194*S, 382*S, 318*S], fill=GD); d.ellipse([262*S, 198*S, 378*S, 314*S], fill=G, outline=W, width=3*S); lotus(320, 256, 44, [(O, 1), (W, .6)])
box(384, 192, 128, 128, GD); d.rectangle([392*S, 200*S, 504*S, 312*S], fill=(58,140,118), outline=W, width=4*S)
for t in range(4): d.polygon([((448+math.cos(t*1.571+.785)*52)*S, (256+math.sin(t*1.571+.785)*52)*S), ((448+math.cos(t*1.571+1.4)*20)*S, (256+math.sin(t*1.571+1.4)*20)*S), ((448+math.cos(t*1.571+.17)*20)*S, (256+math.sin(t*1.571+.17)*20)*S)], fill=O if t%2 else Y)
# 공포(지붕 받침)
for k, (c0, c1) in enumerate([(G, O), (B, Y)]):
    x = 512 + k*256; box(x, 192, 256, 128, c0); d.rectangle([(x+6)*S, 198*S, (x+250)*S, 314*S], outline=W, width=3*S)
    for q, c in [(56, K), (52, c1), (40, W), (34, R), (20, Y)]: d.ellipse([(x+128-q*1.7)*S, (256-q*.8)*S, (x+128+q*1.7)*S, (256+q*.8)*S], fill=c)
box(256, 320, 256, 256, R)                                                     # 붉은 기둥
def stones(x, y, w, h, rows, cols, base, gap):                                 # 화강암 쌓기
    box(x, y, w, h, (120,114,104)); H = h/rows
    for r in range(rows):
        q = x - random.random()*w/cols*.5
        while q < x + w:
            L = w/cols*random.uniform(.8, 1.25); v = random.uniform(-14, 12); a, b = max(q+gap, x), min(q+L-gap, x+w)
            if b > a: d.rounded_rectangle([a*S, (y+r*H+gap)*S, b*S, (y+(r+1)*H-gap)*S], 2*S, fill=tuple(int(c+v) for c in base))
            q += L
stones(512, 320, 512, 256, 4, 5, (204,196,182), 1.4)
# 기와: 세로로 이어지는 마디
for i in range(16):
    y = 576 + i*28; v = random.randint(-7, 7); box(0, y, 256, 28, (82+v, 88+v, 96+v)); box(0, y+22, 256, 6, (46, 50, 56)); box(0, y, 256, 3, (112, 118, 126))
box(256, 576, 256, 128, (232, 226, 212)); box(256, 576, 256, 14, (70, 74, 80)); box(256, 690, 256, 14, (70, 74, 80))  # 마루
box(256, 704, 256, 128, (44, 104, 90)); [box(256+i*32, 704, 3, 128, (24, 62, 54)) for i in range(8)]                 # 처마 밑 널
box(512, 576, 256, 160, (28, 26, 30)); d.rectangle([516*S, 580*S, 764*S, 732*S], outline=O, width=6*S); d.rectangle([526*S, 590*S, 754*S, 722*S], outline=G, width=5*S)
import subprocess
fp = subprocess.run(['fc-match', '-f', '%{file}|%{index}', 'serif:lang=ko:bold'], capture_output=True, text=True).stdout.split('|'); F = ImageFont.truetype(fp[0], 76*S, index=int(fp[1]) & 0xffff)
for i, ch in enumerate('殿政勤'): d.text(((565+i*75)*S, 656*S), ch, font=F, fill=Y, anchor='mm')
box(768, 576, 256, 160, (206, 200, 188)); box(512, 736, 256, 288, (128, 52, 40)); [box(512+i*32, 736, 2, 288, (74, 28, 22)) for i in range(8)]   # 화강암 민무늬, 판벽
box(768, 736, 256, 288, (236, 226, 202)); box(256, 832, 256, 192, (60, 64, 70))                                      # 회벽, 치미
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (3+i); s += am * np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s - s.mean()) / s.std()
n1 = fb(1024, 7); gr = rng.normal(0, 1, (1024, 1024)).astype(np.float32); streak = np.asarray(Image.fromarray(rng.random((12, 512)).astype(np.float32)).resize((1024, 1024), 3)) - .5
m = 1 + .055*n1 + .03*gr + .13*streak; a *= m[..., None]; stone = np.zeros((1024, 1024, 1), np.float32); stone[320:576, 512:] = 1; stone[576:736, 768:] = 1; a += stone * gr[..., None] * 9
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + '/kr_atlas.jpg', quality=86)
