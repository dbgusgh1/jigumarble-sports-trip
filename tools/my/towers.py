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
def bldg(kind, hq):   # 둘레 고층 건물 네 가지(한 번 만들어 여러 번 놓습니다)
    b = B(); w, h, d, reg, th = dict(A=(24, 84, 24, 'glassA', 28), B=(30, 56, 16, 'concB', 28), C=(36, 42, 20, 'officeC', 21), D=(16, 112, 16, 'glassD', 28))[kind]; nv = round(h/th)
    for (p, q, hint, L) in (((-w/2, d/2), (w/2, d/2), (0, 0, 1), w), ((w/2, -d/2), (-w/2, -d/2), (0, 0, -1), w), ((w/2, d/2), (w/2, -d/2), (1, 0, 0), d), ((-w/2, -d/2), (-w/2, d/2), (-1, 0, 0), d)):
        tiled(b, (p[0], 0, p[1]), (q[0]-p[0], 0, q[1]-p[1]), (0, h, 0), max(1, round(L/(24 if kind != 'D' else 16))), nv, reg, hint)
    b.face([(-w/2, h, d/2), (w/2, h, d/2), (w/2, h, -d/2), (-w/2, h, -d/2)], 'roof', (0, 1, 0))
    if kind == 'A': b.box((0, h, 0), (w*.7, 5, d*.7), 'steel', 'roof', bottom=False); b.box((0, h+5, 0), (1, 14, 1), 'steel', bottom=False) if hq else None
    if kind == 'B': b.box((-6, h, 0), (6, 3.5, 6), 'plaza', 'roof', bottom=False); b.box((7, h, 0), (5, 2.5, 5), 'plaza', 'roof', bottom=False) if hq else None
    if kind == 'C': b.box((0, h, 0), (w*.5, 3, d*.5), 'steel', 'roof', bottom=False)
    if kind == 'D': b.box((0, h, 0), (w*.72, 9, d*.72), 'glassD', 'roof', bottom=False, ny=1); b.box((0, h+9, 0), (w*.4, 7, d*.4), 'steel', 'roof', bottom=False)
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
