# 말레이시아 쌍둥이 빌딩(여덟 모 별 모양 평면, 층마다 은빛 띠, 위로 갈수록 좁아지는 단, 첨탑, 하늘다리)과 둘레 고층 건물 네 가지, 연못 둘레 돌을 블렌더로 지어 GLB로 내보냅니다: python3 towers.py <저장할 폴더>
# 앞면(+z)이 경기장 쪽입니다. 두 빌딩은 x = ±27에 섭니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector
atlas(dict(facade=(1,0,126,512), steel=(130,2,124,252), glassA=(258,2,252,252), concB=(514,2,252,252), officeC=(770,2,252,252), glassD=(130,258,124,252), roof=(258,258,124,124), dark=(388,260,120,120), curb=(514,258,252,124), deck=(258,386,252,124), plaza=(770,258,252,252)))
FH = 24.8   # 무늬 한 장(여덟 층)의 높이
def star(r, n):   # 여덟 모 별: 뾰족한 모서리 여덟 개와 그 사이의 둥근 볼록
    P = []
    for k in range(n):
        a = k*2*math.pi/n; kk = (k*32//n) % 4; q = r*(1.0 if kk == 0 else .93 if kk == 2 else .85); P.append((math.sin(a)*q, math.cos(a)*q))
    return P
def skin(b, P, y0, y1, reg, th=FH, cx=0, cz=0):   # 평면 둘레를 따라 벽을 세움(높이는 무늬 한 장씩 끊고, 남는 높이는 무늬를 잘라 씀)
    n = len(P); y = y0
    while y < y1-.01:
        h = min(th, y1-y); f = h/th
        for i in range(n): (x0, z0), (x1, z1) = P[i], P[(i+1) % n]; b.face([(cx+x0, y, cz+z0), (cx+x1, y, cz+z1), (cx+x1, y+h, cz+z1), (cx+x0, y+h, cz+z0)], reg, ((x0+x1), 0, (z0+z1)), uv=((0, 1), (1, 1), (1, 1-f), (0, 1-f)))
        y += h
def lid(b, P0, P1, y, reg, cx=0, cz=0):
    n = len(P0)
    for i in range(n): b.face([(cx+P0[i][0], y, cz+P0[i][1]), (cx+P0[(i+1) % n][0], y, cz+P0[(i+1) % n][1]), (cx+P1[(i+1) % n][0], y, cz+P1[(i+1) % n][1]), (cx+P1[i][0], y, cz+P1[i][1])], reg, (0, 1, 0))
def beam(b, p, q, w, reg='steel'):   # 두 점을 잇는 네모 들보
    p, q = V(p), V(q); d = (q-p).normalized(); s = d.cross(V((0, 0, 1))).normalized()*w/2; t = V((0, 0, w/2))
    for o, hint in ((s, s), (-s, -s), (t, t), (-t, -t)):
        e = t if abs(o.z) < 1e-6 else s; b.face([p+o-e, p+o+e, q+o+e, q+o-e], reg, tuple(hint))
TIER = [(15, 78), (13.6, 34), (11.6, 18), (9.2, 12), (6.4, 9), (3.8, 7)]
def tower(b, cx, s, hq):
    n = 32 if hq else 16; y = 0
    for i, (r, h) in enumerate(TIER):
        P = star(r, n); skin(b, P, y, y+h, 'facade', FH, cx, -0.); y += h; nxt = star(TIER[i+1][0] if i < 5 else 1.4, n); lid(b, P, nxt, y, 'steel', cx)
        if hq: skin(b, star(r*1.03, n), y-1.2, y, 'steel', 8, cx); lid(b, star(r*1.03, n), P, y, 'steel', cx)   # 단마다 두른 은빛 테
    round_(b, cx, 0, 1.5, y, y+9, 'steel', 8, 1); m = 8 if hq else 5   # 첨탑: 기둥, 고리 달린 공, 긴 바늘
    for k in range(m): a0, a1 = -math.pi/2+k*math.pi/m, -math.pi/2+(k+1)*math.pi/m; round_(b, cx, 0, max(.05, 2.4*math.cos(a0)), y+10+2.4*math.sin(a0), y+10+2.4*math.sin(a1), 'steel', 10 if hq else 6, 1, max(.05, 2.4*math.cos(a1)))
    round_(b, cx, 0, 1.0, y+12, y+40, 'steel', 6, 3, .06)
    ax, az = cx-s*4, 14; round_(b, ax, az, 7.4, 0, 92, 'facade', 16 if hq else 8, 4)   # 옆에 붙은 둥근 작은 탑
    for k in range(16 if hq else 8): a0, a1 = k*2*math.pi/(16 if hq else 8), (k+1)*2*math.pi/(16 if hq else 8); b.face([(ax, 92, az), (ax+math.sin(a0)*7.4, 92, az+math.cos(a0)*7.4), (ax+math.sin(a1)*7.4, 92, az+math.cos(a1)*7.4), (ax+math.sin(a1)*7.4, 92, az+math.cos(a1)*7.4)], 'steel', (0, 1, 0))
def twin(hq):
    b = B()
    for s in (-1, 1): tower(b, s*27, s, hq)
    # 하늘다리: 두 층짜리 다리와 가운데를 받치는 다리 기둥
    for sz in (-1, 1): tiled(b, (-14, 66, sz*2.4), (28, 0, 0), (0, 6.4, 0), 2, 1, 'deck', (0, 0, sz))
    tiled(b, (-14, 72.4, 2.4), (28, 0, 0), (0, 0, -4.8), 4, 1, 'steel', (0, 1, 0)); tiled(b, (-14, 66, 2.4), (28, 0, 0), (0, 0, -4.8), 4, 1, 'steel', (0, -1, 0))
    for s in (-1, 1): beam(b, (s*13.2, 40, 0), (s*1.2, 66, 0), 1.3); round_(b, s*13.2, 0, 1.3, 38.5, 41.5, 'steel', 6, 1)
    # 아래 받침 건물(낮은 단)
    tiled(b, (-52, 0, 26), (104, 0, 0), (0, 10, 0), 8, 1, 'deck', (0, 0, 1)); tiled(b, (-52, 10, 26), (104, 0, 0), (0, 0, -40), 8, 4, 'plaza', (0, 1, 0))
    for sx in (-1, 1): tiled(b, (sx*52, 0, 26), (0, 0, -40), (0, 10, 0), 3, 1, 'deck', (sx, 0, 0))
    return b
def shaft(b, w, d, y0, h, reg, tw, th, cx=0, cz=0):   # 네모 몸통(무늬를 되풀이해 붙인 벽 넷과 지붕)
    nv = max(1, round(h/th))
    for (p, q, hint, L) in (((-w/2, d/2), (w/2, d/2), (0, 0, 1), w), ((w/2, -d/2), (-w/2, -d/2), (0, 0, -1), w), ((w/2, d/2), (w/2, -d/2), (1, 0, 0), d), ((-w/2, -d/2), (-w/2, d/2), (-1, 0, 0), d)):
        tiled(b, (cx+p[0], y0, cz+p[1]), (q[0]-p[0], 0, q[1]-p[1]), (0, h, 0), max(1, round(L/tw)), nv, reg, hint)
    b.face([(cx-w/2, y0+h, cz+d/2), (cx+w/2, y0+h, cz+d/2), (cx+w/2, y0+h, cz-d/2), (cx-w/2, y0+h, cz-d/2)], 'roof', (0, 1, 0))
def band(b, w, d, y, t, o, reg, cx=0, cz=0):   # 벽 밖으로 나온 얇은 띠(처마, 차양)
    b.box((cx, y, cz), (w+2*o, t, d+2*o), reg, reg)
def bldg(kind, hq):   # 둘레 고층 건물 네 가지(한 번 만들어 여러 번 놓습니다). 층단, 세로 기둥, 발코니, 차양을 진짜 모양으로 만듭니다
    b = B()
    if kind == 'A':    # 푸른 유리 건물: 낮은 받침, 두 번 좁아지는 몸, 은빛 세로 기둥
        shaft(b, 32, 32, 0, 9, 'officeC', 32, 21); band(b, 32, 32, 8.4, .9, .6, 'plaza'); shaft(b, 24, 24, 9, 47, 'glassA', 24, 28); shaft(b, 19, 19, 56, 20, 'glassA', 19, 28); shaft(b, 13, 13, 76, 9, 'steel', 13, 9)
        band(b, 24, 24, 55.4, 1, .5, 'steel'); band(b, 19, 19, 75.4, 1, .5, 'steel')
        if hq:
            for sx in (-1, 1):
                for sz in (-1, 1): b.box((sx*12, 9, sz*12), (1.5, 47, 1.5), 'steel', bottom=False); b.box((sx*9.5, 56, sz*9.5), (1.2, 20, 1.2), 'steel', bottom=False)
            for k in (-1, 0, 1):
                for sz in (-1, 1): b.box((k*6, 9, sz*12.2), (.6, 47, .7), 'steel', bottom=False)
                b.box((12.2, 9, k*6), (.7, 47, .6), 'steel', bottom=False); b.box((-12.2, 9, k*6), (.7, 47, .6), 'steel', bottom=False)
            for y in (23, 37): band(b, 24, 24, y, .7, .35, 'steel')
            b.box((0, 85, 0), (.8, 13, .8), 'steel', bottom=False)
    if kind == 'B':    # 아파트: 가운데가 튀어나온 두 겹 몸에 층마다 발코니
        shaft(b, 30, 13, 0, 56, 'concB', 30, 28); shaft(b, 13, 18, 0, 60, 'concB', 26, 30)
        for x in (-10.8, 10.8):
            for sz in (-1, 1):
                if hq:
                    for f in range(1, 16): b.box((x, f*3.5-.2, sz*7.2), (6.6, 1.15, 1.5), 'plaza', 'plaza')
                else: b.box((x, 3, sz*6.9), (6.6, 52, .9), 'concB', bottom=False)
        band(b, 30, 13, 55.8, .8, .5, 'plaza'); band(b, 13, 18, 59.8, .8, .5, 'plaza'); b.box((0, 60.6, 0), (6, 3.5, 6), 'plaza', 'roof', bottom=False)
        if hq: b.box((-11, 56.6, 0), (4, 2.5, 4), 'plaza', 'roof', bottom=False); b.box((11, 56.6, 0), (4, 2.5, 4), 'plaza', 'roof', bottom=False)
    if kind == 'C':    # 흰 사무실: 둥근 모서리 쪽 몸과 층마다 나온 차양
        shaft(b, 26, 20, 0, 42, 'officeC', 26, 21, 5); round_(b, -8, 0, 10, 0, 42, 'officeC', 16 if hq else 8, 2)
        n = 16 if hq else 8
        for k in range(n): a0, a1 = k*2*math.pi/n, (k+1)*2*math.pi/n; b.face([(-8, 42, 0), (-8+math.sin(a0)*10, 42, math.cos(a0)*10), (-8+math.sin(a1)*10, 42, math.cos(a1)*10), (-8+math.sin(a1)*10, 42, math.cos(a1)*10)], 'roof', (0, 1, 0))
        for f in (range(1, 13) if hq else (6, 12)):
            y = f*3.5-.4; band(b, 26, 20, y, .45, .8, 'plaza', 5)
            if hq: round_(b, -8, 0, 10.9, y, y+.45, 'plaza', n, 1); [b.face([(-8+math.sin(a)*10, yy, math.cos(a)*10), (-8+math.sin(a)*10.9, yy, math.cos(a)*10.9), (-8+math.sin(c)*10.9, yy, math.cos(c)*10.9), (-8+math.sin(c)*10, yy, math.cos(c)*10)], 'plaza', (0, u, 0)) for k in range(n) for a, c in ((k*2*math.pi/n, (k+1)*2*math.pi/n),) for yy, u in ((y+.45, 1), (y, -1))]
        b.box((6, 42, 0), (12, 3, 9), 'steel', 'roof', bottom=False)
    if kind == 'D':    # 구릿빛 유리 탑: 여덟 모 몸, 두 번 좁아지는 꼭대기, 뾰족한 안테나
        shaft(b, 24, 24, 0, 8, 'officeC', 24, 21); band(b, 24, 24, 7.5, .8, .5, 'plaza'); R8 = math.pi/8
        for (r, y0, y1, nv) in ((8.4, 8, 92, 3), (6.6, 92, 108, 1), (4.4, 108, 118, 1)):
            for s in range(8):
                a0, a1 = R8+s*math.pi/4, R8+(s+1)*math.pi/4; e = r/math.cos(R8); P = lambda a: (math.sin(a)*e, math.cos(a)*e); (x0, z0), (x1, z1) = P(a0), P(a1)
                tiled(b, (x0, y0, z0), (x1-x0, 0, z1-z0), (0, y1-y0, 0), 1, nv, 'glassD' if r > 5 else 'steel', (x0+x1, 0, z0+z1)); b.face([(0, y1, 0), (x0, y1, z0), (x1, y1, z1), (x1, y1, z1)], 'roof', (0, 1, 0))
                if hq and r > 5: b.box((x0, y0, z0), (.8, y1-y0+1, .8), 'steel', 'steel', bottom=False)
        round_(b, 0, 0, .7, 118, 136, 'steel', 5, 1, .08)
    return b
def pond(hq):   # 분수 연못 둘레 돌(안쪽 70 x 34)과 가운데 분수대. 물은 게임이 그립니다
    b = B()
    for (x, z, w, d) in ((0, 17.6, 73.6, 1.2), (0, -17.6, 73.6, 1.2), (-36.2, 0, 1.2, 34), (36.2, 0, 1.2, 34)): b.box((x, 0, z), (w, .5, d), 'curb', 'curb', nx=max(1, round(max(w, d)/9)))
    for x in (-20, 0, 20): round_(b, x, 0, 2.2, 0, .55, 'curb', 12 if hq else 6, 1); round_(b, x, 0, 1.2, .55, .9, 'curb', 12 if hq else 6, 1, .9)
    return b
if __name__ == '__main__':
    start(); random.seed(60); S = [sun(17, 62)]
    emit('twin', twin(1), S, 12., lift=.3); emit('twin_lo', twin(0), S, 12., lift=.3)
    for k in 'ABCD': emit('b'+k, bldg(k, 1), S, 10., lift=.35); emit('b'+k+'_lo', bldg(k, 0), S, 10., lift=.35)
    emit('pond', pond(1), S, 2., lift=.4); emit('pond_lo', pond(0), S, 2., lift=.4)
    save(out+'/my_raw.glb')
