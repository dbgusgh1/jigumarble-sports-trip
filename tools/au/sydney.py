# 호주 시드니: 오페라하우스(한 공에서 잘라 낸 조개껍데기 지붕, 유리 벽, 계단 받침)와 하버 브리지를 블렌더로 지어 GLB로 내보냅니다: python3 sydney.py <저장할 폴더>
# 지붕은 모두 반지름이 같은 공(R)의 조각입니다. 좌우 두 쪽이 용마루에서 만나 닫히고, 입구는 유리 벽으로 막고, 입구 테두리에는 두께를 줍니다(안이 비어 검게 보이지 않게).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector; R = 34.; TILT = .3; Y0 = 5.4
def reg_a(): atlas(dict(tile=(2,2,252,252), rib=(258,2,252,252), glass=(514,2,252,252), granite=(770,2,252,252), stair=(2,258,252,252), pylon=(258,258,252,252), deck=(514,258,252,124), dark=(518,390,116,116), steel=(646,390,116,116), plaza=(770,258,252,252)))
def reg_i(): atlas(dict(truss=(2,2,252,252), plate=(266,14,236,236), lat=(2,258,252,252)))
def shell(b, x0, zm, H, face, hq):   # 조개껍데기 지붕 하나: x0 = 가운데 줄, zm = 입구 아래쪽 자리, H = 높이, face = 입구가 보는 쪽(+1이면 +z)
    W = .42*H+1; best = None
    for k in range(1, 340):   # 높이와 너비에 맞는 공의 중심 찾기
        dx = k*.1; cy = H-math.sqrt(max(0, R*R-dx*dx)); 
        if abs(cy) >= R: continue
        e = abs(math.sqrt(R*R-cy*cy)-dx-W)
        if best is None or e < best[0]: best = (e, dx, cy)
    _, dx, cy = best; cT, sT, tT = math.cos(TILT), math.sin(TILT), math.tan(TILT); NS, NA = (12, 8) if hq else (6, 4); th = .7
    W2 = lambda p: V((x0+p[0], Y0+p[1]*cT-p[2]*sT, zm+face*(p[2]*cT+p[1]*sT))); N2 = lambda n: V((n[0], n[1]*cT-n[2]*sT, face*(n[2]*cT+n[1]*sT)))
    ok = lambda z: R*R-z*z > dx*dx and cy+math.sqrt(R*R-z*z-dx*dx) > z*tT
    zb = 0.
    while ok(zb-.1): zb -= .1
    def arc(m, z, rad=R, off=0.):   # 한 단면의 점들(용마루 -> 바닥)과 법선
        r = math.sqrt(max(1e-6, R*R-z*z)); a0 = math.acos(min(1, dx/r)); a1 = math.asin(max(-1, min(1, (z*tT-cy)/r))); a1 = min(a1, a0); L = []
        for j in range(NA+1): a = a0+(a1-a0)*j/NA; n = V((m*r*math.cos(a), r*math.sin(a), z))/R; p = V((m*(r*math.cos(a)-dx), cy+r*math.sin(a), z))-n*off; L.append((p, n))
        return L
    for m in (-1, 1):
        A = [arc(m, zb+(0-zb)*(i/NS)**.8) for i in range(NS+1)]
        for i in range(NS):
            for j in range(NA):
                Q = [A[i][j], A[i+1][j], A[i+1][j+1], A[i][j+1]]; b.face([W2(q[0]) for q in Q], 'tile', tuple(N2(sum((q[1] for q in Q), V())/4)), [N2(q[1]) for q in Q])
        I = [arc(m, zb+(0-zb)*(i/NS)**.8, R, th) for i in range(NS+1)]   # 입구 쪽 안면과 테두리 두께
        for i in range(NS-(3 if hq else 2), NS):
            for j in range(NA): Q = [I[i][j], I[i+1][j], I[i+1][j+1], I[i][j+1]]; b.face([W2(q[0]) for q in Q], 'rib', tuple(N2(-sum((q[1] for q in Q), V())/4)), [N2(-q[1]) for q in Q])
        for j in range(NA): b.face([W2(A[NS][j][0]), W2(A[NS][j+1][0]), W2(I[NS][j+1][0]), W2(I[NS][j][0])], 'rib', tuple(N2(V((0, 0, 1)))), uv=((0, .1), (1, .1), (1, 0), (0, 0)))
        zg = -1.3; G = arc(m, zg, R, th)                                   # 유리 벽
        for j in range(NA):
            (p0, _), (p1, _) = G[j], G[j+1]; uu = lambda p: (min(1, max(0, .5+p[0]/(2*W+2))), min(1, max(0, 1-(p[1]-zg*tT)/(H+1))))
            Q = [V((0, p0[1], zg)), p0, p1, V((0, p1[1], zg))]; b.face([W2(q) for q in Q], 'glass', tuple(N2(V((0, 0, 1)))), uv=[uu(q) for q in Q])
def opera(hq):
    b = B()
    for (x, k) in ((-12, 1), (12, .86)):
        for (z, s, f) in ((22, 1.25, 1), (8, 1.55, 1), (-6, 1.2, 1), (-22, 1.05, -1)): shell(b, x, z+f*9*s*k, 15.5*s*k, f, hq)
    shell(b, -26, 28+5.4, 9.3, 1, hq); shell(b, -26, 20-4.5, 7.75, -1, hq)
    # 받침: 분홍빛 화강암 두 단, 넓은 계단
    def slab(x0, x1, z0, z1, y0, y1, top):
        for (p, q, hint) in (((x0, z1), (x1, z1), (0, 0, 1)), ((x1, z0), (x0, z0), (0, 0, -1)), ((x1, z1), (x1, z0), (1, 0, 0)), ((x0, z0), (x0, z1), (-1, 0, 0))): L = math.hypot(q[0]-p[0], q[1]-p[1]); tiled(b, (p[0], y0, p[1]), (q[0]-p[0], 0, q[1]-p[1]), (0, y1-y0, 0), max(1, round(L/10)), 1, 'granite', hint)
        tiled(b, (x0, y1, z1), (x1-x0, 0, 0), (0, 0, z0-z1), max(1, round((x1-x0)/10)), max(1, round((z1-z0)/10)), top, (0, 1, 0))
    slab(-31, 31, -42, 42, -2.5, 4.5, 'plaza'); slab(-25, 25, -31, 39, 4.5, Y0, 'plaza')
    tiled(b, (-24, -1.2, -54), (48, 0, 0), (0, 5.7, 12), 6, 3, 'stair', (0, .7, -1))
    for sx in (-1, 1): b.face([(sx*24, -1.2, -54), (sx*24, -1.2, -42), (sx*24, 4.5, -42), (sx*24, 4.5, -42)], 'granite', (sx, 0, 0), uv=((0, 1), (1, 1), (1, 0), (1, 0)))
    return b
X = lambda q: (q-.5)*190; YH = lambda q: 58*(1-(2*q-1)**2)+4; YL = lambda q: 48*(1-(2*q-1)**2)
def bridge(hq):   # 하버 브리지의 돌 탑 넷과 상판
    b = B()
    for sx in (-1, 1):
        for z in (-11, 11): b.box((sx*100, -11, z), (12, 58, 7), 'pylon', 'pylon', ny=3, bottom=False); b.box((sx*100, 47, z), (13.4, 2.4, 8.4), 'pylon', bottom=False)
    for sz in (-1, 1): tiled(b, (-160, 18.6, sz*11), (320, 0, 0), (0, 3, 0), 20, 1, 'deck', (0, 0, sz))
    tiled(b, (-160, 21.6, 11), (320, 0, 0), (0, 0, -22), 20, 1, 'dark', (0, 1, 0)); tiled(b, (-160, 18.6, 11), (320, 0, 0), (0, 0, -22), 20, 1, 'steel', (0, -1, 0))
    return b
def tower(kind, hq):   # 다리 너머 도심의 유리 건물 두 가지(여러 번 놓습니다)
    b = B(); w, h, d = dict(A=(20, 80, 20), B=(28, 50, 18))[kind]
    for (p, q, hint, L) in (((-w/2, d/2), (w/2, d/2), (0, 0, 1), w), ((w/2, -d/2), (-w/2, -d/2), (0, 0, -1), w), ((w/2, d/2), (w/2, -d/2), (1, 0, 0), d), ((-w/2, -d/2), (-w/2, d/2), (-1, 0, 0), d)): tiled(b, (p[0], 0, p[1]), (q[0]-p[0], 0, q[1]-p[1]), (0, h, 0), max(1, round(L/14)), round(h/10), 'glass', hint)
    b.face([(-w/2, h, d/2), (w/2, h, d/2), (w/2, h, -d/2), (-w/2, h, -d/2)], 'steel', (0, 1, 0)); b.box((0, h, 0), (w*.5, 4, d*.5), 'steel', bottom=False)
    return b
def truss(hq):   # 아치 철골: 위아래 굵은 줄 사이를 X 버팀 그림으로 채웁니다
    b = B(); n = 28 if hq else 14
    for i in range(n):
        a, c = i/n, (i+1)/n
        for sz in (-8, 8):
            for hint in ((0, 0, 1), (0, 0, -1)): b.face([(X(a), YL(a)-.6, sz), (X(c), YL(c)-.6, sz), (X(c), YH(c)+.6, sz), (X(a), YH(a)+.6, sz)], 'truss', hint)
            if YL(a) > 23 and i % (2 if hq else 1) == 0:
                for hint in ((0, 0, 1), (0, 0, -1)): b.face([(X(a)-.5, 21, sz), (X(a)+.5, 21, sz), (X(a)+.5, YL(a), sz), (X(a)-.5, YL(a), sz)], 'plate', hint)
        for hint in ((0, 1, 0), (0, -1, 0)): b.face([(X(a), YH(a), 8), (X(c), YH(c), 8), (X(c), YH(c), -8), (X(a), YH(a), -8)], 'lat', hint)
    return b
if __name__ == '__main__':
    start(); random.seed(61); S = sun(44, 48); reg_a()
    emit('opera', opera(1), [rotY(S, -.55)], 8., lift=.3); emit('opera_lo', opera(0), [rotY(S, -.55)], 8., lift=.3); emit('bridge', bridge(1), [rotY(S, .35)], 8., lift=.3); emit('bridge_lo', bridge(0), [rotY(S, .35)], 8., lift=.3); emit('twA', tower('A', 1), [S], 8., lift=.35); emit('twB', tower('B', 1), [S], 8., lift=.35); save(out+'/au_raw.glb')
    start(); reg_i(); emit('truss', truss(1), [S], flat=(.9, 1)); emit('truss_lo', truss(0), [S], flat=(.9, 1)); save(out+'/au2_raw.glb')
