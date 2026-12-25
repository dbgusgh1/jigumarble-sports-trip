# 독일 노이슈반슈타인성(바위 언덕 위의 흰 성)과 알프스 통나무 오두막을 블렌더로 지어 GLB로 내보냅니다: python3 castle.py <저장할 폴더>
# 앞면(+z)이 경기장 쪽입니다. 서쪽(-x)에 큰 건물(팔라스), 가운데에 높은 탑, 동쪽(+x)에 붉은 벽돌 성문이 있습니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector
atlas(dict(stone=(2,2,252,252), palas=(258,2,252,508), wall2=(514,2,252,252), tower=(770,2,124,508), brick=(898,2,124,252), gate=(898,258,124,252), slate=(2,262,236,248), snow=(516,260,248,120), dark=(516,388,120,120), band=(642,386,124,124), rock=(4,516,504,248), log=(514,514,252,252), logwin=(770,514,252,252), snowroof=(4,772,504,248), base=(514,770,252,252), plank=(770,770,252,252)))
def roof(b, x0, x1, z0, z1, y, h, ov=.5, reg='slate', end='stone'):   # x 방향 용마루의 맞배지붕(길이가 z 쪽이면 z0, z1을 바꿔 쓰지 말고 roofz를 씁니다)
    zm = (z0+z1)/2; n = max(1, round((x1-x0)/7))
    tiled(b, (x0-ov, y-.3, z1+ov), (x1-x0+2*ov, 0, 0), (0, h+.3, zm-z1-ov), n, 2, reg, (0, .7, 1)); tiled(b, (x1+ov, y-.3, z0-ov), (-(x1-x0+2*ov), 0, 0), (0, h+.3, zm-z0+ov), n, 2, reg, (0, .7, -1))
    for xe, sx in ((x0, -1), (x1, 1)): b.face([(xe, y, z0), (xe, y, z1), (xe, y+h, zm), (xe, y+h, zm)], end, (sx, 0, 0), uv=((0, 1), (1, 1), (.5, 0), (.5, 0)))
def roofz(b, x0, x1, z0, z1, y, h, ov=.5, reg='slate', end='stone'):   # z 방향 용마루의 맞배지붕
    xm = (x0+x1)/2; n = max(1, round((z1-z0)/7))
    tiled(b, (x1+ov, y-.3, z1+ov), (0, 0, -(z1-z0+2*ov)), (xm-x1-ov, h+.3, 0), n, 2, reg, (1, .7, 0)); tiled(b, (x0-ov, y-.3, z0-ov), (0, 0, z1-z0+2*ov), (xm-x0+ov, h+.3, 0), n, 2, reg, (-1, .7, 0))
    for ze, sz in ((z0, -1), (z1, 1)): b.face([(x0, y, ze), (x1, y, ze), (xm, y+h, ze), (xm, y+h, ze)], end, (0, 0, sz), uv=((0, 1), (1, 1), (.5, 0), (.5, 0)))
def block(b, x0, x1, z0, z1, h, reg, tw, y=0, th=None, sides='stone'):   # 네 벽. 앞뒤(±z)는 창이 있는 무늬를 tw 너비로 되풀이
    n = max(1, round((x1-x0)/tw)); nv = max(1, round(h/(th or h)))
    tiled(b, (x0, y, z1), (x1-x0, 0, 0), (0, h, 0), n, nv, reg, (0, 0, 1)); tiled(b, (x1, y, z0), (x0-x1, 0, 0), (0, h, 0), n, nv, reg, (0, 0, -1))
    m = max(1, round((z1-z0)/tw)); r2 = reg if sides is None else sides
    tiled(b, (x1, y, z1), (0, 0, z0-z1), (0, h, 0), m, nv, r2, (1, 0, 0)); tiled(b, (x0, y, z0), (0, 0, z1-z0), (0, h, 0), m, nv, r2, (-1, 0, 0))
def turret(b, x, z, r, h, hq, cone=None, n=None, y=0, win=3):   # 둥근 탑: 몸통, 꼭대기의 아치 띠, 푸른 원뿔 지붕
    n = n or (12 if hq else 6); cone = cone or r*3.4; nv = max(1, round((h-y)/(r*5.2)))
    round_(b, x, z, r, y, h, lambda s: 'tower' if s % win == 0 else 'stone', n, nv)
    if hq: round_(b, x, z, r*1.22, h-r*1.5, h, 'band', n, 1); round_(b, x, z, r*1.22, h-r*1.5, h-r*1.5-.01, 'dark', n, 1, r)
    round_(b, x, z, r*1.3, h, h+cone, 'slate', n, 2, .05); round_(b, x, z, .08, h+cone, h+cone+1.6, 'dark', 4, 1, .02)
def dormer(b, x, z, y, sz):   # 지붕 창
    w = 1.5; b.face([(x-w/2, y, z+sz*.2), (x+w/2, y, z+sz*.2), (x+w/2, y+2, z+sz*.2), (x-w/2, y+2, z+sz*.2)], 'band', (0, 0, sz), uv=((0, .75), (.25, .75), (.25, .1), (0, .1)))
    for sx in (-1, 1): b.face([(x+sx*w/2, y, z+sz*.2), (x+sx*w/2, y+2, z+sz*.2), (x+sx*w/2, y+2, z-sz*1.6), (x+sx*w/2, y, z-sz*1.6)], 'stone', (sx, 0, 0), uv=((0, .2), (0, 0), (.2, 0), (.2, .2)))
    for sx in (-1, 1): b.face([(x+sx*(w/2+.2), y+1.9, z+sz*.4), (x, y+3, z+sz*.4), (x, y+3, z-sz*2.2), (x+sx*(w/2+.2), y+1.9, z-sz*2.2)], 'slate', (sx, 1, 0))
    b.face([(x-w/2, y+2, z+sz*.2), (x+w/2, y+2, z+sz*.2), (x, y+2.9, z+sz*.2), (x, y+2.9, z+sz*.2)], 'stone', (0, 0, sz), uv=((0, .2), (.2, .2), (.1, 0), (.1, 0)))
def castle(hq):
    b = B(); H = 30
    # 팔라스(왕이 살던 큰 건물): 아래 두 층 + 위 세 층, 가파른 푸른 지붕
    block(b, -26, 8, -7, 7, 10, 'wall2', 8.5, 0, None, None); block(b, -26, 8, -7, 7, 20, 'palas', 8.5, 10, None, None)
    if hq: tiled(b, (-26.3, H-1.6, 7.3), (34.6, 0, 0), (0, 1.6, 0), 12, 1, 'band', (0, 0, 1)); tiled(b, (8.3, H-1.6, -7.3), (-34.6, 0, 0), (0, 1.6, 0), 12, 1, 'band', (0, 0, -1)); b.face([(-26.3, H-1.6, 7.3), (8.3, H-1.6, 7.3), (8.3, H-1.6, 7), (-26.3, H-1.6, 7)], 'dark', (0, -1, 0))
    roof(b, -26, 8, -7, 7, H, 10.5, .6)
    if hq:
        for x in (-21, -13.5, -6, 1.5):
            for sz in (1, -1): dormer(b, x, sz*5.2, H+2.2, sz)
        for x in (-17, -2): b.box((x, H+7, 0), (1.1, 6, 1.1), 'stone', 'snow')
    # 서쪽 끝: 층층 박공과 두 개의 가는 탑, 발코니
    tiled(b, (-26.05, H, -3.5), (0, 0, 7), (0, 3.5, 0), 1, 1, 'stone', (-1, 0, 0)) if 0 else None
    turret(b, -26, 7, 2.1, 41, hq); turret(b, -26, -7, 2.1, 39, hq)
    if hq: b.box((-27.6, 19.2, 0), (3.2, .5, 9), 'stone'); tiled(b, (-29.2, 19.7, -4.5), (0, 0, 9), (0, 1.3, 0), 4, 1, 'band', (-1, 0, 0))
    # 가운데 높은 탑과 계단탑
    turret(b, 10, -5, 3.5, 56, hq, 11, win=2)
    if hq: round_(b, 10, -5, 4.6, 40, 41.4, 'band', 12, 1); round_(b, 10, -5, 4.6, 40, 39.99, 'dark', 12, 1, 3.5); round_(b, 10, -5, 4.6, 41.4, 41.41, 'snow', 12, 1, 3.5)
    block(b, 6.6, 11.4, 4.6, 9.4, 44, 'tower', 2.4, 0, 9.6, None); b.face([(6.6, 44, 9.4), (11.4, 44, 9.4), (11.4, 44, 4.6), (6.6, 44, 4.6)], 'snow', (0, 1, 0))
    if hq: block(b, 6.2, 11.8, 4.2, 9.8, 1.8, 'band', 2.8, 44, None, None)
    round_(b, 9, 7, 3.6, 45.8 if hq else 44, 54, 'slate', 4, 2, .05, math.pi/4)
    turret(b, 3.6, 8.6, 1.3, 37, hq, n=8 if hq else 5)
    # 동쪽 낮은 건물들(기사의 집, 여인들의 집)과 안뜰 담
    block(b, 12, 28, -9, -2, 18, 'wall2', 8, 0, 9, None); roof(b, 12, 28, -9, -2, 18, 6, .5)
    block(b, 13, 25, 3.5, 9.5, 16, 'wall2', 6, 0, 8, None); roof(b, 13, 25, 3.5, 9.5, 16, 5.5, .5)
    tiled(b, (25, 0, 8.5), (5, 0, 0), (0, 9, 0), 1, 1, 'stone', (0, 0, 1)); tiled(b, (28, 0, -8), (3, 0, 0), (0, 9, 0), 1, 1, 'stone', (0, 0, -1)); b.face([(25, 9, 8.5), (30, 9, 8.5), (30, 9, 7.7), (25, 9, 7.7)], 'snow', (0, 1, 0))
    # 붉은 벽돌 성문: 가운데 문, 양쪽 둥근 탑, 층층 박공
    block(b, 30, 38, -8, 9, 13, 'brick', 4.2, 0, 6.5, 'brick'); tiled(b, (38.03, 0, 3.2), (0, 0, -5.4), (0, 9, 0), 1, 1, 'gate', (1, 0, 0)); roofz(b, 30, 38, -8, 9, 13, 5.5, .4, 'slate', 'brick')
    if hq:
        for k, (w, hh) in enumerate(((8.4, 1.6), (6, 3.2), (3.4, 4.8))):   # 층층 박공
            for ze, sz in ((9.05, 1), (-8.05, -1)): b.face([(34-w/2, 13, ze), (34+w/2, 13, ze), (34+w/2, 13+hh, ze), (34-w/2, 13+hh, ze)], 'brick', (0, 0, sz), uv=((0, .3), (w/8.4, .3), (w/8.4, .3-hh/16), (0, .3-hh/16)))
    turret(b, 38, 6.5, 2.5, 22, hq, 8, win=4); turret(b, 38, -6, 2.3, 20, hq, 7.5, win=4)
    # 바위 언덕: 성 둘레를 따라 내려가는 절벽
    random.seed(7); n = 28 if hq else 14; ring = []
    for i in range(n):
        a = i/n*2*math.pi; cx, cz = 6, 0; ex, ez = 37, 13; ring.append((cx+math.cos(a)*ex, cz+math.sin(a)*ez))
    L = [(1, 0, 0), (1.07, -6, 1.6), (1.2, -13, 2.6), (1.5, -22, 3.5)]; P = [[V((6+(x-6)*s+random.uniform(-j, j), y+random.uniform(-j, j)*.5, z*s+random.uniform(-j, j))) for (x, z) in ring] for (s, y, j) in L]
    for k in range(len(L)-1):
        for i in range(n): b.face([P[k+1][i], P[k+1][(i+1) % n], P[k][(i+1) % n], P[k][i]], 'rock', (math.cos((i+.5)/n*6.283), .3, math.sin((i+.5)/n*6.283)), uv=((i % 4/4, 1), (i % 4/4+.25, 1), (i % 4/4+.25, 0), (i % 4/4, 0)))
    for i in range(n): b.face([V((6, .0, 0)), P[0][i], P[0][(i+1) % n], P[0][(i+1) % n]], 'snow', (0, 1, 0), uv=((.5, .5), (.2, .2), (.8, .2), (.8, .2)))
    return b
def hut(hq):   # 알프스 통나무 오두막(6 x 5): 돌 밑단, 덧문 달린 창, 눈 쌓인 넓은 지붕, 굴뚝
    b = B(); w, d, h = 3.2, 2.6, 2.9
    block(b, -w, w, -d, d, .5, 'base', 3.2, 0, None, None); tiled(b, (-w, .5, d), (2*w, 0, 0), (0, h-.5, 0), 2, 1, 'logwin', (0, 0, 1)); tiled(b, (w, .5, -d), (-2*w, 0, 0), (0, h-.5, 0), 2, 1, 'log', (0, 0, -1))
    for sx in (-1, 1): tiled(b, (sx*w, .5, -d), (0, 0, 2*d), (0, h-.5, 0), 2, 1, 'logwin' if sx > 0 else 'log', (sx, 0, 0))
    roofz(b, -w, w, -d, d, h, 2.3, .9, 'snowroof', 'plank')
    for sx in (-1, 1): b.face([(sx*(w+.9), h-.5, -d-.9), (sx*(w+.9), h-.5, d+.9), (0, h+2.15, d+.9), (0, h+2.15, -d-.9)], 'plank', (sx*-1, -1, 0))   # 처마 밑
    b.box((-1.6, h+.6, -.8), (.8, 2.2, .8), 'base', 'snow')
    return b
if __name__ == '__main__':
    start(); S = sun(24, 46); S0 = [rotY(S, -.12)]
    emit('castle', castle(1), S0, 9., lift=.35); emit('castle_lo', castle(0), S0, 9., lift=.35); emit('hut', hut(1), [S], 5., lift=.35)
    save(out+'/de_raw.glb')
