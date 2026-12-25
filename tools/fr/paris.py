# 파리의 오스만 양식 건물 세 가지와 에펠탑을 블렌더로 지어 GLB로 내보냅니다: python3 paris.py <저장할 폴더>
# 건물은 앞면(+z)이 길 쪽이고 길이 25.8m, 깊이 16m. 길 양쪽에 돌려 놓으므로 해를 두 방향으로 굽습니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]
ATL = dict(stone=(2,2,508,252), rust=(0,257,512,126), win=(513,1,126,254), win2=(641,1,126,254), shop=(769,1,254,254), door=(513,257,126,254), iron=(640,257,384,62), band=(640,321,384,62), zinc=(2,386,508,252), dormer=(514,514,124,124), awn0=(642,386,124,126), awn1=(770,386,124,126), awn2=(898,386,124,126), chim=(642,514,124,124), top=(772,516,248,120), pil=(2,642,124,380), stone2=(130,770,380,252), plain=(516,644,504,376))
LEN, DEP = 25.8, 16.
def row(b, x0, x1, ya, yb, ops, reg, hq, dp=.32, rep=2.):   # 창이 뚫린 벽 한 층. ops: (가운데 x, 너비, 바닥 y, 높이, 그림, 둥근 윗부분)
    n = Vector((0, 0, 1)); X = lambda x, y, w=0: Vector((x, y, w)); U = lambda x: (x-x0)/(x1-x0)*rep; V = lambda y: 1-(y-ya)/(yb-ya)
    cuts = sorted({x0, x1, *[e for o in ops for e in (o[0]-o[1]/2, o[0]+o[1]/2)]})
    for q in range(len(cuts)-1):
        a, c = cuts[q], cuts[q+1]; op = [o for o in ops if abs((o[0]-o[1]/2)-a) < 1e-6]
        if not op: b.face([X(a, ya), X(c, ya), X(c, yb), X(a, yb)], reg, n, uv=((U(a), V(ya)), (U(c), V(ya)), (U(c), V(yb)), (U(a), V(yb)))); continue
        cx, w, oy, oh, tex, arch = op[0]; r = w/2; yt = oy+oh
        if oy > ya+.01: b.face([X(a, ya), X(c, ya), X(c, oy), X(a, oy)], reg, n, uv=((U(a), V(ya)), (U(c), V(ya)), (U(c), V(oy)), (U(a), V(oy))))
        if arch and hq:
            S = 5; ys = yt-r; P = [(cx-r*math.cos(j/S*math.pi), ys+r*math.sin(j/S*math.pi)) for j in range(S+1)]
            for j in range(S): (xa, y0), (xb, y1) = P[j], P[j+1]; b.face([X(xa, y0), X(xb, y1), X(xb, yb), X(xa, yb)], reg, n, uv=((U(xa), V(y0)), (U(xb), V(y1)), (U(xb), V(yb)), (U(xa), V(yb)))); b.face([X(xa, y0), X(xb, y1), X(xb, y1, -dp), X(xa, y0, -dp)], 'pil', Vector((cx-(xa+xb)/2, ys-(y0+y1)/2-.01, 0)), uv=((0, .2), (.2, .2), (.2, .3), (0, .3)))
            yj = ys
        else:
            if yt < yb-.01: b.face([X(a, yt), X(c, yt), X(c, yb), X(a, yb)], reg, n, uv=((U(a), V(yt)), (U(c), V(yt)), (U(c), V(yb)), (U(a), V(yb))))
            if hq: b.face([X(a, yt), X(c, yt), X(c, yt, -dp), X(a, yt, -dp)], 'pil', (0, -1, 0), uv=((0, .2), (.2, .2), (.2, .3), (0, .3)))
            yj = yt
        if hq:
            for sx in (-1, 1): b.face([X(cx+sx*r, oy), X(cx+sx*r, oy, -dp), X(cx+sx*r, yj, -dp), X(cx+sx*r, yj)], 'pil', (-sx, 0, 0), uv=((0, 1), (.3, 1), (.3, .2), (0, .2)))
            b.face([X(a, oy), X(c, oy), X(c, oy, -dp), X(a, oy, -dp)], 'pil', (0, 1, 0), uv=((0, .2), (.2, .2), (.2, .3), (0, .3)))
        b.face([X(a, oy, -dp if hq else .0), X(c, oy, -dp if hq else .0), X(c, yt, -dp if hq else .0), X(a, yt, -dp if hq else .0)], tex, n, uv=((0, 1), (1, 1), (1, 0), (0, 0)))
def strip(b, x0, x1, y, h, out, reg='band', n=8, v0=0, v1=1):   # 벽에서 내민 띠(처마, 발코니 바닥)
    n = min(n, 3 if HQ[0] else 1)
    for k in range(n):
        xa, xb = x0+(x1-x0)*k/n, x0+(x1-x0)*(k+1)/n; uu = (0, (x1-x0)/n/6.2)
        b.face([(xa, y, out), (xb, y, out), (xb, y+h, out), (xa, y+h, out)], reg, (0, 0, 1), uv=((uu[0], v1), (uu[1], v1), (uu[1], v0), (uu[0], v0))); b.face([(xa, y+h, out), (xb, y+h, out), (xb, y+h, 0), (xa, y+h, 0)], 'plain', (0, 1, 0), uv=((0, 0), (.1, 0), (.1, .1), (0, .1))); b.face([(xa, y, out), (xb, y, out), (xb, y, 0), (xa, y, 0)], 'pil', (0, -1, 0), uv=((0, .2), (.2, .2), (.2, .3), (0, .3)))
    for sx, xe in ((-1, x0), (1, x1)): b.face([(xe, y, 0), (xe, y, out), (xe, y+h, out), (xe, y+h, 0)], 'plain', (sx, 0, 0), uv=((0, 0), (.1, 0), (.1, .1), (0, .1)))
def rail(b, x0, x1, y, out, h=1.0, ends=True):   # 쇠 난간
    L = x1-x0; b.face([(x0, y, out), (x1, y, out), (x1, y+h, out), (x0, y+h, out)], 'iron', (0, 0, 1), uv=((0, 1), (L/7.7, 1), (L/7.7, 0), (0, 0)))
    if not ends: return
    for sx, xe in ((-1, x0), (1, x1)): b.face([(xe, y, 0), (xe, y, out), (xe, y+h, out), (xe, y+h, 0)], 'iron', (sx, 0, 0), uv=((0, 1), (out/7.7, 1), (out/7.7, 0), (0, 0)))
HQ = [1]
def house(v, hq):
    HQ[0] = hq
    R = random.Random(40+v); b = B(); nb = (8, 7, 9)[v]; bw = LEN/nb; x0 = -LEN/2; FL = [(4.5, 3.0, 3.7, 3.3, 3.2, 3.0), (4.8, 2.9, 3.6, 3.4, 3.3, 3.1), (4.3, 3.0, 3.6, 3.2, 3.2, 3.0)][v]; cx = lambda i: x0+bw*(i+.5); door = (3, 5, 1)[v]; y = 0
    # 1층: 둥근 가게 문과 큰 대문
    row(b, x0, -x0, 0, FL[0], [(cx(i), bw*.74, .0 if i == door else .5, FL[0]-.85 if i != door else FL[0]-.6, 'door' if i == door else 'shop', i == door) for i in range(nb)], 'rust', hq, .45, 2)
    if hq:
        for i in range(nb):
            if i != door and (i+v) % 3 != 2: a = 'awn%d' % ((i+v) % 3); xa, xb = cx(i)-bw*.4, cx(i)+bw*.4; b.face([(xa, 3.5, .05), (xb, 3.5, .05), (xb, 2.75, 1.25), (xa, 2.75, 1.25)], a, (0, .6, 1), uv=((0, 0), (1, 0), (1, .86), (0, .86))); b.face([(xa, 2.75, 1.25), (xb, 2.75, 1.25), (xb, 2.5, 1.25), (xa, 2.5, 1.25)], a, (0, 0, 1), uv=((0, .88), (1, .88), (1, 1), (0, 1)))
    y = FL[0]; strip(b, x0, -x0, y-.28, .28, .22, n=nb)
    if not hq:   # 가벼운 모델의 위층: 창이 층마다 같은 자리에 있으니 세로 줄로 묶어 면을 줄입니다
        Y = [FL[0]]; [Y.append(Y[-1]+FL[f]) for f in range(1, 6)]; ww = bw*.44; n = Vector((0, 0, 1)); UU = lambda x: (x-x0)/LEN*2; VV = lambda yy: 1-((yy-Y[0]) % 6.6)/6.6
        for i in range(nb):
            xa, xb, xc, xd = x0+bw*i, cx(i)-ww/2, cx(i)+ww/2, x0+bw*(i+1)
            for (p, q) in ((xa, xb), (xc, xd)):
                u0 = UU(p) % 1; u1 = u0+(q-p)/LEN*2; u0, u1 = (u0-(u1-1), 1) if u1 > 1 else (u0, u1)
                for j in range(2): ya, yb = Y[0]+(Y[5]-Y[0])*j/2, Y[0]+(Y[5]-Y[0])*(j+1)/2; b.face([(p, ya, 0), (q, ya, 0), (q, yb, 0), (p, yb, 0)], 'stone', n, uv=((u0, 1-j/2), (u1, 1-j/2), (u1, 1-(j+1)/2+.001), (u0, 1-(j+1)/2+.001)))
            yy = Y[0]
            for f in range(1, 6):
                wy = Y[f-1]+(.12 if f > 1 else .5); wt = wy+FL[f]-(.75 if f > 1 else .95)
                b.face([(xb, yy, 0), (xc, yy, 0), (xc, wy, 0), (xb, wy, 0)], 'stone', n, uv=((.3, .5), (.3+ww/LEN*2, .5), (.3+ww/LEN*2, .5-(wy-yy)/6.6), (.3, .5-(wy-yy)/6.6))); b.face([(xb, wy, 0), (xc, wy, 0), (xc, wt, 0), (xb, wt, 0)], 'win2' if R.random() < .4 else 'win', n, uv=((0, 1), (1, 1), (1, 0), (0, 0))); yy = wt
            b.face([(xb, yy, 0), (xc, yy, 0), (xc, Y[5], 0), (xb, Y[5], 0)], 'stone', n, uv=((.3, .5), (.3+ww/LEN*2, .5), (.3+ww/LEN*2, .4), (.3, .4)))
    for f in range(1, 6):
        h = FL[f]; fr = f in (2, 5)   # 2층(귀한 층)과 5층은 긴 발코니
        wh = h-(.75 if f > 1 else .95); wy = y+(.12 if f > 1 else .5); ww = bw*(.42 if f != 2 else .46)
        if hq: row(b, x0, -x0, y, y+h, [(cx(i), ww, wy, wh, 'win2' if R.random() < .4 else 'win', 0) for i in range(nb)], 'stone', hq, .3, 2)
        if fr: strip(b, x0+.3, -x0-.3, y-.2, .2, .75, 'plain', nb); rail(b, x0+.3, -x0-.3, y, .75)
        elif hq and f > 1:
            for i in range(nb): rail(b, cx(i)-ww/2-.08, cx(i)+ww/2+.08, y+.12, .16, .95, False)
        if hq and f == 2:
            for i in range(nb): b.box((cx(i), wy+wh+.12, .1), (ww+.5, .22, .2), 'pil')   # 창 위의 돌 선반
        y += h
    strip(b, x0, -x0, y-.55, .55, .5, n=nb*2); H = y; mh = 4.4; mz = -1.7
    for k in range(nb):   # 다락 지붕(아연)과 다락 창
        xa, xb = x0+bw*k, x0+bw*(k+1)
        for j in range(2): f0, f1 = j/2, (j+1)/2; b.face([(xa, H+mh*f0, mz*f0), (xb, H+mh*f0, mz*f0), (xb, H+mh*f1, mz*f1), (xa, H+mh*f1, mz*f1)], 'zinc', (0, .4, 1), uv=((k/4 % 1, 1-f0), (k/4 % 1+.25, 1-f0), (k/4 % 1+.25, 1-f1), (k/4 % 1, 1-f1)))
        if (k+v) % 2 == 0 or nb < 8:
            c = cx(k); w = bw*.3; y0, y1 = H+.5, H+2.5; zf = .12; zb0, zb1 = mz*(y0-H)/mh, mz*(y1-H)/mh
            b.face([(c-w, y0, zf), (c+w, y0, zf), (c+w, y1, zf), (c-w, y1, zf)], 'dormer', (0, 0, 1), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
            if not hq: continue
            for sx in (-1, 1): b.face([(c+sx*w, y0, zf), (c+sx*w, y0, zb0), (c+sx*w, y1, zb1), (c+sx*w, y1, zf)], 'pil', (sx, 0, 0), uv=((0, .9), (.3, .9), (.3, .5), (0, .5)))
            b.face([(c-w-.1, y1, zf+.1), (c+w+.1, y1, zf+.1), (c+w+.1, y1+.25, zb1-.2), (c-w-.1, y1+.25, zb1-.2)], 'zinc', (0, 1, .2), uv=((0, 0), (.2, 0), (.2, .2), (0, .2)))
    for k in range(4): xa, xb = x0+LEN*k/4, x0+LEN*(k+1)/4; b.face([(xa, H+mh, mz), (xb, H+mh, mz), (xb, H+mh, -DEP), (xa, H+mh, -DEP)], 'top', (0, 1, 0), uv=((0, 0), (1, 0), (1, 1), (0, 1)))
    for sx in (-1, 1):   # 옆벽(이웃집과 맞닿음)과 굴뚝
        for j in range(3): ya, yb = (H+mh)*j/3, (H+mh)*(j+1)/3; b.face([(sx*LEN/2, ya, 0 if ya < H else mz*.5), (sx*LEN/2, ya, -DEP), (sx*LEN/2, yb, -DEP), (sx*LEN/2, yb, 0 if yb <= H else mz)], 'stone2', (sx, 0, 0), uv=((0, 1-j/3), (1, 1-j/3), (1, 1-(j+1)/3), (0, 1-(j+1)/3)))
        b.box((sx*(LEN/2-.7), H+mh-.4, -4.5), (1.1, 2.3, 3.2), 'chim', top='top')
    b.box((R.uniform(-6, 6), H+mh-.4, -7), (3.4, 1.9, 1.1), 'chim', top='top')
    for k in range(4): xa, xb = x0+LEN*k/4, x0+LEN*(k+1)/4; b.face([(xa, 0, -DEP), (xb, 0, -DEP), (xb, H+mh, -DEP), (xa, H+mh, -DEP)], 'stone2', (0, 0, -1), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    return b
def atlas_iron(): atlas(dict(lat=(2,2,252,252), plate=(260,4,248,248), frieze=(0,257,512,126), fine=(0,385,512,126)))
def eiffel(hq):   # 에펠탑: 네 다리와 몸통의 면마다 비치는 격자 그림을 입힙니다(멀리서도 자글거리지 않게 가는 철골은 그림으로)
    b = B(); W = lambda y: 62*(1-y/330)**2.65+2.2; I = lambda y: max(0., W(y)-(25+(9-25)*y/115)) if y < 115 else 0.
    LV = [0, 14, 28, 42, 57, 70, 84, 98, 115, 130, 146, 163, 181, 200, 220, 241, 262, 276]
    def beam(p, q, t):   # 굵은 뼈대(네모 대롱)
        p, q = Vector(p), Vector(q); d = (q-p).normalized(); a = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); c = d.cross(a); L = (q-p).length
        for (u, v) in ((a, c), (c, -a), (-a, -c), (-c, a)): b.face([p+u*t/2-v*t/2, p+u*t/2+v*t/2, q+u*t/2+v*t/2, q+u*t/2-v*t/2], 'plate', u, uv=((0, 0), (.06, 0), (.06, min(1, L/40)), (0, min(1, L/40))))
    for i in range(len(LV)-1):
        a, c = LV[i], LV[i+1]
        if a < 115:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    C = lambda y, o, p: Vector((sx*(W(y) if o else I(y)), y, sz*(W(y) if p else I(y)))); n = max(1, round((c-a)/max(6., W(a)-I(a))))
                    for (p0, p1, hint) in (((1, 0), (1, 1), (sx, 0, 0)), ((0, 0), (0, 1), (-sx, 0, 0)), ((0, 1), (1, 1), (0, 0, sz)), ((0, 0), (1, 0), (0, 0, -sz))):
                        b.face([C(a, *p0), C(a, *p1), C(c, *p1), C(c, *p0)], 'lat', hint, uv=((0, n), (1, n), (1, 0), (0, 0)))
                    for o in (0, 1):
                        for pq in (0, 1): beam(C(a, o, pq), C(c, o, pq), 2.0 if a < 57 else 1.6)
                    if i % 2 == 0:
                        for (e0, e1) in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))): beam(C(c, *e0), C(c, *e1), 1.1)
        else:
            for side in range(4):
                q = side*math.pi/2; Cq, Sq = math.cos(q), math.sin(q); P = lambda x, y: Vector((x*Cq+W(y)*Sq, y, -x*Sq+W(y)*Cq)); m = max(1, round(W(a)/5)); n = max(1, round((c-a)/(2*W(a)/m)))
                b.face([P(-W(a), a), P(W(a), a), P(W(c), c), P(-W(c), c)], 'lat', (Sq, 0, Cq), uv=((0, n), (m, n), (m, 0), (0, 0))); beam(P(W(a), a), P(W(c), c), 1.3 if a < 200 else .9); beam(P(-W(c), c), P(W(c), c), .8)
    def deck(y, w, h, fr):   # 전망대
        for side in range(4):
            q = side*math.pi/2; Cq, Sq = math.cos(q), math.sin(q); P = lambda x, yy, ww: Vector((x*Cq+ww*Sq, yy, -x*Sq+ww*Cq)); n = max(1, round(w/8))
            b.face([P(-w, y, w), P(w, y, w), P(w, y+h, w), P(-w, y+h, w)], 'plate', (Sq, 0, Cq), uv=((0, 1), (n, 1), (n, 0), (0, 0)))
            if fr: b.face([P(-w, y-fr, w-.5), P(w, y-fr, w-.5), P(w, y, w-.5), P(-w, y, w-.5)], 'frieze', (Sq, 0, Cq), uv=((0, 1), (round(w/7), 1), (round(w/7), 0), (0, 0)))
            b.face([P(-w, y+h, w), P(w, y+h, w), P(w, y+h+1.4, w), P(-w, y+h+1.4, w)], 'fine', (Sq, 0, Cq), uv=((0, .5), (round(w/3), .5), (round(w/3), 0), (0, 0)))
        b.face([(-w, y+h, w), (w, y+h, w), (w, y+h, -w), (-w, y+h, -w)], 'plate', (0, 1, 0)); b.face([(-w, y, w), (w, y, w), (w, y, -w), (-w, y, -w)], 'plate', (0, -1, 0))
    deck(57, W(57)+4, 5, 7); deck(115, W(115)+3, 4, 0); deck(276, 8.5, 4, 0)
    for side in range(4):   # 다리 사이의 큰 아치
        q = side*math.pi/2; Cq, Sq = math.cos(q), math.sin(q); n = 16 if hq else 8; ww = 57
        for k in range(n):
            t0, t1 = k/n*math.pi, (k+1)/n*math.pi; f = lambda t, r: (math.cos(t)*38*r, 10+math.sin(t)*41*r); (x0, y0), (x1, y1) = f(t0, 1), f(t1, 1); (x2, y2), (x3, y3) = f(t1, 1.1), f(t0, 1.1); P = lambda x, yy: Vector((x*Cq+ww*Sq, yy, -x*Sq+ww*Cq))
            b.face([P(x0, y0), P(x1, y1), P(x2, y2), P(x3, y3)], 'fine', (Sq, 0, Cq), uv=((k % 4/4, .5), (k % 4/4+.25, .5), (k % 4/4+.25, 0), (k % 4/4, 0))); beam(P(x0, y0), P(x1, y1), 1.2)
    for sx in (-1, 1):   # 다리 밑동의 돌 받침
        for sz in (-1, 1): b.box((sx*(W(0)+I(0))/2, 0, sz*(W(0)+I(0))/2), (28, 3.2, 28), 'plate')
    # 꼭대기: 둥근 지붕과 안테나
    n = 8
    for k in range(n):
        a0, a1 = k/n*6.283, (k+1)/n*6.283; P = lambda a, r, y: Vector((math.cos(a)*r, y, math.sin(a)*r))
        for (r0, y0, r1, y1) in ((5, 281.4, 5, 286), (5, 286, 3.2, 290), (3.2, 290, 1.0, 293), (1.0, 293, .7, 306), (.7, 306, .15, 328)): b.face([P(a0, r0, y0), P(a1, r0, y0), P(a1, r1, y1), P(a0, r1, y1)], 'plate', P((a0+a1)/2, 1, 0), uv=((0, 0), (.2, 0), (.2, .3), (0, .3)))
    return b
if __name__ == '__main__':
    start(); S0 = sun(27, 52); SB = [rotY(S0, -math.pi/2), rotY(S0, math.pi/2)]   # 왼쪽 줄(길 쪽이 +x), 오른쪽 줄(길 쪽이 -x)
    atlas(ATL)
    for v in range(3): emit('haus%d' % v, house(v, 1), SB, 6.); emit('haus%d_lo' % v, house(v, 0), SB, 6.)
    save(out+'/fr_raw.glb')
    start(); atlas_iron(); emit('eiffel', eiffel(1), [S0], flat=(.92, 1)); emit('eiffel_lo', eiffel(0), [S0], flat=(.92, 1)); save(out+'/fr2_raw.glb')
