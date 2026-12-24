# 콜로세움(오늘날의 모습: 바깥벽은 북쪽만 남고, 나머지는 안쪽 고리가 드러남)을 블렌더로 지어 GLB로 내보냅니다: python3 colosseum.py <저장할 폴더>
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]
atlas(dict(trav=(0,1,512,254), plain=(516,4,248,248), brick=(772,4,248,248), band=(0,257,512,62), dark=(4,324,248,248), attic=(258,322,252,252), seats=(514,258,508,252), arena=(514,514,508,252), rough=(4,580,248,248), cap=(258,578,252,124), vous=(258,706,252,124), sand=(4,836,504,184), brick2=(514,770,508,252)))
RA, RB, N, LH, AH = 66, 54, 72, 11.2, 11.8; TOP = LH*3+AH
def frame(a0, a1, ra, rb):   # 타원 위 한 칸: 가운데 점, 옆 방향, 바깥 방향, 너비
    p, q = Vector((math.sin(a0)*ra, 0, math.cos(a0)*rb)), Vector((math.sin(a1)*ra, 0, math.cos(a1)*rb)); t = (q-p); wd = t.length; t.normalize(); n = Vector((-t.z, 0, t.x))
    if n.dot((p+q)/2) < 0: n = -n
    return (p+q)/2, t, n, wd
def bay(b, F, y0, h, hq, order, cols=True, dp=2.6):   # 아치 한 칸: 기둥벽, 아치, 반기둥, 띠 장식
    c, t, n, wd = F; X = lambda x, y, w=0: c+t*x+n*w+Vector((0, y, 0)); pw = 1.0; ow = wd-2*pw; r = ow/2; eh = 1.9; yt = y0+h-eh; ys = yt-.75-r; S = 12 if hq else 6
    for sx in (-1, 1):
        x0, x1 = (sx*wd/2, sx*ow/2) if sx < 0 else (sx*ow/2, sx*wd/2)
        for j in range(3): ya, yb = y0+(yt-y0)*j/3, y0+(yt-y0)*(j+1)/3; b.face([X(x0, ya), X(x1, ya), X(x1, yb), X(x0, yb)], 'trav', n, uv=((.1 if sx < 0 else .7, 1-j/3), (.3 if sx < 0 else .9, 1-j/3), (.3 if sx < 0 else .9, 1-(j+1)/3), (.1 if sx < 0 else .7, 1-(j+1)/3)))
        b.face([X(sx*r, y0), X(sx*r, y0, -dp), X(sx*r, ys, -dp), X(sx*r, ys)], 'plain', t*-sx)
    P = [(-r*math.cos(j/S*math.pi), ys+r*math.sin(j/S*math.pi)) for j in range(S+1)]
    for j in range(S):
        (xa, ya), (xb, yb) = P[j], P[j+1]; u0, u1 = (xa+wd/2)/wd, (xb+wd/2)/wd; v = lambda y: 1-(y-y0)/(yt-y0)
        b.face([X(xa, ya), X(xb, yb), X(xb, yt), X(xa, yt)], 'trav', n, uv=((u0, v(ya)), (u1, v(yb)), (u1, 0), (u0, 0)))
        m = Vector((0, 0, 0)); nn = lambda x, y: (t*-(x)+Vector((0, -(y-ys), 0))).normalized() if abs(x)+abs(y-ys) > 1e-6 else Vector((0, -1, 0))
        b.face([X(xa, ya), X(xb, yb), X(xb, yb, -dp), X(xa, ya, -dp)], 'vous', nn((xa+xb)/2, (ya+yb)/2), [nn(xa, ya), nn(xb, yb), nn(xb, yb), nn(xa, ya)], ((j/S, 0), ((j+1)/S, 0), ((j+1)/S, 1), (j/S, 1)))
    b.face([X(-r, y0, -dp), X(r, y0, -dp), X(r, ys+r, -dp), X(-r, ys+r, -dp)], 'dark', n, uv=((.2, 1), (.8, 1), (.8, .1), (.2, .1)))
    if cols:   # 왼쪽 모서리의 반기둥(오른쪽은 옆 칸이 만듭니다)
        k = 10 if hq else 4; cr = .6; x = -wd/2; hb = .5; hc = .9 if order else .55
        for i in range(k):
            a0, a1 = i/k*math.pi, (i+1)/k*math.pi; Q = lambda a, y, rr=cr: X(x-math.cos(a)*rr, y, math.sin(a)*rr+.05); Nn = lambda a: t*-math.cos(a)+n*math.sin(a)
            b.face([Q(a0, y0+hb), Q(a1, y0+hb), Q(a1, yt-hc), Q(a0, yt-hc)], 'plain', Nn((a0+a1)/2), [Nn(a0), Nn(a1), Nn(a1), Nn(a0)], ((i/k*.5, 1), ((i+1)/k*.5, 1), ((i+1)/k*.5, 0), (i/k*.5, 0)))
            if hq or i % 2 == 0:
                a1 = a1 if hq else (i+2)/k*math.pi
                b.face([Q(a0, yt-hc), Q(a1, yt-hc), Q(a1, yt, cr*1.28), Q(a0, yt, cr*1.28)], 'cap', Nn((a0+a1)/2), uv=((i/k, 1), ((i+1)/k, 1), ((i+1)/k, .1), (i/k, .1))); b.face([Q(a0, y0, cr*1.3), Q(a1, y0, cr*1.3), Q(a1, y0+hb, cr), Q(a0, y0+hb, cr)], 'plain', Nn((a0+a1)/2))
    for j, (w0, w1, ya, yb) in enumerate(((.12, .12, yt, yt+.55), (.12, .5, yt+.55, yt+1.3), (.5, .75, yt+1.3, yt+eh))):   # 띠 장식: 위로 갈수록 내민 처마
        b.face([X(-wd/2, ya, w0), X(wd/2, ya, w0), X(wd/2, yb, w1), X(-wd/2, yb, w1)], 'band', n+Vector((0, -.3 if w1 > w0 else 0, 0)), uv=((0, 1-j/3), (.25, 1-j/3), (.25, 1-(j+1)/3), (0, 1-(j+1)/3)))
    b.face([X(-wd/2, yt+eh, .75), X(wd/2, yt+eh, .75), X(wd/2, yt+eh, -.3), X(-wd/2, yt+eh, -.3)], 'plain', (0, 1, 0))
def attic(b, F, y0, h, hq, win):   # 맨 위층: 납작기둥, 작은 창, 처마
    c, t, n, wd = F; X = lambda x, y, w=0: c+t*x+n*w+Vector((0, y, 0)); yt = y0+h-1.3
    for j in range(3): ya, yb = y0+(yt-y0)*j/3, y0+(yt-y0)*(j+1)/3; b.face([X(-wd/2, ya), X(wd/2, ya), X(wd/2, yb), X(-wd/2, yb)], 'attic', n, uv=((0, 1-j/3), (1, 1-j/3), (1, 1-(j+1)/3), (0, 1-(j+1)/3)))
    pw = .55
    for (xa, xb, wa, wb, hint) in ((-wd/2-pw, -wd/2+pw, .3, .3, n), (-wd/2+pw, -wd/2+pw, .3, 0, t), (-wd/2-pw, -wd/2-pw, 0, .3, -t)): b.face([X(xa, y0+.4, wa), X(xb, y0+.4, wb), X(xb, yt, wb), X(xa, yt, wa)], 'plain', hint)
    b.face([X(-wd/2-pw-.1, yt-.8, .34), X(-wd/2+pw+.1, yt-.8, .34), X(-wd/2+pw+.1, yt, .42), X(-wd/2-pw-.1, yt, .42)], 'cap', n)
    if win: b.face([X(-.8, y0+3.4, .02), X(.8, y0+3.4, .02), X(.8, y0+5.6, .02), X(-.8, y0+5.6, .02)], 'dark', n, uv=((0, 0), (.1, 0), (.1, .1), (0, .1)))
    for j, (w0, w1, ya, yb) in enumerate(((.1, .45, yt, yt+.7), (.45, .8, yt+.7, yt+1.3))): b.face([X(-wd/2, ya, w0), X(wd/2, ya, w1 if 0 else w0), X(wd/2, yb, w1), X(-wd/2, yb, w1)], 'band', n+Vector((0, -.3, 0)), uv=((0, 1-j/2), (.25, 1-j/2), (.25, .5-j/2), (0, .5-j/2)))
    if hq:
        for k in (-1, 0, 1): b.box(tuple(X(k*wd/3, yt-2.6, .22)), (.42, .5, .44), 'plain', ry=math.atan2(-t.z, t.x))
def back(b, F, y0, y1, th, reg, top=None, hs=None):   # 벽의 뒷면과 윗면
    c, t, n, wd = F; X = lambda x, y, w=0: c+t*x+n*w+Vector((0, y, 0)); h0, h1 = hs or (y1, y1); m = max(1, round((max(h0, h1)-y0)/11))
    for j in range(m): b.face([X(-wd/2, y0+(h0-y0)*j/m, -th), X(wd/2, y0+(h1-y0)*j/m, -th), X(wd/2, y0+(h1-y0)*(j+1)/m, -th), X(-wd/2, y0+(h0-y0)*(j+1)/m, -th)], reg, -n, uv=((0, 1-j/m), (1, 1-j/m), (1, 1-(j+1)/m), (0, 1-(j+1)/m)))
    if top: b.face([X(-wd/2, h0, 0), X(wd/2, h1, 0), X(wd/2, h1, -th), X(-wd/2, h0, -th)], top, (0, 1, 0))
def arena(hq):
    b = B(); random.seed(3); AN = [i/N*2*math.pi for i in range(N+1)]; O0, O1 = -36, 7   # 바깥벽이 남은 칸: O0..O1(경기장에서 보아 왼쪽과 뒤)
    outer = lambda i: O0 <= i < O1 or O0 <= i-N < O1
    for i in range(N):
        a0, a1 = AN[i], AN[i+1]
        if outer(i):
            F = frame(a0, a1, RA, RB)
            for k in range(3): bay(b, F, k*LH, LH, hq, k)
            attic(b, F, 3*LH, AH, hq, i % 2 == 0); back(b, F, 0, TOP, 2.9, 'brick2', 'rough')
        else:   # 드러난 안쪽 고리: 두 층 아치와 무너진 셋째 층
            F = frame(a0, a1, RA-8.5, RB-8.5); k3 = 5+4*math.sin(i*1.7)+random.uniform(0, 3)
            for k in range(2): bay(b, F, k*LH, LH, hq, 0, cols=False, dp=2.2)
            c, t, n, wd = F; X = lambda x, y, w=0: c+t*x+n*w+Vector((0, y, 0)); hL, hR = arena.h3.get(i, k3), None; arena.h3[i+1] = hR = 4+5*abs(math.sin((i+1)*1.3))+random.uniform(0, 2.5)
            b.face([X(-wd/2, 2*LH), X(wd/2, 2*LH), X(wd/2, 2*LH+hR), X(-wd/2, 2*LH+hL)], 'brick', n, uv=((0, 1), (1, 1), (1, 1-hR/12), (0, 1-hL/12))); back(b, F, 0, 0, 2.2, 'brick2', 'rough', hs=(2*LH+hL, 2*LH+hR))
            for sx, hh in ((-1, hL), (1, hR)): b.face([X(sx*wd/2, 2*LH, .0), X(sx*wd/2, 2*LH, -.01), X(sx*wd/2, 2*LH+hh, -.01), X(sx*wd/2, 2*LH+hh, 0)], 'rough', t*sx) if 0 else 0
        # 관람석 비탈과 경기장 벽
        ra0, rb0 = (RA-2.9, RB-2.9) if outer(i) else (RA-10.7, RB-10.7); yo = 33 if outer(i) else 2*LH+3
        Pt = lambda a, ra, rb, y: Vector((math.sin(a)*ra, y, math.cos(a)*rb)); m = 3
        for j in range(m): f0, f1 = j/m, (j+1)/m; R_ = lambda f: (ra0+(29-ra0)*f, rb0+(22-rb0)*f, yo+(4.2-yo)*f); A0, A1 = R_(f0), R_(f1); b.face([Pt(a0, *A0), Pt(a1, *A0), Pt(a1, *A1), Pt(a0, *A1)], 'seats', (0, 1, 0), uv=((i % 4/4, f0), (i % 4/4+.25, f0), (i % 4/4+.25, f1), (i % 4/4, f1)))
        b.face([Pt(a0, 29, 22, 4.2), Pt(a1, 29, 22, 4.2), Pt(a1, 29, 22, 0), Pt(a0, 29, 22, 0)], 'brick', -Pt((a0+a1)/2, 1, 1, 0)); b.face([Vector((0, .3, 0)), Pt(a0, 29, 22, .3), Pt(a1, 29, 22, .3), Vector((0, .3, 0))], 'arena', (0, 1, 0), uv=((.5, .5), (.5+.5*math.sin(a0), .5+.5*math.cos(a0)), (.5+.5*math.sin(a1), .5+.5*math.cos(a1)), (.5, .5)))
    # 바깥벽이 끊긴 곳: 비스듬한 벽돌 버팀벽(19세기 보강)과 깨진 단면
    for end, sg in ((O1, 1), (O0 % N, -1)):
        for q in range(3):
            i = (end+q) % N if sg > 0 else (end-1-q) % N; F = frame(AN[i], AN[i+1], RA, RB); c, t, n, wd = F; X = lambda x, y, w=0: c+t*x+n*w+Vector((0, y, 0)); hA, hB = TOP*(1-q/3)*.96, TOP*(1-(q+1)/3)*.96; hl, hr = (hA, hB) if sg > 0 else (hB, hA)
            for j in range(4): f0, f1 = j/4, (j+1)/4; b.face([X(-wd/2, hl*f0, -.4), X(wd/2, hr*f0, -.4), X(wd/2, hr*f1, -.4), X(-wd/2, hl*f1, -.4)], 'brick2', n, uv=((0, 1-f0), (1, 1-f0), (1, 1-f1), (0, 1-f1))); b.face([X(-wd/2, hl*f0, -2.9), X(wd/2, hr*f0, -2.9), X(wd/2, hr*f1, -2.9), X(-wd/2, hl*f1, -2.9)], 'brick2', -n, uv=((0, 1-f0), (1, 1-f0), (1, 1-f1), (0, 1-f1)))
            b.face([X(-wd/2, hl, -.4), X(wd/2, hr, -.4), X(wd/2, hr, -2.9), X(-wd/2, hl, -2.9)], 'brick', (0, 1, 0))
            if q == 0: xe = -wd/2 if sg > 0 else wd/2; [b.face([X(xe, TOP*j/4, 0), X(xe, TOP*j/4, -2.9), X(xe, TOP*(j+1)/4, -2.9), X(xe, TOP*(j+1)/4, 0)], 'rough', t*sg) for j in range(4)]
    return b
arena.h3 = {}
def column(hq):   # 포로 로마노의 홀로 선 기둥(높이 1, 놓을 때 늘려 씁니다)
    b = B(); k = 14 if hq else 7
    for i in range(k):
        a0, a1 = i/k*6.28319, (i+1)/k*6.28319; P = lambda a, y, r: Vector((math.cos(a)*r, y, math.sin(a)*r)); Nn = lambda a: (math.cos(a), 0, math.sin(a))
        for (y0, y1, r0, r1, reg) in ((0, .06, .085, .085, 'plain'), (.06, .09, .075, .058, 'plain'), (.09, .5, .058, .056, 'plain'), (.5, .9, .056, .05, 'plain'), (.9, .98, .05, .074, 'cap')): b.face([P(a0, y0, r0), P(a1, y0, r0), P(a1, y1, r1), P(a0, y1, r1)], reg, Nn((a0+a1)/2), [Nn(a0), Nn(a1), Nn(a1), Nn(a0)], ((i/k, 1), ((i+1)/k, 1), ((i+1)/k, 0), (i/k, 0)))
    b.box((0, .98, 0), (.16, .02, .16), 'plain'); return b
def tri_arch():   # 개선문(콘스탄티누스 개선문을 닮은 세 아치문). 너비 25.7, 높이 21, 깊이 7.4
    b = B(); Wd, H, Dp = 25.7, 21., 7.4; n = Vector((0, 0, 1)); t = Vector((1, 0, 0))
    OP = [(-8.3, 3.4, 7.4), (0, 6.5, 11.4), (8.3, 3.4, 7.4)]; S = 10; ya = 14.6
    for sg in (1, -1):
        z = sg*Dp/2; X = lambda x, y, w=0: Vector((x, y, z+sg*w)); edges = [-Wd/2]+[e for (cx, ow, oh) in OP for e in (cx-ow/2, cx+ow/2)]+[Wd/2]
        for q in range(0, len(edges), 2):
            for j in range(3): y0, y1 = ya*j/3, ya*(j+1)/3; b.face([X(edges[q], y0), X(edges[q+1], y0), X(edges[q+1], y1), X(edges[q], y1)], 'trav', n*sg, uv=((.1, 1-j/3), (.4, 1-j/3), (.4, 1-(j+1)/3), (.1, 1-(j+1)/3)))
        for (cx, ow, oh) in OP:
            r = ow/2; ys = oh-r; P = [(cx-r*math.cos(j/S*math.pi), ys+r*math.sin(j/S*math.pi)) for j in range(S+1)]
            for j in range(S): (xa, y0), (xb, y1) = P[j], P[j+1]; b.face([X(xa, y0), X(xb, y1), X(xb, ya), X(xa, ya)], 'trav', n*sg, uv=((.3+j/S*.3, .6), (.3+(j+1)/S*.3, .6), (.3+(j+1)/S*.3, 0), (.3+j/S*.3, 0)))
        for (w0, w1, y0, y1) in ((.1, .1, ya, ya+.6), (.1, .7, ya+.6, ya+1.5)): b.face([X(-Wd/2, y0, w0), X(Wd/2, y0, w0), X(Wd/2, y1, w1), X(-Wd/2, y1, w1)], 'band', n*sg+Vector((0, -.3, 0)), uv=((0, 1), (1, 1), (1, .5), (0, .5)))
        for j in range(2): y0, y1 = ya+1.5+(H-ya-1.5)*j/2, ya+1.5+(H-ya-1.5)*(j+1)/2; b.face([X(-Wd/2, y0, .05), X(Wd/2, y0, .05), X(Wd/2, y1, .05), X(-Wd/2, y1, .05)], 'attic', n*sg, uv=((0, 1-j/2), (1, 1-j/2), (1, .5-j/2), (0, .5-j/2)))
        b.face([X(-Wd/2, ya+1.5, .7), X(Wd/2, ya+1.5, .7), X(Wd/2, ya+1.5, .05), X(-Wd/2, ya+1.5, .05)], 'plain', (0, 1, 0))
        for cx in (-12.0, -4.6, 4.6, 12.0):   # 앞에 선 기둥 넷
            k = 10
            for i in range(k):
                a0, a1 = i/k*6.28319, (i+1)/k*6.28319; Q = lambda a, y, r=.55: Vector((cx+math.cos(a)*r, y, z+sg*1.2+math.sin(a)*r)); Nn = lambda a: (math.cos(a), 0, math.sin(a))
                for (y0, y1, r0, r1, reg) in ((2.6, 12.9, .56, .5, 'plain'), (12.9, 14.2, .5, .74, 'cap')): b.face([Q(a0, y0, r0), Q(a1, y0, r0), Q(a1, y1, r1), Q(a0, y1, r1)], reg, Nn((a0+a1)/2), [Nn(a0), Nn(a1), Nn(a1), Nn(a0)], ((i/k, 1), ((i+1)/k, 1), ((i+1)/k, 0), (i/k, 0)))
            b.box((cx, 0, z+sg*1.2), (1.6, 2.6, 1.9), 'trav', top='plain'); b.box((cx, 14.2, z+sg*1.0), (1.7, .9, 2.2), 'plain')
    for (cx, ow, oh) in OP:   # 아치 안쪽
        r = ow/2; ys = oh-r; P = [(cx-r*math.cos(j/S*math.pi), ys+r*math.sin(j/S*math.pi)) for j in range(S+1)]
        for j in range(S): (xa, y0), (xb, y1) = P[j], P[j+1]; m = Vector((cx-(xa+xb)/2, ys-(y0+y1)/2, 0)); b.face([Vector((xa, y0, Dp/2)), Vector((xb, y1, Dp/2)), Vector((xb, y1, -Dp/2)), Vector((xa, y0, -Dp/2))], 'vous', m if m.length > 1e-6 else (0, -1, 0), uv=((j/S, 0), ((j+1)/S, 0), ((j+1)/S, 1), (j/S, 1)))
        for sx in (-1, 1): [b.face([Vector((cx+sx*r, ys*j/2, Dp/2)), Vector((cx+sx*r, ys*j/2, -Dp/2)), Vector((cx+sx*r, ys*(j+1)/2, -Dp/2)), Vector((cx+sx*r, ys*(j+1)/2, Dp/2))], 'trav', (-sx, 0, 0), uv=((0, 1-j/2*.3), (.3, 1-j/2*.3), (.3, 1-(j+1)/2*.3), (0, 1-(j+1)/2*.3))) for j in range(2)]
    for sx in (-1, 1): [b.face([Vector((sx*Wd/2, H*j/4, Dp/2)), Vector((sx*Wd/2, H*j/4, -Dp/2)), Vector((sx*Wd/2, H*(j+1)/4, -Dp/2)), Vector((sx*Wd/2, H*(j+1)/4, Dp/2))], 'trav', (sx, 0, 0), uv=((.5, 1-j/4), (.8, 1-j/4), (.8, 1-(j+1)/4), (.5, 1-(j+1)/4))) for j in range(4)]
    b.face([Vector((-Wd/2, H, Dp/2)), Vector((Wd/2, H, Dp/2)), Vector((Wd/2, H, -Dp/2)), Vector((-Wd/2, H, -Dp/2))], 'plain', (0, 1, 0)); return b
if __name__ == '__main__':
    start(); S0 = [sun(20, 58)]
    emit('colos', arena(1), S0, 12.); arena.h3 = {}; emit('colos_lo', arena(0), S0, 12.); emit('rcol', column(1), S0, 2.); emit('rcol_lo', column(0), S0, 2.)
    SA = [rotY(sun(20, 58), -math.radians(55))]; emit('tarch', tri_arch(), SA, 10.)   # 개선문은 55도 돌려 놓으므로 해도 거꾸로 돌려 굽습니다
    save(out+'/it_raw.glb')
