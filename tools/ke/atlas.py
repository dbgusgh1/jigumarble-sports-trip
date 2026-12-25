# 케냐 사바나 무늬(기린의 얼룩, 얼룩말의 줄, 코끼리의 주름진 살갗, 흰개미집의 붉은 흙, 바위)를 그립니다: python3 atlas.py <저장할 폴더>
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw
out = sys.argv[1]; S = 2; N = 1024*S; random.seed(54); rng = np.random.default_rng(54)
im = Image.new('RGB', (N, N), (150, 140, 128)); d = ImageDraw.Draw(im)
def tone(c, v): return tuple(max(0, min(255, int(q+v))) for q in c)
def box(x, y, w, h, c): d.rectangle([x*S, y*S, (x+w)*S-1, (y+h)*S-1], fill=c)
box(0, 0, 256, 256, (236, 214, 168))                                               # giraffe: 크림색 바탕에 갈색 얼룩 조각
g = 8; pts = {(i, j): (i*32+random.uniform(6, 26), j*32+random.uniform(6, 26)) for i in range(-1, g+1) for j in range(-1, g+1)}
for i in range(g):
    for j in range(g):
        cx, cy = pts[(i, j)]; P = []
        for k in range(7): a = k*2*math.pi/7+random.uniform(-.25, .25); r = random.uniform(10.5, 14.5); P.append(((max(1, min(255, cx+math.cos(a)*r)))*S, (max(1, min(255, cy+math.sin(a)*r)))*S))
        d.polygon(P, fill=tone((158, 96, 50), random.uniform(-16, 14)))
box(256, 0, 256, 256, (240, 236, 226))                                             # zebra: 검은 줄(몸 둘레를 도는 줄)
for j in range(11):
    y = 6+j*23; P = [((256+x)*S, (y+5*math.sin(x*.05+j)+random.uniform(-1, 1))*S) for x in range(0, 257, 16)]; Q = [((256+x)*S, (y+11+5*math.sin(x*.05+j+.4)+random.uniform(-1, 1))*S) for x in range(256, -1, -16)]; d.polygon(P+Q, fill=(30, 26, 26))
box(512, 0, 256, 256, (134, 126, 118))                                             # eleph: 회색 살갗과 주름
for k in range(240): x, y = 512+random.uniform(0, 256), random.uniform(0, 256); L = random.uniform(8, 30); a = random.gauss(0, .5); d.line([(x*S, y*S), ((min(767, x+math.cos(a)*L))*S, (y+math.sin(a)*L)*S)], fill=(104, 97, 90), width=S)
box(768, 0, 256, 256, (122, 88, 64))                                               # earth: 흰개미집의 붉은 흙
for k in range(700): x, y = 768+random.uniform(0, 250), random.uniform(0, 250); r = random.uniform(2, 7); d.ellipse([x*S, y*S, (x+r)*S, (y+r)*S], fill=tone((122, 88, 64), random.uniform(-26, 22)))
box(0, 256, 256, 256, (146, 134, 120))                                             # rock: 바위
for k in range(60): x, y = random.uniform(0, 256), 256+random.uniform(0, 256); L = random.uniform(20, 70); a = random.uniform(0, 3.14); d.line([(x*S, y*S), (max(0, min(255, x+math.cos(a)*L))*S, max(256, min(511, y+math.sin(a)*L))*S)], fill=(98, 90, 80), width=S)
box(256, 256, 128, 128, (44, 38, 34)); box(384, 256, 128, 128, (236, 226, 204)); box(256, 384, 128, 128, (96, 62, 38)); box(384, 384, 128, 128, (222, 198, 150))   # hoof, ivory, mane, tan
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
def fb(n, o=5, k0=3):
    s = np.zeros((n, n), np.float32); am = 1
    for i in range(o): k = 2 ** (k0+i); s += am*np.asarray(Image.fromarray(rng.random((k, k)).astype(np.float32)).resize((n, n), 3)); am *= .6
    return (s-s.mean())/s.std()
n1, n2 = fb(1024, 7), fb(1024, 5, 2); a *= (1+(.05*n1+.02*rng.normal(0, 1, (1024, 1024)))[..., None]); m = np.zeros((1024, 1024, 1), np.float32); m[:512, 768:] = 1; m[256:512, :256] = 1; a *= 1+m*(.12*n2[..., None])
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out+'/ke_atlas.jpg', quality=88)
