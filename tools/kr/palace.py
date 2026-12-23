# 근정전과 행각을 블렌더로 지어 GLB로 내보냅니다: python3 palace.py <저장할 폴더>
# 좌표는 게임과 같습니다(y가 위, +z가 경기장 쪽). 그늘(R)과 햇빛 가림(G)은 꼭짓점 색으로 구워 넣습니다.
import bpy, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out = sys.argv[1]; random.seed(7)
A = {k: (x/1024, y/1024, w/1024, h/1024) for k, (x, y, w, h) in dict(beam=(2,1,1020,126), beam2=(2,130,1020,60), door=(1,193,254,382), rafter=(258,194,124,124), buyeon=(386,194,124,124), br0=(514,194,252,124), br1=(770,194,252,124), red=(262,326,244,244), block=(514,322,508,252), tile=(4,580,248,440), ridge=(262,578,244,124), soffit=(262,708,244,120), sign=(513,577,254,158), stone=(774,582,244,148), plank=(518,742,244,276), plaster=(774,742,244,276), dark=(262,838,244,180)).items()}
class B:
    def __init__(s): s.v, s.n, s.t, s.f = [], [], [], []
    def quad(s, P, reg, nrm=None, uv=((0,1),(1,1),(1,0),(0,0))):
        P = [Vector(p) for p in P]; n = (P[1]-P[0]).cross(P[3]-P[0]); 
        if n.length < 1e-9: n = (P[2]-P[1]).cross(P[0]-P[1])
        if n.length < 1e-9: return
        n.normalize(); r = A[reg]; o = len(s.v)
        for i, p in enumerate(P): s.v.append(p); s.n.append(Vector(nrm[i]).normalized() if nrm else n); s.t.append((r[0]+r[2]*uv[i][0], r[1]+r[3]*uv[i][1]))
        s.f.append((o, o+1, o+2, o+3))
    def wall(s, a, b, h, reg, nx=1, ny=1, rep=1):   # a에서 b까지 서 있는 면(밖에서 볼 때 a가 왼쪽)
        a, b = Vector(a), Vector(b)
        for i in range(nx):
            for j in range(ny):
                p, q = a.lerp(b, i/nx), a.lerp(b, (i+1)/nx); y0, y1 = Vector((0, h*j/ny, 0)), Vector((0, h*(j+1)/ny, 0)); u0, u1 = i*rep/nx, (i+1)*rep/nx; k = math.floor(u0+1e-6); v0, v1 = 1-j/ny, 1-(j+1)/ny
                s.quad([p+y0, q+y0, q+y1, p+y1], reg, uv=((u0-k, v0), (min(u1-k, 1), v0), (min(u1-k, 1), v1), (u0-k, v1)))
    def box(s, c, d, reg, top=None, front=None, ry=0, nx=1, rep=1, ny=1, bottom=True):
        x, y, z = c; w, h, e = d[0]/2, d[1], d[2]/2; C, Sn = math.cos(ry), math.sin(ry); P = lambda a, b, q: (x + a*C + q*Sn, y + b, z - a*Sn + q*C)
        s.wall(P(-w, 0, e), P(w, 0, e), h, front or reg, nx, ny, rep); s.wall(P(w, 0, -e), P(-w, 0, -e), h, front or reg, nx, ny, rep); s.wall(P(w, 0, e), P(w, 0, -e), h, reg, 1, ny); s.wall(P(-w, 0, -e), P(-w, 0, e), h, reg, 1, ny)
        for i in range(nx):
            a, b = -w+2*w*i/nx, -w+2*w*(i+1)/nx; s.quad([P(a, h, e), P(b, h, e), P(b, h, -e), P(a, h, -e)], top or reg)
            if bottom: s.quad([P(a, 0, -e), P(b, 0, -e), P(b, 0, e), P(a, 0, e)], top or reg)
    def tube(s, a, b, r0, r1, n, reg, seg=1, cap=None):
        a, b = Vector(a), Vector(b); ax = (b-a).normalized(); u = ax.cross(Vector((0,0,1)) if abs(ax.z) < .9 else Vector((0,1,0))).normalized(); w = ax.cross(u)
        D = [u*math.cos(i/n*6.28319)+w*math.sin(i/n*6.28319) for i in range(n+1)]
        for j in range(seg):
            p, q = a.lerp(b, j/seg), a.lerp(b, (j+1)/seg); R0, R1 = r0+(r1-r0)*j/seg, r0+(r1-r0)*(j+1)/seg
            for i in range(n): s.quad([p+D[i]*R0, p+D[i+1]*R0, q+D[i+1]*R1, q+D[i]*R1], reg, [D[i], D[i+1], D[i+1], D[i]], ((i/n, 1-j/seg), ((i+1)/n, 1-j/seg), ((i+1)/n, 1-(j+1)/seg), (i/n, 1-(j+1)/seg)))
        if cap:
            for i in range(0, n, 2): 
                e = lambda k: b + D[k % n]*r1; f = lambda k: (.5+.5*math.cos(k/n*6.283), .5+.5*math.sin(k/n*6.283)); s.quad([b, e(i), e(i+1), e(i+2)], cap, uv=((.5,.5), f(i), f(i+1), f(i+2)))
# ── 지붕 ── W, D: 처마 끝 크기, H: 용마루 높이, sg: 옆 지붕이 올라가는 깊이(합각이 시작되는 곳), smax: 앞 지붕 깊이
def roof(b, W, D, H, sg, y, lift=1.3, pitch=.5, smax=None, hq=1, lean=1.32, raft=1):
    full = D/2; top = smax or full; seg = 7 if hq else 4
    hy = lambda s: H*(max(0, s)/full)**lean
    def pos(x, s, L, c):   # c: 추녀까지의 거리
        k = max(0, 1-c/(L*.42)); return hy(s)+lift*k**2.4*(1-min(1, s/full))**2.2
    PR = [(0, 0), (.3, 0), (.4, .11), (.6, .11), (.7, 0), (1, 0)] if hq else [(0, 0), (.33, .02), (.5, .13), (.67, .02), (1, 0)]
    for side in range(4):
        fr = side % 2 == 0; L = (W if fr else D)/2; dep = (D if fr else W)/2; mx = top if fr else min(sg, top); ang = side*math.pi/2; C, S = math.cos(ang), math.sin(ang)
        def P(x, s, up=0): 
            lim = L-s if (s < sg or smax) else L-sg+.55; c = max(0, lim-abs(x)); k = max(0, 1-c/(L*.42)); out_ = .5*k**2.4*max(0, 1-s/2.5); z = dep-s+out_; Y = y+pos(x, s, L, c)+up; return Vector((x*C+z*S, Y, -x*S+z*C))
        n = int(2*L/pitch); p = 2*L/n
        for i in range(n):
            xc = -L+(i+.5)*p; sm = min(mx, L-abs(xc)+p*.5) if (smax or not fr) else (L-abs(xc)+p*.5 if L-abs(xc) < sg-.55 else mx)
            if sm < .15: continue
            nn = max(1, round(seg*sm/mx)); row = []
            for j in range(nn+1):
                s_ = sm*j/nn; row.append([P(xc+(u-.5)*p, s_, h) for u, h in PR])
            for j in range(nn):   # 처마 끝은 아래에서도 보이므로 뒷면을 막습니다
                if sm*j/nn < 6: k = Vector((0, -.1, 0)); b.quad([row[j][-1]+k, row[j][0]+k, row[j+1][0]+k, row[j+1][-1]+k], 'soffit')
                for q in range(len(PR)-1):
                    a, c_, d_, e = row[j][q], row[j][q+1], row[j+1][q+1], row[j+1][q]; s0, s1 = sm*j/nn, sm*(j+1)/nn; f = 6.5
                    v0 = (s0 % f)/f; v1 = v0+(s1-s0)/f
                    if v1 > 1: v0, v1 = v0-(v1-1), 1
                    b.quad([a, c_, d_, e], 'tile', uv=((q/9, 1-v0), ((q+1)/9, 1-v0), ((q+1)/9, 1-v1), (q/9, 1-v1)))
            a = P(xc-.2*p, -.02, .0); c_ = P(xc+.2*p, -.02, .0); u_ = Vector((0, .2, 0)); b.quad([a-u_*.9, c_-u_*.9, c_+u_*.7, a+u_*.7], 'dark')   # 수막새
        # 처마 두께와 밑면
        m = 28 if hq else 14
        for i in range(m):
            x0, x1 = -L+2*L*i/m, -L+2*L*(i+1)/m; a, c_ = P(x0, 0), P(x1, 0); dn = Vector((0, -.26, 0)); b.quad([a+dn, c_+dn, c_, a], 'red'); 
            I = lambda x: P(max(-L+2.6, min(L-2.6, x)), 2.6, -.62); i0, i1 = I(x0), I(x1); b.quad([i0, i1, c_+dn, a+dn], 'soffit')
        if raft:
            r = int(2*L/(.62 if hq else 1.24)); 
            for i in range(r):
                x = -L+(i+.5)*2*L/r; c = L-abs(x)
                if c < .5: continue
                dpt = min(2.5, c); a, e = P(x, dpt, -.72-.0*c), P(x, .62, -.44); b.tube(a, e, .13, .125, 6 if hq else 4, 'soffit', 1, 'rafter')
                if hq: a, e = P(x, 1.3, -.42), P(x, .1, -.3); ax = (e-a).normalized(); w = Vector((C, 0, -S))*.085; h = Vector((0, .15, 0)); b.quad([a-w, a+w, e+w, e-w], 'soffit'); b.quad([a+w, a+w+h, e+w+h, e+w], 'soffit'); b.quad([e-w, e+w, e+w+h, e-w+h], 'buyeon'); b.quad([e-w, e-w+h, a-w+h, a-w], 'soffit')
        # 추녀마루
        if side < 4:
            pts = [P(-(L-s), s, .1) for s in [t/9*min(sg, top) for t in range(10)]]
            strip(b, pts, .34, .42)
            tip = pts[0]; 
            if hq:
                for q in range(5): t = pts[0].lerp(pts[2], .1+q*.19); b.tube(t+Vector((0,.4,0)), t+Vector((0,.82,0)), .13, .05, 5, 'dark')
                b.box((pts[3].x, pts[3].y+.3, pts[3].z), (.42, .75, .42), 'dark')
    if not smax:   # 합각과 용마루
        rl = W/2-sg; yg = y+hy(sg)
        for sx in (-1, 1):
            m = 8; X = sx*(rl+.1)
            for i in range(m):
                z0, z1 = (full-sg)*(-1+2*i/m), (full-sg)*(-1+2*(i+1)/m); t0, t1 = y+hy(full-abs(z0)), y+hy(full-abs(z1)); q = [(X, yg-.1, -z0*sx*-1), (X, yg-.1, -z1*sx*-1), (X, t1, z1*sx), (X, t0, z0*sx)]
                q = [(X, yg-.1, -sx*z0), (X, yg-.1, -sx*z1), (X, t1, -sx*z1), (X, t0, -sx*z0)]; b.quad(q, 'plank', uv=((i/m,1),((i+1)/m,1),((i+1)/m,1-(t1-yg)/6),(i/m,1-(t0-yg)/6)))
            for sz in (-1, 1): strip(b, [Vector((sx*(rl+.45), y+hy(s)+.12, sz*(full-s))) for s in [sg+(full-sg)*t/6 for t in range(7)]], .4, .5)
        pts = [Vector((-rl-.5+(2*rl+1)*t/14, y+H+.05+.55*abs(t/7-1)**2.6, 0)) for t in range(15)]; strip(b, pts, .62, .85)
        for sx in (-1, 1): 
            c = Vector((sx*(rl+.35), y+H+1.3, 0)); b.box((c.x, c.y, 0), (.9, .7, .5), 'dark'); b.box((c.x+sx*.12, c.y+.7, 0), (.62, .7, .46), 'dark'); b.box((c.x-sx*.18, c.y+1.35, 0), (.5, .35, .4), 'dark')
def strip(b, pts, w, h):   # 흰 회를 바른 마루
    for i in range(len(pts)-1):
        a, c = pts[i], pts[i+1]; d = c-a; t = Vector((d.z, 0, -d.x)); t.normalize(); t *= w/2; u = Vector((0, h, 0)); r = 'ridge'
        b.quad([a-t, a+t, a+t+u, a-t+u], 'dark') if i == 0 else 0; b.quad([c+t, c-t, c-t+u, c+t+u], 'dark') if i == len(pts)-2 else 0
        b.quad([a+t, c+t, c+t+u, a+t+u], r); b.quad([c-t, a-t, a-t+u, c-t+u], r); b.quad([a+t*1.15+u, c+t*1.15+u, c-t*1.15+u, a-t*1.15+u], 'dark')
def bracket(b, x, y, z, ry, hq, s=1):  # 공포: 층층이 앞으로 내민 받침
    C, S = math.cos(ry), math.sin(ry); at = lambda q: (x+q*S, z+q*C)
    for k in range(3):
        px, pz = at(.12+k*.3); b.box((px, y+k*.3*s, pz), (.2*s, .24*s, .85+k*.5), 'br0' if k % 2 else 'br1', ry=ry, bottom=hq > 0)
        for q in ((0, .34*(k+1)) if hq else (.34*(k+1),)): px, pz = at(q); b.box((px, y+k*.3*s+.06, pz), ((1.0-.12*k)*s, .2*s, .16), 'br1' if k % 2 else 'br0', ry=ry)
def body(b, w, d, y, h, nx, nz, hq, doors=True):  # 기둥과 문
    X = [-w/2+w*i/nx for i in range(nx+1)]; Z = [-d/2+d*i/nz for i in range(nz+1)]; bh = .62
    for side in range(4):
        fr = side % 2 == 0; L, dep, n = (w, d, nx) if fr else (d, w, nz); a = side*math.pi/2; C, S = math.cos(a), math.sin(a); P = lambda x, z, yy=0: (x*C+z*S, y+yy, -x*S+z*C)
        for i in range(n+1):
            x = -L/2+L*i/n
            if i < n or 1: b.tube(P(x, dep/2), P(x, dep/2, h), .34, .3, 12 if hq else 6, 'red', 5); q = P(x, dep/2); b.box((q[0], y-.02, q[2]), (1.0, .22, 1.0), 'stone')
        for i in range(n):
            x0, x1 = -L/2+L*i/n+.28, -L/2+L*(i+1)/n-.28; m = max(1, round((x1-x0)/1.7)); z = dep/2-.12; H = h-bh-.9
            for j in range(m):
                u0, u1 = x0+(x1-x0)*j/m, x0+(x1-x0)*(j+1)/m
                if doors: b.wall(P(u0, z, .3), P(u1, z, .3), H-.3, 'door', 1, 4)
                else: b.wall(P(u0, z, .3), P(u1, z, .3), H-.3, 'door' if fr else 'plank', 1, 2)
                if hq and j: q = P(u0, z+.05, .0); b.box((q[0], q[1], q[2]), (.14, H, .16), 'red', ry=a)
            q = P((x0+x1)/2, z+.04); b.box((q[0], y, q[2]), (x1-x0, .34, .3), 'red', ry=a, nx=2); b.box((q[0], y+H, q[2]), (x1-x0, .3, .26), 'red', ry=a, nx=2); b.wall(P(x0, z, H+.3), P(x1, z, H+.3), .62, 'soffit', 2)
        for yy, hh, e, rg in ((h-bh, bh, .5, 'beam'), (h, .3, .85, 'beam2')): q = P(0, dep/2); b.box((q[0], y+yy, q[2]), (L+e, hh, e), 'soffit', front=rg, ry=a, nx=n*2, rep=n/ (2 if rg == 'beam' else 6))
        nb = n*(2 if hq else 1)
        for i in range(nb+1): q = P(-L/2+L*i/nb, dep/2); b.wall(P(-L/2+L*i/nb, dep/2+.05, h+.3), P(-L/2+L*min(nb, i+1)/nb, dep/2+.05, h+.3), 1.0, 'soffit') if i < nb else 0; bracket(b, q[0], y+h+.32, q[2], a, hq, 1.05)
def rail(b, a, c, hq):   # 돌난간
    a, c = Vector(a), Vector(c); L = (c-a).length; n = max(1, round(L/2.1)); ry = math.atan2(-(c-a).z, (c-a).x)
    for i in range(n+1):
        p = a.lerp(c, i/n); b.box(p, (.24, 1.02, .24), 'stone', ry=ry); b.tube(p+Vector((0,1.02,0)), p+Vector((0,1.2,0)), .09, .14, 6, 'stone'); b.tube(p+Vector((0,1.2,0)), p+Vector((0,1.42,0)), .14, .03, 6, 'stone')
        if i < n: q = a.lerp(c, (i+1)/n); u = Vector((0, .78, 0)); b.tube(p+u, q+u, .085, .085, 6 if hq else 4, 'stone'); m = p.lerp(q, .5); b.box(m+Vector((0,.05,0)), (.3, .66, .16), 'stone', ry=ry)
def terrace(b, w, d, y, h, hq, gap):  # 월대
    for side in range(4):
        fr = side % 2 == 0; L, dep = (w, d) if fr else (d, w); a = side*math.pi/2; C, S = math.cos(a), math.sin(a); P = lambda x, z, yy=0: Vector((x*C+z*S, y+yy, -x*S+z*C)); n = round(L/4)
        b.wall(P(-L/2, dep/2), P(L/2, dep/2), h-.2, 'block', n, 1, L/9); b.box(P(0, dep/2+.0, h-.2), (L+.36, .22, .7), 'stone', ry=a, nx=n)
        if side == 2: continue
        if fr: rail(b, P(-L/2+.2, dep/2-.1, h), P(-gap, dep/2-.1, h), hq); rail(b, P(gap, dep/2-.1, h), P(L/2-.2, dep/2-.1, h), hq)
        else: rail(b, P(-L/2+.2, dep/2-.1, h), P(L/2-.2, dep/2-.1, h), hq)
    m = 10
    for i in range(m):
        for j in range(6): x0, x1, z0, z1 = -w/2+w*i/m, -w/2+w*(i+1)/m, -d/2+d*j/6, -d/2+d*(j+1)/6; b.quad([(x0, y+h, z1), (x1, y+h, z1), (x1, y+h, z0), (x0, y+h, z0)], 'block')
def stairs(b, z, y, h, w, n):
    for i in range(n):
        yy = y+h*(1-(i+1)/n); 
        for x in (-w/3, w/3): b.box((x, y, z+.34*(i+.5)), (w/3-.1, yy-y+h/n, .36), 'stone', bottom=False)
    a, c = Vector((0, y+h, z)), Vector((0, y, z+.34*n)); t = Vector((w/6-.06, 0, 0)); [b.quad([c.lerp(a, i/6)-t+t*2*j/3, c.lerp(a, i/6)-t+t*2*(j+1)/3, c.lerp(a, (i+1)/6)-t+t*2*(j+1)/3, c.lerp(a, (i+1)/6)-t+t*2*j/3], 'stone') for i in range(6) for j in range(3)]
    for x in (-w/2-.12, -w/6+.02, w/6-.02, w/2+.12): 
        q = Vector((.13, 0, 0)); u = Vector((0, .24, 0)); a, c = Vector((x, y+h, z)), Vector((x, y, z+.34*n+.2)); b.quad([c-q+u, c+q+u, a+q+u, a-q+u], 'stone'); b.quad([c+q, a+q, a+q+u, c+q+u], 'stone'); b.quad([a-q, c-q, c-q+u, a-q+u], 'stone'); b.box((x, y, z+.34*n+.2), (.34, .8, .34), 'stone')
def hall(hq):
    b = B(); terrace(b, 46, 36, 0, 1.35, hq, 3.6); terrace(b, 38, 28.5, 1.35, 1.35, hq, 3.6); stairs(b, 18.2, 0, 1.35, 6.4, 6); stairs(b, 14.45, 1.35, 1.35, 6.4, 6); b.box((0, 2.7, 0), (32, .55, 22.5), 'stone', front='block', nx=8, rep=4)
    body(b, 29, 19.5, 3.25, 6.2, 5, 5, hq); roof(b, 38.5, 29, 8.6, 9, 9.95, 1.5, .5 if hq else 1., smax=7.2, hq=hq)
    b.box((0, 13.1, 0), (24.5, 1.2, 15), 'plank', nx=10, rep=5); body(b, 23, 13.6, 14.2, 2.7, 5, 3, hq); roof(b, 32, 22.6, 6.6, 4.6, 17.7, 1.4, .5 if hq else 1., hq=hq)
    q = Vector((0, 15.1, 8.0)); b.quad([(-1.75, 14.5, 7.75), (1.75, 14.5, 7.75), (1.75, 16.65, 8.3), (-1.75, 16.65, 8.3)], 'sign'); b.quad([(1.75, 14.5, 7.65), (-1.75, 14.5, 7.65), (-1.75, 16.65, 8.2), (1.75, 16.65, 8.2)], 'plank')
    return b
def corridor(hq):   # 행각: 한 칸 묶음(길이 22m)을 이어 붙입니다. 앞면은 +z
    b = B(); L, n = 22, 5; b.box((0, 0, 0), (L, .7, 9), 'stone', front='block', nx=6, rep=3)
    for i in range(n+1):
        x = -L/2+L*i/n; b.tube((x if i else x+.01, .7, 3.4), (x, 4.1, 3.4), .24, .22, 10 if hq else 6, 'red', 4)
        if i < n: b.box((x+L/n/2, 4.1, 3.4), (L/n, .42, .34), 'soffit', front='beam', nx=2, rep=1 if 0 else .5); b.wall((x, .7, -1.4), (x+L/n, .7, -1.4), 1.2, 'block', 2, 1, .5); b.wall((x, 1.9, -1.4), (x+L/n, 1.9, -1.4), 2.7, 'plaster' if i % 2 else 'door', 2 if i % 2 else 3, 3, 1 if i % 2 else 3)
    b.quad([(-L/2, 4.6, -1.4), (L/2, 4.6, -1.4), (L/2, 4.5, 3.4), (-L/2, 4.5, 3.4)], 'soffit')
    pit, W = (.5 if hq else 1.), L; D, H, y = 11.4, 3.1, 4.55; P = lambda x, s, up=0: Vector((x, y+H*(s/(D/2))**1.25+up, D/2-s)); m = int(L/pit)
    PR = [(0, 0), (.3, 0), (.4, .1), (.5, .13), (.6, .1), (.7, 0), (1, 0)] if hq else [(0, 0), (.33, .02), (.5, .13), (.67, .02), (1, 0)]
    for sd in (1, -1):
        for i in range(m):
            for j in range(4):
                for q in range(len(PR)-1):
                    F = lambda u, s: (lambda p: Vector((p.x*sd, p.y, p.z*sd)))(P(-L/2+(i+u[0])*pit, s, u[1])); s0, s1 = D/2*j/4, D/2*(j+1)/4; b.quad([F(PR[q], s0), F(PR[q+1], s0), F(PR[q+1], s1), F(PR[q], s1)], 'tile', uv=((q/9, 1-j/4), ((q+1)/9, 1-j/4), ((q+1)/9, 1-(j+1)/4), (q/9, 1-(j+1)/4)))
            if sd > 0: x = -L/2+(i+.5)*pit; b.tube((x, y-.05, 3.2), (x, y-.32, D/2-.25), .11, .11, 6 if hq else 4, 'soffit', 1, 'rafter'); b.quad([(x-.1, y-.16, D/2+.02), (x+.1, y-.16, D/2+.02), (x+.1, y+.13, D/2+.02), (x-.1, y+.13, D/2+.02)], 'dark')
        b.wall((-L/2*sd, y-.2, D/2*sd), (L/2*sd, y-.2, D/2*sd), .22, 'red', 6); 
    b.quad([(-L/2, y-.1, 3.3), (L/2, y-.1, 3.3), (L/2, y-.18, D/2), (-L/2, y-.18, D/2)], 'soffit'); strip(b, [Vector((-L/2+L*t/6, y+H, 0)) for t in range(7)], .5, .6)
    for sx in (-1, 1): 
        for i in range(6): z0, z1 = -4.4+8.8*i/6, -4.4+8.8*(i+1)/6; yy = lambda z: y+H*(1-abs(z)/(D/2))**1.25; q = [(sx*(L/2-.02), .7 if abs(z0+z1)/2 > 99 else 4.4, -sx*z0), (sx*(L/2-.02), 4.4, -sx*z1), (sx*(L/2-.02), yy(z1), -sx*z1), (sx*(L/2-.02), yy(z0), -sx*z0)]; b.quad(q, 'plaster')
    return b
def stele():   # 품계석
    b = B(); b.box((0, 0, 0), (.62, .16, .42), 'stone'); b.box((0, .16, 0), (.4, .92, .2), 'stone'); b.tube((0, 1.06, -.1), (0, 1.06, .1), .2, .2, 10, 'stone'); return b
el, az = math.radians(30), math.radians(42); SUN = Vector((math.sin(az)*math.cos(el), math.sin(el), math.cos(az)*math.cos(el)))
RAY = [(lambda r, a: (r*math.cos(a), r*math.sin(a), math.sqrt(1-r*r)))(math.sqrt((i+.5)/40), i*2.39996) for i in range(40)]
def bake(b, suns, ground=True):   # 그늘과 햇빛
    v = b.v+[Vector(p) for p in ((-300, 0, -300), (-300, 0, 300), (300, 0, 300), (300, 0, -300))]; T = BVHTree.FromPolygons(v, b.f+[tuple(range(len(b.v), len(b.v)+4))]); C, memo = [], {}
    cen = {}
    for f in b.f:
        c = sum((b.v[i] for i in f), Vector())/4
        for i in f: cen[i] = c
    for i, (p, n) in enumerate(zip(b.v, b.n)):
        k = (*(round(q, 2) for q in p), *(round(q, 1) for q in n))
        if k not in memo:
            o = p.lerp(cen[i], .06)+n*.03; t = n.cross(Vector((0, 1, 0)) if abs(n.y) < .9 else Vector((1, 0, 0))).normalized(); u = n.cross(t); h = 0
            for a, c, z in RAY: q = T.ray_cast(o, t*a+u*c+n*z, 9.); h += 0 if q[0] is None else 1-q[3]/9*.8
            s = [sum(T.ray_cast(o, (S+Vector((random.uniform(-.02,.02), random.uniform(-.02,.02), random.uniform(-.02,.02)))).normalized())[0] is None for _ in range(4))/4 for S in suns]; memo[k] = (1-h/40, *s)
        C.append(memo[k])
    return C
def rotY(v, a): return Vector((v.x*math.cos(a)+v.z*math.sin(a), v.y, -v.x*math.sin(a)+v.z*math.cos(a)))
def emit(name, b, suns):
    C = bake(b, suns); me = bpy.data.meshes.new(name); Z = lambda p: (p.x, -p.z, p.y); me.from_pydata([Z(p) for p in b.v], [], b.f); uv = me.uv_layers.new(name='UVMap'); 
    for l in me.loops: t = b.t[l.vertex_index]; uv.data[l.index].uv = (t[0], 1-t[1])
    ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(C): ca.data[i].color = (c[0], c[1], c[2] if len(c) > 2 else 1, 1)
    me.normals_split_custom_set_from_vertices([Z(n) for n in b.n]); me.materials.append(M); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); print(name, len(b.f)*2, '삼각형')
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/..'); from texmat import texmat; M = texmat('palace')
S2 = [rotY(SUN, -math.pi/2), rotY(SUN, math.pi/2)]   # 서쪽 행각(+x를 봄), 동쪽 행각(-x를 봄)
emit('hall', hall(1), [SUN]); emit('hall_lo', hall(0), [SUN]); emit('corr', corridor(1), S2); emit('corr_lo', corridor(0), S2); emit('stele', stele(), [SUN])
bpy.ops.export_scene.gltf(filepath=out+'/kr_raw.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_yup=True)
