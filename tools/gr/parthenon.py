# 파르테논 신전(오늘날의 무너진 모습)을 블렌더로 지어 GLB로 내보냅니다: python3 parthenon.py <저장할 폴더>
# 앞면(+z)이 경기장 쪽입니다. 지붕은 없고, 긴 벽 가운데가 무너져 있습니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; random.seed(5)
atlas(dict(shaft=(2,2,252,508), block=(258,2,508,252), step=(770,2,252,252), plain=(516,260,248,248), broken=(772,260,248,248), arch=(0,513,512,94), frieze=(0,609,512,126), cornice=(0,737,512,62), soffit=(0,801,512,62), floor=(514,514,508,252), rock=(516,772,504,248), dark=(4,868,248,152), cap=(260,868,248,152)))
W, D, SH, TR = 30.9, 69.5, .55, .72; Y0 = SH*3; HC = 10.43; AX, AZ = W/2-1.05, D/2-1.05
def column(b, x, z, y0, h, r0, r1, hq, frac=1.):   # 도리스 기둥: 홈 20줄, 가운데가 살짝 부푼 몸, 접시 모양 머리
    sh = h-.86; top = sh*frac; nf = 20 if hq else 10; seg = (6 if hq else 2) if frac > .5 else (3 if hq else 1); R = lambda t: r0+(r1-r0)*t+.014*math.sin(math.pi*t)
    for j in range(seg):
        t0, t1 = frac*j/seg, frac*(j+1)/seg
        for i in range(nf):
            a0, a1 = i/nf*6.28319, (i+1)/nf*6.28319; S = [0, 1/3, 2/3, 1] if hq else [0, 1]
            for k in range(len(S)-1):
                def P(s, t):
                    a = a0+(a1-a0)*s; dp = (1-.055*math.sin(math.pi*s)) if hq else 1; r = R(t)*dp; return Vector((x+math.cos(a)*r, y0+sh*t, z+math.sin(a)*r))
                def Nn(s): a = a0+(a1-a0)*s+((.5-s)*1.75 if hq else 0); return (math.cos(a), 0, math.sin(a))
                am = a0+(a1-a0)*(S[k]+S[k+1])/2; b.face([P(S[k], t0), P(S[k+1], t0), P(S[k+1], t1), P(S[k], t1)], 'shaft', (math.cos(am), 0, math.sin(am)), [Nn(S[k]), Nn(S[k+1]), Nn(S[k+1]), Nn(S[k])], ((i/nf+S[k]/nf, 1-t0), (i/nf+S[k+1]/nf, 1-t0), (i/nf+S[k+1]/nf, 1-t1), (i/nf+S[k]/nf, 1-t1)))
    yt = y0+top
    if frac < 1:   # 부러진 윗면
        n = 10; r = R(frac)*.97; tilt = random.uniform(-.18, .18); a0 = random.uniform(0, 6)
        for i in range(0, n, 2): e = lambda k: Vector((x+math.cos(a0+k/n*6.283)*r, yt+math.cos(k/n*6.283)*tilt*r+random.uniform(-.05, .05)*0, z+math.sin(a0+k/n*6.283)*r)); b.face([Vector((x, yt+.06, z)), e(i), e(i+1), e(i+2)], 'broken', (0, 1, 0))
        return
    n = 20 if hq else 10; pr = [(r1, 0), (r1+.02, .1), (r1*1.2, .3), (r1*1.36, .44), (r1*1.38, .5)] if hq else [(r1, 0), (r1*1.36, .46)]
    for q in range(len(pr)-1):
        for i in range(n):
            a0, a1 = i/n*6.28319, (i+1)/n*6.28319; P = lambda a, k: Vector((x+math.cos(a)*pr[k][0], yt+pr[k][1], z+math.sin(a)*pr[k][0])); sl = .7
            b.face([P(a0, q), P(a1, q), P(a1, q+1), P(a0, q+1)], 'cap', (math.cos(a0), 0, math.sin(a0)), [(math.cos(a0), -sl, math.sin(a0)), (math.cos(a1), -sl, math.sin(a1))]*2 if 0 else [(math.cos(a0), -sl, math.sin(a0)), (math.cos(a1), -sl, math.sin(a1)), (math.cos(a1), -sl, math.sin(a1)), (math.cos(a0), -sl, math.sin(a0))], ((i/n, 1), ((i+1)/n, 1), ((i+1)/n, .5), (i/n, .5)))
    e = r1*1.42; b.box((x, yt+.5, z), (2*e, .36, 2*e), 'cap')
def entab(b, a, c, n, y, hq, skip=(), out=1):   # a에서 c까지 n칸의 보(아키트레이브, 프리즈, 코니스). skip: 무너진 칸
    a, c = Vector(a), Vector(c); d = (c-a)/n; L = d.length; ry = math.atan2(-d.z, d.x); nrm = Vector((d.z, 0, -d.x)).normalized()*out
    for i in range(n):
        if i in skip: continue
        m = a+d*(i+.5); ends = (i-1 in skip or i == 0, i+1 in skip or i == n-1)
        b.box((m.x, y, m.z), (L, 1.35, 1.75), 'plain', front='arch', ry=ry, nx=2, rep=1, ny=2); b.box((m.x, y+1.35, m.z), (L, 1.35, 1.6), 'plain', front='frieze', ry=ry, nx=2, rep=1, ny=2)
        q = m+nrm*.38; b.box((q.x, y+2.7, q.z), (L, .2, 2.6), 'soffit', front='cornice', ry=ry, nx=2, rep=1, bottom=True); b.box((q.x, y+2.9, q.z), (L, .42, 2.75), 'plain', front='cornice', ry=ry, nx=2, rep=1, bottom=False)
        for k, e in enumerate(ends):   # 끊긴 끝은 깨진 면으로 막습니다
            if e and (i > 0 if k == 0 else i < n-1): p = a+d*(i+k); t = nrm*.88; u = Vector((0, 2.7, 0)); b.face([p-t+Vector((0, y, 0)), p+t+Vector((0, y, 0)), p+t+Vector((0, y, 0))+u, p-t+Vector((0, y, 0))+u], 'broken', -d if k == 0 else d)
def pediment(b, z, y, sg, hq, broken):   # 박공: 세모 벽과 비스듬한 처마
    hw = W/2+.3; H = 3.9; n = 16
    for i in range(n):
        x0, x1 = -hw+2*hw*i/n, -hw+2*hw*(i+1)/n; h0, h1 = H*(1-abs(x0)/hw), H*(1-abs(x1)/hw)
        if broken and 5 <= i <= 10: h0, h1 = min(h0, .8+random.uniform(0, 1.2) if i > 5 else h0), min(h1, .8+random.uniform(0, 1.2) if i < 10 else h1)
        b.face([(x0, y, z-sg*.35), (x1, y, z-sg*.35), (x1, y+h1, z-sg*.35), (x0, y+h0, z-sg*.35)], 'plain', (0, 0, sg), uv=((i/n, 1), ((i+1)/n, 1), ((i+1)/n, 1-h1/H), (i/n, 1-h0/H))); b.face([(x0, y, z-sg*1.1), (x1, y, z-sg*1.1), (x1, y+h1, z-sg*1.1), (x0, y+h0, z-sg*1.1)], 'block', (0, 0, -sg), uv=((i/n, 1), ((i+1)/n, 1), ((i+1)/n, 1-h1/H), (i/n, 1-h0/H)))
        if broken and 5 <= i <= 10: b.face([(x0, y+h0, z-sg*.35), (x1, y+h1, z-sg*.35), (x1, y+h1, z-sg*1.1), (x0, y+h0, z-sg*1.1)], 'broken', (0, 1, 0)); continue
        s = 1 if (x0+x1) < 0 else -1; u = Vector((0, .62, 0)); f, k = z+sg*.75, z-sg*1.15; p0, p1 = Vector((x0, y+h0, 0)), Vector((x1, y+h1, 0)); Zf, Zk = Vector((0, 0, f)), Vector((0, 0, k))
        b.face([p0+Zf, p1+Zf, p1+Zf+u, p0+Zf+u], 'cornice', (0, 0, sg), uv=((i/n*4 % 1, 1), ((i/n*4 % 1)+.25, 1), ((i/n*4 % 1)+.25, 0), (i/n*4 % 1, 0))); b.face([p0+Zf+u, p1+Zf+u, p1+Zk+u, p0+Zk+u], 'plain', (0, 1, 0)); b.face([p0+Zf, p1+Zf, p1+Zk, p0+Zk], 'soffit', (0, -1, 0)); b.face([p0+Zk, p1+Zk, p1+Zk+u, p0+Zk+u], 'plain', (0, 0, -sg))
def wall(b, a, c, n, y, H, th, out, door=None):   # 신전 안쪽 방의 벽: 칸마다 높이가 다른 무너진 벽
    a, c = Vector(a), Vector(c); d = (c-a)/n; nrm = Vector((d.z, 0, -d.x)).normalized()*out; t = nrm*th/2; hs = [H(i/n) for i in range(n+1)]
    for i in range(n):
        if door and door[0] <= i < door[1]: continue
        p, q = a+d*i, a+d*(i+1); h0, h1 = hs[i], hs[i+1]; m = max(2, round(max(h0, h1)/2.6)); Yv = Vector((0, y, 0))
        for j in range(m):
            u0, u1 = Vector((0, h0*j/m, 0)), Vector((0, h1*j/m, 0)); v0, v1 = Vector((0, h0*(j+1)/m, 0)), Vector((0, h1*(j+1)/m, 0)); g = lambda hh: 1-(hh % 5.2)/5.2
            for sgn in (1, -1):
                o = t*sgn; uvv = ((i*.5 % 1, 1-j/m*.999), (i*.5 % 1+.5, 1-j/m*.999), (i*.5 % 1+.5, 1-(j+1)/m), (i*.5 % 1, 1-(j+1)/m)); b.face([p+o+Yv+u0, q+o+Yv+u1, q+o+Yv+v1, p+o+Yv+v0], 'block', nrm*sgn, uv=uvv)
        b.face([p-t+Yv+Vector((0, h0, 0)), q-t+Yv+Vector((0, h1, 0)), q+t+Yv+Vector((0, h1, 0)), p+t+Yv+Vector((0, h0, 0))], 'broken', (0, 1, 0))
        for k, (pp, hh) in enumerate(((p, h0), (q, h1))):
            if (k == 0 and (i == 0 or (door and i == door[1]))) or (k == 1 and (i == n-1 or (door and i == door[0]-1))): b.face([pp-t+Yv, pp+t+Yv, pp+t+Yv+Vector((0, hh, 0)), pp-t+Yv+Vector((0, hh, 0))], 'block', -d if k == 0 else d)
def temple(hq):
    b = B()
    for i in range(3):   # 세 단
        w, d = W+2*TR*(2-i), D+2*TR*(2-i); y = SH*i
        for side in range(4):
            fr = side % 2 == 0; L, dep = (w, d) if fr else (d, w); a = side*math.pi/2; C, S = math.cos(a), math.sin(a); P = lambda x, zz, yy=0: Vector((x*C+zz*S, y+yy, -x*S+zz*C)); n = max(2, round(L/5))
            b.wall(P(-L/2, dep/2), P(L/2, dep/2), SH, 'step', n, 1, L/6.4)
            for k in range(n): x0, x1 = -L/2+L*k/n, -L/2+L*(k+1)/n; b.face([P(x0, dep/2, SH), P(x1, dep/2, SH), P(x1, dep/2-TR-.05, SH), P(x0, dep/2-TR-.05, SH)], 'floor', (0, 1, 0), uv=((k % 2*.5, .25), (k % 2*.5+.5, .25), (k % 2*.5+.5, 0), (k % 2*.5, 0)))
    nx, nz = 8, 18
    for i in range(nx):
        for j in range(nz): x0, x1, z0, z1 = -W/2+W*i/nx, -W/2+W*(i+1)/nx, -D/2+D*j/nz, -D/2+D*(j+1)/nz; b.face([(x0, Y0, z1), (x1, Y0, z1), (x1, Y0, z0), (x0, Y0, z0)], 'floor', (0, 1, 0), uv=((i % 2*.5, (j % 2)*.5+.5), (i % 2*.5+.5, (j % 2)*.5+.5), (i % 2*.5+.5, (j % 2)*.5), (i % 2*.5, (j % 2)*.5)))
    # 바깥 기둥 8 x 17. 동쪽(+x) 긴 줄 가운데는 폭발로 무너졌습니다
    BR = {7: .62, 8: .34, 9: .2, 10: .45, 11: .74}; XS = [-AX+2*AX*i/7 for i in range(8)]; ZS = [-AZ+2*AZ*j/16 for j in range(17)]
    for i, x in enumerate(XS):
        for z in (AZ, -AZ): column(b, x, z, Y0, HC, .95, .74, hq)
    for j in range(1, 16):
        column(b, -AX, ZS[j], Y0, HC, .95, .74, hq, 1. if j not in (8, 9) else (.8 if j == 8 else .55)); column(b, AX, ZS[j], Y0, HC, .95, .74, hq, BR.get(j, 1.))
    ye = Y0+HC
    entab(b, (-AX-.9, 0, AZ), (AX+.9, 0, AZ), 7, ye, hq); entab(b, (AX+.9, 0, -AZ), (-AX-.9, 0, -AZ), 7, ye, hq)
    entab(b, (AX, 0, AZ+.0), (AX, 0, -AZ), 16, ye, hq, skip=(6, 7, 8, 9, 10, 11)); entab(b, (-AX, 0, -AZ), (-AX, 0, AZ), 16, ye, hq, skip=(7, 8, 9))
    pediment(b, AZ, ye+3.32, 1, hq, False); pediment(b, -AZ, ye+3.32, -1, hq, True)
    # 안쪽 방: 앞뒤 여섯 기둥과 무너진 벽
    cx, cz = 10.7, 24.0; hc2 = 10.05
    for sg in (1, -1):
        for i in range(6): column(b, -8.6+17.2*i/5, sg*(cz+4.3), Y0+.35, hc2-.35, .82, .64, hq)
        b.box((0, Y0, sg*(cz+4.3)), (19.6, .35, 2.2), 'step', top='floor', nx=4, rep=3)
        entab_in = [(-9.6, 0, sg*(cz+4.3)), (9.6, 0, sg*(cz+4.3))] if sg > 0 else [(9.6, 0, sg*(cz+4.3)), (-9.6, 0, sg*(cz+4.3))]
        m0 = Vector(entab_in[0]); m1 = Vector(entab_in[1])
        for k in range(5): p = m0.lerp(m1, (k+.5)/5); b.box((p.x, Y0+hc2, p.z), (19.2/5, 1.2, 1.5), 'plain', front='arch', nx=2, rep=1, ny=2)
        Hf = lambda t: 10.4-2.6*math.sin(math.pi*t)**2*random.uniform(.2, 1) if sg > 0 else 9.6-5*math.sin(math.pi*t)*random.uniform(.5, 1)
        wall(b, (-cx, 0, sg*cz), (cx, 0, sg*cz), 12, Y0, Hf, 1.3, sg if 1 else 1, door=(4, 8)) if sg > 0 else wall(b, (cx, 0, sg*cz), (-cx, 0, sg*cz), 12, Y0, Hf, 1.3, 1, door=(4, 8))
    for sx in (-1, 1):
        def Hs(t, sx=sx): k = math.exp(-((t-.52)/.2)**2); base = 10.6-(8.8 if sx > 0 else 5.6)*k; return max(1.1, base+random.uniform(-.7, .5)*(k*1.4+.15))
        wall(b, (sx*cx, 0, cz) if sx > 0 else (sx*cx, 0, -cz), (sx*cx, 0, -cz) if sx > 0 else (sx*cx, 0, cz), 24, Y0, Hs, 1.3, 1)
    wall(b, (cx, 0, -6.5), (-cx, 0, -6.5), 10, Y0, lambda t: 1.2+random.uniform(0, 1.6)+2.5*abs(t-.5), 1.1, 1, door=(4, 6))   # 방을 나누던 벽의 밑동
    return b
def drum():    # 쓰러진 기둥 북돌(지름 1.8, 누운 길이 1.1)
    b = B(); column(b, 0, 0, -.2, 1.5+.86, .92, .9, 1, frac=.999); return b
def drum_only(hq):
    b = B(); n = 20 if hq else 10; r, h = .9, 1.05
    for i in range(n):
        a0, a1 = i/n*6.28319, (i+1)/n*6.28319; P = lambda a, y, k=1: Vector((math.cos(a)*r*k, y, math.sin(a)*r*k)); dp = .945
        am = (a0+a1)/2; b.face([P(a0, 0), P(am, 0, dp), P(am, h, dp), P(a0, h)], 'shaft', (math.cos(a0), 0, math.sin(a0)), uv=((0, .3), (.1, .3), (.1, .1), (0, .1))); b.face([P(am, 0, dp), P(a1, 0), P(a1, h), P(am, h, dp)], 'shaft', (math.cos(a1), 0, math.sin(a1)), uv=((.1, .3), (.2, .3), (.2, .1), (.1, .1)))
    for y, hn in ((h, 1), (0, -1)):
        for i in range(0, n, 2): e = lambda k: Vector((math.cos(k/n*6.283)*r*.95, y, math.sin(k/n*6.283)*r*.95)); b.face([Vector((0, y, 0)), e(i), e(i+1), e(i+2)], 'broken', (0, hn, 0), uv=((.5, .5), (.5+.5*math.cos(i/n*6.283), .5+.5*math.sin(i/n*6.283)), (.5+.5*math.cos((i+1)/n*6.283), .5+.5*math.sin((i+1)/n*6.283)), (.5+.5*math.cos((i+2)/n*6.283), .5+.5*math.sin((i+2)/n*6.283))))
    return b
def block():   # 흩어진 대리석 덩이(1 x 1 x 1, 놓을 때 늘려 씁니다)
    b = B(); b.box((0, 0, 0), (1, 1, 1), 'plain', top='broken', nx=2, ny=2); return b
def rock(seed):    # 석회암 바위(반지름 1쯤)
    R = random.Random(seed); b = B(); n, m = 10, 6; K = [[1+R.uniform(-.24, .24) for _ in range(n)] for _ in range(m+1)]
    def P(i, j): th = j/m*math.pi*.62; a = i/n*6.28319; k = K[j][i % n]; return Vector((math.cos(a)*math.sin(th)*k*1.15, (math.cos(th)-.35)*k*.9, math.sin(a)*math.sin(th)*k))
    for j in range(m):
        for i in range(n): c = (P(i, j)+P(i+1, j+1))/2; b.face([P(i, j+1), P(i+1, j+1), P(i+1, j), P(i, j)], 'rock', c+Vector((0, .3, 0)), uv=((i/n, (j+1)/m), ((i+1)/n, (j+1)/m), ((i+1)/n, j/m), (i/n, j/m)))
    return b
if __name__ == '__main__':
    start(); S = [sun(34, 50)]
    emit('parth', temple(1), S, 10.); emit('parth_lo', temple(0), S, 10.); emit('drum', drum_only(1), S, 3.); emit('drum_lo', drum_only(0), S, 3.); emit('mblock', block(), S, 3.); emit('rock0', rock(2), S, 3.); emit('rock1', rock(7), S, 3.)
    save(out+'/gr_raw.glb')
