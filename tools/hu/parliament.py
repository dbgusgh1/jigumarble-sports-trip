# 헝가리 국회의사당(가운데 돔, 고딕 첨탑, 뾰족아치 창, 좌우 대칭)과 세체니 다리, 강변 축대를 블렌더로 지어 GLB로 내보냅니다: python3 parliament.py <저장할 폴더>
# 앞면(+z)이 도나우강과 경기장 쪽입니다. 밤 장면이라 꼭짓점 색의 파랑 칸에 '금빛 조명 밝기'(아래가 밝고 위로 갈수록 어두움)를 넣습니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector
atlas(dict(bay=(2,2,252,508), tower=(258,2,124,508), stone=(388,4,120,248), roof=(390,262,116,246), dome=(512,0,256,256), spire=(516,260,120,248), para=(642,258,124,124), dark=(644,390,56,116), gold=(708,390,56,116), quay=(772,4,248,248), pier=(772,270,248,238)))
def spire(b, x, z, y, h, r, hq, n=4):   # 가는 돌 첨탑: 네모 기둥 + 뾰족 지붕 + 금빛 끝
    prism(b, x, z, r, y, y+h*.42, 'tower' if r > 1.6 else 'stone', 1, 1, sides=n); prism(b, x, z, r*1.3, y+h*.42, y+h*.46, 'para', 1, 1, sides=n); prism(b, x, z, r*1.15, y+h*.46, y+h, 'spire', 1, 2, .05, sides=n)
    if hq: prism(b, x, z, .12, y+h, y+h+r*1.4, 'gold', 1, 1, .03)
def hip(b, x0, x1, z0, z1, y, h, inset=None):   # 가파른 우진각 지붕
    ins = inset if inset is not None else (z1-z0)*.36; zm0, zm1 = z0+ins, z1-ins; xa, xb = x0+ins, x1-ins
    if xb < xa: xa = xb = (x0+x1)/2
    n = max(1, round((x1-x0)/8))
    for i in range(n):
        f0, f1 = i/n, (i+1)/n; L = lambda f, t: V((x0+(x1-x0)*f, y, z1)).lerp(V((xa+(xb-xa)*f, y+h, zm1)), t); Bk = lambda f, t: V((x0+(x1-x0)*f, y, z0)).lerp(V((xa+(xb-xa)*f, y+h, zm0)), t)
        for j in range(2): b.face([L(f0, j/2), L(f1, j/2), L(f1, (j+1)/2), L(f0, (j+1)/2)], 'roof', (0, .6, 1)); b.face([Bk(f0, j/2), Bk(f1, j/2), Bk(f1, (j+1)/2), Bk(f0, (j+1)/2)], 'roof', (0, .6, -1))
    b.face([(x0, y, z0), (x0, y, z1), (xa, y+h, zm1), (xa, y+h, zm0)], 'roof', (-1, .6, 0)); b.face([(x1, y, z1), (x1, y, z0), (xb, y+h, zm0), (xb, y+h, zm1)], 'roof', (1, .6, 0)); b.face([(xa, y+h, zm1), (xb, y+h, zm1), (xb, y+h, zm0), (xa, y+h, zm0)], 'gold', (0, 1, 0))
def walls(b, x0, x1, z0, z1, h, bw, hq, y=0, reg='bay', para=True):   # 창이 난 네 벽 + 난간 띠
    for (p, q, hint) in (((x0, z1), (x1, z1), (0, 0, 1)), ((x1, z0), (x0, z0), (0, 0, -1)), ((x1, z1), (x1, z0), (1, 0, 0)), ((x0, z0), (x0, z1), (-1, 0, 0))):
        L = math.hypot(q[0]-p[0], q[1]-p[1]); n = max(1, round(L/bw)); tiled(b, (p[0], y, p[1]), (q[0]-p[0], 0, q[1]-p[1]), (0, h, 0), n, 2, reg, hint)
        if para: o = V(hint)*.3; tiled(b, V((p[0], y+h, p[1]))+o, (q[0]-p[0], 0, q[1]-p[1]), (0, 2.2, 0), n*2, 1, 'para', hint)
    b.face([(x0-.3, y+h, z1+.3), (x1+.3, y+h, z1+.3), (x1+.3, y+h, z0-.3), (x0-.3, y+h, z0-.3)], 'stone', (0, 1, 0))
def parliament(hq):
    b = B(); n8 = 8 if hq else 4
    for s in (-1, 1):
        X = lambda a, c: (min(s*a, s*c), max(s*a, s*c))
        x0, x1 = X(20, 104); walls(b, x0, x1, -15, 15, 22, 7, hq); hip(b, x0, x1, -13, 13, 22.5, 10)        # 긴 날개
        if hq:
            for i in range(13): spire(b, s*(23.5+i*7), 15.6, 20, 11, .55, 0)                                  # 칸마다 선 작은 첨탑
        for (a, c, zf, hh, rh) in ((40, 56, 19, 29, 15), (104, 122, 20, 27, 15)):                              # 가운데 건물과 끝 건물(앞으로 내밈)
            x0, x1 = X(a, c); walls(b, x0, x1, -zf+2, zf, hh, 8, hq); hip(b, x0, x1, -zf+4, zf-2, hh+.5, rh, (c-a)*.42)
            for xx in (a, c):
                for zz in (-zf+2, zf): spire(b, s*xx, zz, hh-6, 27, 1.5, hq, n8)
        x0, x1 = X(13, 21); walls(b, x0, x1, 6, 22, 44, 8, hq, 0, 'tower', False)                              # 돔 옆의 큰 탑 둘
        prism(b, s*17, 14, 4.6, 44, 46.5, 'para', 2, 1); spire(b, s*17, 14, 46.5, 30, 3.4, hq, n8)
        for zz in (7.5, 20.5): spire(b, s*13.5, zz, 38, 16, .9, hq); spire(b, s*20.5, zz, 38, 16, .9, hq)
    walls(b, -20, 20, -22, 22, 32, 8, hq); walls(b, -13, 13, 22, 28, 24, 8.6, hq); hip(b, -13, 13, 22, 28.3, 24.5, 6, 2.9)   # 가운데 덩어리와 강 쪽 현관
    # 돔: 열여섯 모 받침, 갈빗대가 있는 붉은 돔, 꼭대기 첨탑
    N = 16; cz = 0; round_(b, 0, cz, 15, 32, 47, lambda s: 'tower', N, 1, rot=math.pi/N); round_(b, 0, cz, 15.6, 47, 49, 'para', N, 1, rot=math.pi/N)
    prof = [(15, 49), (14.6, 53), (13.2, 57.5), (10.8, 61.5), (7.6, 64.6), (4, 66.6), (2.2, 67.4)] if hq else [(15, 49), (13.2, 57.5), (7.6, 64.6), (2.2, 67.4)]
    for k in range(len(prof)-1):
        (r0, y0), (r1, y1) = prof[k], prof[k+1]; v0, v1 = 1-k/(len(prof)-1), 1-(k+1)/(len(prof)-1)
        for i in range(N):
            a0, a1 = math.pi/N+i*2*math.pi/N, math.pi/N+(i+1)*2*math.pi/N; P = lambda a, r, y: V((math.sin(a)*r, y, cz+math.cos(a)*r)); nr = lambda a: V((math.sin(a)*(y1-y0), r0-r1, math.cos(a)*(y1-y0)))
            b.quad([P(a0, r0, y0), P(a1, r0, y0), P(a1, r1, y1), P(a0, r1, y1)], 'dome', [nr(a0), nr(a1), nr(a1), nr(a0)], ((0, v0), (1, v0), (1, v1), (0, v1)))
    round_(b, 0, cz, 2.4, 67.4, 72, 'stone', 8, 1); round_(b, 0, cz, 2.9, 72, 73, 'para', 8, 1); round_(b, 0, cz, 2.6, 73, 94, 'spire', 8, 3, .06); prism(b, 0, cz, .15, 94, 97, 'gold', 1, 1, .03)
    for i in range(N):   # 돔을 둘러싼 첨탑 고리
        a = i*2*math.pi/N; spire(b, math.sin(a)*16.2, cz+math.cos(a)*16.2, 40, 19, .8, 0)
    # 강가 축대와 계단
    tiled(b, (-128, -4, 36), (256, 0, 0), (0, 4.6, 0), 32, 1, 'quay', (0, 0, 1)); tiled(b, (-128, .6, 36), (256, 0, 0), (0, 0, -60), 16, 4, 'stone', (0, 1, 0)); tiled(b, (-128, .6, 36), (256, 0, 0), (0, 1.1, 0), 64, 1, 'para', (0, 0, 1))
    for sx in (-1, 1): tiled(b, (sx*128, -4, 36), (0, 0, -60), (0, 4.6, 0), 8, 1, 'quay', (sx, 0, 0))
    return b
def bridge(hq):   # 세체니 다리: 돌 탑 둘(둥근 아치 문), 쇠사슬, 상판. x 방향으로 놓임(길이 210, 너비 14)
    b = B(); top = 7.8
    for s in (-1, 1):
        x = s*50
        for sz in (-1, 1): tiled(b, (x-4.5, -4, sz*7.5), (9, 0, 0), (0, 46, 0), 1, 4, 'pier', (0, 0, sz))
        for sx in (-1, 1):
            for z0, z1 in ((-7.5, -3.4), (3.4, 7.5)): tiled(b, (x+sx*4.5, -4, z0), (0, 0, z1-z0), (0, 46, 0), 1, 4, 'pier', (sx, 0, 0))
            tiled(b, (x+sx*4.5, 19, -3.4), (0, 0, 6.8), (0, 23, 0), 1, 2, 'pier', (sx, 0, 0)); tiled(b, (x+sx*4.5, -4, -3.4), (0, 0, 6.8), (0, 11.5, 0), 1, 1, 'pier', (sx, 0, 0))
            K = 6 if hq else 3   # 차가 지나는 둥근 아치 문
            for k in range(K): a0, a1 = k/K*math.pi, (k+1)/K*math.pi; b.face([(x+sx*4.5, 15.6+3.4*math.sin(a0), -3.4*math.cos(a0)), (x+sx*4.5, 15.6+3.4*math.sin(a1), -3.4*math.cos(a1)), (x+sx*4.5, 19, -3.4*math.cos(a1)), (x+sx*4.5, 19, -3.4*math.cos(a0))], 'pier', (sx, 0, 0), uv=((.2, .5), (.3, .5), (.3, .4), (.2, .4)))
            b.face([(x+sx*4.4, 7.8, -3.4), (x+sx*4.4, 7.8, 3.4), (x+sx*4.4, 19, 3.4), (x+sx*4.4, 19, -3.4)], 'dark', (sx, 0, 0)) if sx*s > 0 else None
        prism(b, x, 0, 5.2, 42, 44.5, 'para', 2, 1); b.face([(x-5.2, 44.5, 5.2), (x+5.2, 44.5, 5.2), (x+5.2, 44.5, -5.2), (x-5.2, 44.5, -5.2)], 'stone', (0, 1, 0)); b.face([(x-5.2, 42, 5.2), (x+5.2, 42, 5.2), (x+5.2, 42, -5.2), (x-5.2, 42, -5.2)], 'stone', (0, -1, 0))
    for sz in (-1, 1):   # 상판 옆면과 쇠사슬(굵게 만들어 멀리서 깜박이지 않게)
        tiled(b, (-105, top-1.6, sz*7), (210, 0, 0), (0, 2.6, 0), 30, 1, 'para', (0, 0, sz))
        def chain(xa, xb, ya, yb, sag, n):
            for i in range(n):
                f0, f1 = i/n, (i+1)/n; Y = lambda f: ya+(yb-ya)*f-sag*4*f*(1-f); p0, p1 = V((xa+(xb-xa)*f0, Y(f0), sz*6.6)), V((xa+(xb-xa)*f1, Y(f1), sz*6.6))
                for off, hint in ((V((0, 0, sz*.3)), (0, 0, sz)), (V((0, 0, -sz*.3)), (0, 0, -sz))): b.face([p0+off+V((0, -.45, 0)), p1+off+V((0, -.45, 0)), p1+off+V((0, .45, 0)), p0+off+V((0, .45, 0))], 'dark', hint, uv=((.3, .6), (.6, .6), (.6, .3), (.3, .3)))
                b.face([p0+V((0, .45, -.3)), p1+V((0, .45, -.3)), p1+V((0, .45, .3)), p0+V((0, .45, .3))], 'dark', (0, 1, 0), uv=((.3, .6), (.6, .6), (.6, .3), (.3, .3)))
        n = 14 if hq else 7; chain(-50, 50, 40, 40, 29, n); chain(-105, -50, top+1, 40, 5, n//2); chain(50, 105, 40, top+1, 5, n//2)
    tiled(b, (-105, top, 7), (210, 0, 0), (0, 0, -14), 15, 1, 'quay', (0, 1, 0)); tiled(b, (-105, top-1.6, 7), (210, 0, 0), (0, 0, -14), 15, 1, 'dark', (0, -1, 0))
    return b
def quay(hq):   # 경기장 쪽 강변 축대 한 토막(길이 20): 돌벽과 난간
    b = B(); tiled(b, (-10, -3.2, -1), (20, 0, 0), (0, 3.4, 0), 3, 1, 'quay', (0, 0, -1)); tiled(b, (-10, .2, -1), (20, 0, 0), (0, .9, 0), 6, 1, 'para', (0, 0, -1)); tiled(b, (10, .2, -.4), (-20, 0, 0), (0, .9, 0), 6, 1, 'para', (0, 0, 1)); b.face([(-10, 1.1, -1), (10, 1.1, -1), (10, 1.1, -.4), (-10, 1.1, -.4)], 'stone', (0, 1, 0), uv=((0, .1), (1, .1), (1, 0), (0, 0)))
    return b
def lightf(k=1., base=.3, fall=30.):   # 금빛 조명: 아래에서 위로 비추므로 아래가 밝고, 움푹한 곳(그늘)은 조금 어둡게
    return lambda p, n, ao: max(0, min(1, k*(base+(1-base)*math.exp(-max(0, p.y)/fall))*(.45+.55*ao)*(1 if n.y < .5 else .55)))
if __name__ == '__main__':
    start(); random.seed(36); S = sun(8, 165)   # 씨앗을 정해 두어 다시 만들어도 같은 파일이 나옵니다
    emit('parl', parliament(1), [S], 8., lift=.3, glow=lightf()); emit('parl_lo', parliament(0), [S], 8., lift=.3, glow=lightf())
    emit('chain', bridge(1), [rotY(S, -(math.pi/2+.1))], 8., lift=.3, glow=lightf(.8, .45, 40)); emit('chain_lo', bridge(0), [rotY(S, -(math.pi/2+.1))], 8., lift=.3, glow=lightf(.8, .45, 40)); emit('quay', quay(1), [S], 4., lift=.4, glow=lightf(.35, 1))
    save(out+'/hu_raw.glb')
