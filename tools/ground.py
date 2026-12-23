# 박석(돌 바닥)과 나뭇잎 그림: python3 ground.py <저장할 폴더>
import sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw
out = sys.argv[1]; rng = np.random.default_rng(8); random.seed(8); N = 1024
def fb(n, k0=4, o=6, g=.55):
    s = np.zeros((n, n), np.float32); am = 1.
    for i in range(o):
        k = min(n, k0 * 2**i); a = rng.random((k, k)).astype(np.float32); a = np.pad(a, 2, mode='wrap'); m = n/k; b = cv2.resize(a, None, fx=m, fy=m, interpolation=cv2.INTER_CUBIC); q = int(round(2*m)); s += am * b[q:q+n, q:q+n]; am *= g
    return (s - s.mean()) / s.std()
# 9m x 9m 안에 넓적한 화강암 판
nx, ny = 9, 12; P = np.array([((i + .5 + .5*(j % 2) + rng.uniform(-.3, .3))/nx % 1, (j + .5 + rng.uniform(-.27, .27))/ny) for j in range(ny) for i in range(nx)], np.float32)
wx, wy = fb(N, 6, 4)*.0035, fb(N, 6, 4)*.0035; y, x = np.mgrid[0:N, 0:N].astype(np.float32)/N; x, y = x+wx, y+wy
F1 = np.full((N, N), 9., np.float32); F2 = F1.copy(); I = np.zeros((N, N), int); V1 = np.zeros((N, N, 2), np.float32); V2 = V1.copy()
for q, (a, b) in enumerate(P):
    dx = (x-a+.5) % 1-.5; dy = ((y-b+.5) % 1-.5)*1.28; d = dx*dx+dy*dy; m1 = d < F1; m2 = (~m1) & (d < F2)
    F2 = np.where(m1, F1, np.where(m2, d, F2)); v = np.dstack([dx, dy]); V2 = np.where(m1[..., None], V1, np.where(m2[..., None], v, V2)); V1 = np.where(m1[..., None], v, V1); I[m1] = q; F1 = np.where(m1, d, F1)
e = V2-V1; edge = (F2-F1)/(2*np.maximum(np.linalg.norm(e, axis=2), 1e-5))*9.   # 틈까지 거리(미터)
w = np.clip((edge-.022-.012*fb(N, 16, 4))/.05, 0, 1); w = w*w*(3-2*w); tone = rng.uniform(-1, 1, len(P))[I]; tl = rng.uniform(-1, 1, (len(P), 2)); tilt = V1[..., 0]*tl[I, 0]+V1[..., 1]*tl[I, 1]
n1, n2, sp = fb(N, 8, 7, .62), fb(N, 32, 5, .7), rng.normal(0, 1, (N, N)).astype(np.float32); sp = cv2.GaussianBlur(sp, (0, 0), .7)*1.8
H = w*(.03+.006*n1+.0022*n2+.12*tilt*.35)+(1-w)*(.002*n1)
g = 164+13*tone+9*n1+5*n2+7*sp; c = np.dstack([g*1.035, g, g*.925]); stain = np.clip(fb(N, 3, 4)-.4, 0, 1)[..., None]; c = c*(1-.16*stain)+np.array([120, 112, 90])*.10*stain
gap = np.dstack([92+12*n2, 92+13*n2, 66+9*n2])*(.8+.1*n1[..., None]); moss = np.clip(fb(N, 5, 4)*.7+.1, 0, 1)[..., None]; gap = gap*(1-moss)+np.dstack([88+10*n2, 104+12*n2, 52+8*n2])*moss; rim = np.clip(1-(edge-.05)/.12, 0, 1)*w; c *= (1-.13*rim)[..., None]
c = c*w[..., None]+gap*(1-w[..., None]); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(out+'/pave.jpg', quality=80)
k = N/9.; gx = (np.roll(H, -1, 1)-np.roll(H, 1, 1))*k/2; gy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))*k/2; n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2)[..., None]; Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(out+'/pave_n.jpg', quality=82, subsampling=0)
# 잎 그림 4칸: 솔잎, 넓은 잎, 꽃, 풀
L = 256; S = 4; A = Image.new('RGBA', (L*4*S, L*S), (0, 0, 0, 0))
def cell(k, fn): im = Image.new('RGBA', (L*S, L*S), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), L*S); A.paste(im, (k*L*S, 0))
def pine(d, n):
    for t in range(9):   # 가지마다 솔잎 다발
        a = -2.7+t*.68; r = n*.29*(1 if t % 2 else .6); cx, cy = n/2+math.cos(a)*r, n*.52+math.sin(a)*r; d.line([n/2, n*.62, cx, cy], fill=(96, 74, 54, 255), width=9)
    for t in range(30):
        a = random.uniform(0, 6.28); r = n*.33*math.sqrt(random.random()); cx, cy = n/2+math.cos(a)*r, n*.5+math.sin(a)*r*.85
        for q in range(40):
            b = random.uniform(0, 6.28); l = n*random.uniform(.08, .14); v = random.randint(120, 225); d.line([cx, cy, cx+math.cos(b)*l, cy+math.sin(b)*l-l*.18], fill=(int(v*.8), v, int(v*.62), 255), width=7)
def leaf(d, cx, cy, l, w, a, c):
    p = []; 
    for i in range(13): t = i/6; s = 1 if t <= 1 else -1; u = t if t <= 1 else 2-t; q = math.sin(u*math.pi)**.8*(1-.35*u)*w*s; p.append((cx+math.cos(a)*u*l-math.sin(a)*q, cy+math.sin(a)*u*l+math.cos(a)*q))
    d.polygon(p, fill=c); d.line([cx, cy, cx+math.cos(a)*l*.92, cy+math.sin(a)*l*.92], fill=tuple(int(x*.8) for x in c[:3])+(255,), width=4)
def broad(d, n):
    for t in range(5): a = -2.6+t*.55; d.line([n/2, n*.92, n/2+math.cos(a)*n*.34, n*.5+math.sin(a)*n*.3], fill=(92, 76, 56, 255), width=9)
    for t in range(130): a = random.uniform(0, 6.28); r = n*.36*math.sqrt(random.random()); v = random.randint(130, 235); leaf(d, n/2+math.cos(a)*r, n*.5+math.sin(a)*r, n*random.uniform(.1, .15), n*.034, a+random.uniform(-.9, .9), (int(v*.86), v, int(v*.6), 255))
def bloom(d, n):
    for t in range(5): a = -2.6+t*.55; d.line([n/2, n*.92, n/2+math.cos(a)*n*.34, n*.5+math.sin(a)*n*.3], fill=(90, 66, 58, 255), width=9)
    for t in range(85):
        a = random.uniform(0, 6.28); r = n*.38*math.sqrt(random.random()); cx, cy = n/2+math.cos(a)*r, n*.5+math.sin(a)*r; e = n*.026; v = random.randint(205, 255); o = random.random()
        for q in range(5): b = o+q*1.2566; x, y = cx+math.cos(b)*e*.85, cy+math.sin(b)*e*.85; d.ellipse([x-e*.72, y-e*.72, x+e*.72, y+e*.72], fill=(v, int(v*.95), int(v*.96), 255))
        d.ellipse([cx-e*.4, cy-e*.4, cx+e*.4, cy+e*.4], fill=(205, 130, 130, 255))
def grass(d, n):
    for t in range(70):
        x = random.uniform(.12, .88)*n; h = n*random.uniform(.45, .95); b = random.uniform(-.2, .2)*n; v = random.randint(120, 230); w = n*.012; d.polygon([(x-w, n), (x+w, n), (x+w*.6+b*.4, n-h*.6), (x+b, n-h), (x-w*.6+b*.4, n-h*.6)], fill=(int(v*.85), v, int(v*.5), 255))
for i, f in enumerate((pine, broad, bloom, grass)): cell(i, f)
im = np.asarray(A.resize((L*4, L), Image.LANCZOS)).astype(np.float32); a = im[..., 3:]; rgb = im[..., :3]*a/255
bl = cv2.GaussianBlur(np.dstack([rgb, a[..., 0]/255]), (0, 0), 9); f = bl[..., :3]/np.maximum(bl[..., 3:], 1e-3); im[..., :3] = np.where(a > 8, im[..., :3], f)   # 잎 둘레가 검게 비치지 않게
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(out+'/leaf.webp', quality=80, method=6, exact=True)
