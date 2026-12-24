# 만리장성의 성벽 한 토막과 망루를 블렌더로 지어 GLB로 내보냅니다: python3 wall.py <저장할 폴더>
# 성벽 토막은 길이 6m(z -3~3)이고, 게임에서 산등성이를 따라 기울여(세로는 곧게) 이어 붙입니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; random.seed(9)
atlas(dict(brick=(0,0,512,384), stone=(512,1,512,190), walk=(514,194,508,188), dark=(8,392,240,240), cap=(258,386,252,124), merlon=(258,514,252,124), tile=(4,644,248,184), wood=(260,644,248,184), rock=(516,388,504,248), rough=(516,644,504,376), plaster=(4,836,504,184)))
WH, HW = 5.6, 2.7   # 성 위 길 높이, 반 너비
def segment(hq, L=6.):
    b = B(); z0, z1 = -L/2, L/2; base = -7.
    for sx in (-1, 1):   # 옆벽: 아래가 살짝 넓고, 밑은 큰 돌
        X = lambda y: sx*(HW+.32*(1-(y-base)/(WH-base)))
        for (ya, yb, reg, vr) in ((base, 0, 'stone', 1), (0, 1.3, 'stone', .5), (1.3, 3.5, 'brick', .5), (3.5, WH, 'brick', .5)):
            v0 = 1 if reg == 'stone' else (1-(ya-1.3)/4.3); v1 = (1-vr) if reg == 'stone' else (1-(yb-1.3)/4.3)
            for k in range(2): za, zb = z0+L*k/2, z0+L*(k+1)/2; b.face([(X(ya), ya, za), (X(ya), ya, zb), (X(yb), yb, zb), (X(yb), yb, za)], reg, (sx, 0, 0), uv=((k/2*.75, v0), ((k+1)/2*.75, v0), ((k+1)/2*.75, v1), (k/2*.75, v1)))
    for k in range(2):
        za, zb = z0+L*k/2, z0+L*(k+1)/2
        for i in range(3): xa, xb = -HW+.5+(2*HW-1)*i/3, -HW+.5+(2*HW-1)*(i+1)/3; b.face([(xa, WH, zb), (xb, WH, zb), (xb, WH, za), (xa, WH, za)], 'walk', (0, 1, 0), uv=((i/3*.6, k/2), ((i+1)/3*.6, k/2), ((i+1)/3*.6, (k+1)/2), (i/3*.6, (k+1)/2)))
    def slab(xc, th, ya, yb, za, zb, reg, top='cap', ends=True):   # 서 있는 벽 조각
        xa, xb = xc-th/2, xc+th/2; uu = (zb-za)/3
        b.face([(xb, ya, za), (xb, ya, zb), (xb, yb, zb), (xb, yb, za)], reg, (1, 0, 0), uv=((0, 1), (uu, 1), (uu, 1-(yb-ya)/2), (0, 1-(yb-ya)/2))); b.face([(xa, ya, za), (xa, ya, zb), (xa, yb, zb), (xa, yb, za)], reg, (-1, 0, 0), uv=((0, 1), (uu, 1), (uu, 1-(yb-ya)/2), (0, 1-(yb-ya)/2)))
        b.face([(xa, yb, za), (xb, yb, za), (xb, yb, zb), (xa, yb, zb)], top, (0, 1, 0), uv=((0, 0), (.2, 0), (.2, .08), (0, .08)))
        if ends: b.face([(xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za)], reg, (0, 0, -1), uv=((0, 1), (.2, 1), (.2, 1-(yb-ya)/2), (0, 1-(yb-ya)/2))); b.face([(xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)], reg, (0, 0, 1), uv=((0, 1), (.2, 1), (.2, 1-(yb-ya)/2), (0, 1-(yb-ya)/2)))
    slab(HW-.25, .5, WH, WH+.85, z0, z1, 'merlon', ends=False); slab(-HW+.25, .5, WH, WH+1.1, z0, z1, 'merlon', ends=False)   # 바깥 여장의 밑단, 안쪽 낮은 담
    n = 3
    for i in range(n): c = z0+L*(i+.5)/n; slab(HW-.25, .5, WH+.85, WH+1.95, c-.72, c+.72, 'merlon'); b.face([(HW+.01, WH+1.2, c-.12), (HW+.01, WH+1.2, c+.12), (HW+.01, WH+1.6, c+.12), (HW+.01, WH+1.6, c-.12)], 'dark', (1, 0, 0), uv=((.4, .4), (.5, .4), (.5, .5), (.4, .5))) if hq else 0
    return b
def opening(b, X, n, t, x0, x1, ya, yb, ops, reg, hq, dp=.9, rep=1):   # 둥근 창과 문이 뚫린 벽면. ops: (가운데 x, 너비, 바닥 y, 높이)
    S = 8 if hq else 4; cuts = sorted({x0, x1, *[e for (c, w, y, h) in ops for e in (c-w/2, c+w/2)]}); U = lambda x: (x-x0)/(x1-x0)*rep; V = lambda y: 1-(y-ya)/(yb-ya)
    for q in range(len(cuts)-1):
        a, c = cuts[q], cuts[q+1]; op = [o for o in ops if abs((o[0]-o[1]/2)-a) < 1e-6]
        if not op:
            for j in range(3): y0, y1 = ya+(yb-ya)*j/3, ya+(yb-ya)*(j+1)/3; b.face([X(a, y0), X(c, y0), X(c, y1), X(a, y1)], reg, n, uv=((U(a), V(y0)), (U(c), V(y0)), (U(c), V(y1)), (U(a), V(y1))))
            continue
        cx, w, oy, oh = op[0]; r = w/2; ys = oy+oh-r
        if oy > ya+.01: b.face([X(a, ya), X(c, ya), X(c, oy), X(a, oy)], reg, n, uv=((U(a), V(ya)), (U(c), V(ya)), (U(c), V(oy)), (U(a), V(oy))))
        P = [(cx-r*math.cos(j/S*math.pi), ys+r*math.sin(j/S*math.pi)) for j in range(S+1)]
        for j in range(S):
            (xa, y0), (xb, y1) = P[j], P[j+1]; b.face([X(xa, y0), X(xb, y1), X(xb, yb), X(xa, yb)], reg, n, uv=((U(xa), V(y0)), (U(xb), V(y1)), (U(xb), V(yb)), (U(xa), V(yb))))
            m = t*(cx-(xa+xb)/2)+Vector((0, ys-(y0+y1)/2, 0)); b.face([X(xa, y0), X(xb, y1), X(xb, y1, -dp), X(xa, y0, -dp)], 'cap', m if m.length > 1e-6 else (0, -1, 0), uv=((j/S, .3), ((j+1)/S, .3), ((j+1)/S, .9), (j/S, .9)))
        for sx in (-1, 1): b.face([X(cx+sx*r, oy), X(cx+sx*r, oy, -dp), X(cx+sx*r, ys, -dp), X(cx+sx*r, ys)], 'merlon', t*-sx)
        b.face([X(cx-r, oy), X(cx+r, oy), X(cx+r, oy, -dp), X(cx-r, oy, -dp)], 'walk', (0, 1, 0), uv=((0, 0), (.2, 0), (.2, .2), (0, .2))); b.face([X(cx-r, oy, -dp), X(cx+r, oy, -dp), X(cx+r, oy+oh, -dp), X(cx-r, oy+oh, -dp)], 'dark', n, uv=((.3, .9), (.7, .9), (.7, .1), (.3, .1)))
def tower(hq):   # 망루: 아래는 돌, 위는 벽돌. 층마다 둥근 창, 위에는 여장
    b = B(); W0, W1, H, base = 5.2, 4.6, 15.5, -7.
    for side in range(4):
        a = side*math.pi/2; C, S_ = math.cos(a), math.sin(a); t = Vector((C, 0, -S_)); n = Vector((S_, 0, C)); hw = lambda y: W0+(W1-W0)*(y-base)/(H-base)
        X0 = lambda x, y, w=0: t*x*hw(y)/W1+n*(hw(y)+w)+Vector((0, y, 0))
        for (ya, yb, reg) in ((base, 0, 'stone'), (0, 2.2, 'stone')):
            for k in range(2): xa, xb = -W1+2*W1*k/2, -W1+2*W1*(k+1)/2; b.face([X0(xa, ya), X0(xb, ya), X0(xb, yb), X0(xa, yb)], reg, n, uv=((k/2, 1), ((k+1)/2, 1), ((k+1)/2, .2 if ya < 0 else .5), (k/2, .2 if ya < 0 else .5)))
        ops = [(0, 1.5, WH+.05, 2.7)] if side % 2 == 0 else [(-2.4, 1.2, WH+.9, 1.9), (0, 1.2, WH+.9, 1.9), (2.4, 1.2, WH+.9, 1.9)]
        opening(b, lambda x, y, w=0: X0(x, y, w), n, t, -W1, W1, 2.2, WH+4.2, [], 'brick', hq, rep=2.2) if 0 else 0
        opening(b, X0, n, t, -W1, W1, 2.2, WH+3.9, ops, 'brick', hq, rep=2.2)
        opening(b, X0, n, t, -W1, W1, WH+3.9, H-1.9, [(-2.5, 1.1, WH+5.0, 1.8), (0, 1.1, WH+5.0, 1.8), (2.5, 1.1, WH+5.0, 1.8)], 'brick', hq, rep=2.2)
        b.face([X0(-W1-.25, H-1.9, .0), X0(W1+.25, H-1.9, .0), X0(W1+.25, H-1.55, .28), X0(-W1-.25, H-1.55, .28)], 'cap', n+Vector((0, -.4, 0))); b.face([X0(-W1-.25, H-1.55, .28), X0(W1+.25, H-1.55, .28), X0(W1+.25, H-1.2, .28), X0(-W1-.25, H-1.2, .28)], 'cap', n)
        # 여장
        P = lambda x, y, w: t*x+n*(W1+w)+Vector((0, y, 0)); yb_ = H-1.2
        for (xa, xb, ya, yb) in [(-W1-.28, W1+.28, yb_, yb_+.8)]+[(-W1+2*W1*(i+.5)/5-.62, -W1+2*W1*(i+.5)/5+.62, yb_+.8, yb_+1.9) for i in range(5)]:
            b.face([P(xa, ya, .28), P(xb, ya, .28), P(xb, yb, .28), P(xa, yb, .28)], 'merlon', n, uv=((0, 1), ((xb-xa)/3, 1), ((xb-xa)/3, 1-(yb-ya)/2), (0, 1-(yb-ya)/2))); b.face([P(xa, ya, -.22), P(xb, ya, -.22), P(xb, yb, -.22), P(xa, yb, -.22)], 'merlon', -n, uv=((0, 1), ((xb-xa)/3, 1), ((xb-xa)/3, 1-(yb-ya)/2), (0, 1-(yb-ya)/2))); b.face([P(xa, yb, .28), P(xb, yb, .28), P(xb, yb, -.22), P(xa, yb, -.22)], 'cap', (0, 1, 0), uv=((0, 0), (.2, 0), (.2, .08), (0, .08)))
            if yb > yb_+1: [b.face([P(xe, ya, .28), P(xe, ya, -.22), P(xe, yb, -.22), P(xe, yb, .28)], 'merlon', t*sg, uv=((0, 1), (.15, 1), (.15, .5), (0, .5))) for xe, sg in ((xa, -1), (xb, 1))]
    for i in range(3):
        for j in range(3): xa, xb, za, zb = -W1+2*W1*i/3, -W1+2*W1*(i+1)/3, -W1+2*W1*j/3, -W1+2*W1*(j+1)/3; b.face([(xa, H-1.2, zb), (xb, H-1.2, zb), (xb, H-1.2, za), (xa, H-1.2, za)], 'walk', (0, 1, 0), uv=((i/3, j/3), ((i+1)/3, j/3), ((i+1)/3, (j+1)/3), (i/3, (j+1)/3)))
    return b
def hut(hq):   # 망루 위의 작은 집: 붉은 널벽과 기와지붕(맞배)
    b = B(); w, d, h, y = 2.6, 2.1, 2.7, 0
    for side in range(4):
        a = side*math.pi/2; C, S_ = math.cos(a), math.sin(a); t = Vector((C, 0, -S_)); n = Vector((S_, 0, C)); hw, dp = (w, d) if side % 2 == 0 else (d, w)
        X = lambda x, yy, ww=0: t*x+n*(dp+ww)+Vector((0, yy, 0)); opening(b, X, n, t, -hw, hw, 0, h, [(0, 1.1, .05, 2.1)] if side == 0 else [], 'wood', hq, dp=.3)
    R = 9; ro = 3.4; ov = .9
    for sg in (1, -1):
        for i in range(R):
            f0, f1 = i/R, (i+1)/R; prof = lambda f: (f*(d+ov), h+1.9*(1-f)**1.25-.15)
            (za, ya), (zb, yb) = prof(f0), prof(f1)
            for k in range(4): xa, xb = -ro+2*ro*k/4, -ro+2*ro*(k+1)/4; b.face([(xa, ya, sg*za), (xb, ya, sg*za), (xb, yb, sg*zb), (xa, yb, sg*zb)], 'tile', (0, 1, sg*.5), uv=((k/4, f0), ((k+1)/4, f0), ((k+1)/4, f1), (k/4, f1))); b.face([(xa, ya-.12, sg*za), (xb, ya-.12, sg*za), (xb, yb-.12, sg*zb), (xa, yb-.12, sg*zb)], 'wood', (0, -1, -sg*.2), uv=((0, 0), (.2, 0), (.2, .2), (0, .2)))
        for sx in (-1, 1): b.face([(sx*(w+.02), h, 0), (sx*(w+.02), h, sg*d), (sx*(w+.02), h+.4, sg*d), (sx*(w+.02), h+1.7, 0)], 'plaster', (sx, 0, 0), uv=((0, 1), (.3, 1), (.3, .8), (0, .2)))
    b.box((0, h+1.72, 0), (2*ro+.1, .32, .5), 'cap'); return b
def parapet():   # 광장 둘레의 낮은 담 한 토막(길이 2m, x -1~1)
    b = B(); b.box((0, 0, 0), (2, .85, .55), 'merlon', top='cap', rep=.66); b.box((0, .85, 0), (1.1, .5, .55), 'merlon', top='cap', rep=.36); return b
def rock(seed):
    R = random.Random(seed); b = B(); n, m = 10, 6; K = [[1+R.uniform(-.26, .26) for _ in range(n)] for _ in range(m+1)]
    def P(i, j): th = j/m*math.pi*.62; a = i/n*6.28319; k = K[j][i % n]; return Vector((math.cos(a)*math.sin(th)*k*1.15, (math.cos(th)-.35)*k*.9, math.sin(a)*math.sin(th)*k))
    for j in range(m):
        for i in range(n): c = (P(i, j)+P(i+1, j+1))/2; b.face([P(i, j+1), P(i+1, j+1), P(i+1, j), P(i, j)], 'rock', c+Vector((0, .3, 0)), uv=((i/n, (j+1)/m), ((i+1)/n, (j+1)/m), ((i+1)/n, j/m), (i/n, j/m)))
    return b
if __name__ == '__main__':
    start(); S0 = [sun(38, -95), sun(38, -155)]; T0 = [sun(38, -125)]   # 성벽은 구불구불 돌아가므로 해를 두 방향으로 구워 두고, 게임에서 가까운 쪽을 고릅니다(성벽은 대체로 북쪽으로 뻗음)
    emit('wseg', segment(1), S0, 6.); emit('wseg_lo', segment(0), S0, 6.); emit('wtower', tower(1), T0, 8.); emit('wtower_lo', tower(0), T0, 8.); emit('whut', hut(1), T0, 5.); emit('wpara', parapet(), [sun(38, 55), sun(38, -35)], 3.); emit('crock0', rock(4), [sun(38, 55)], 3.)
    save(out+'/cn_raw.glb')
