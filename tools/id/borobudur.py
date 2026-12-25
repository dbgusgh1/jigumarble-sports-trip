# 인도네시아 보로부두르(네모난 층단, 부조 띠, 종 모양 탑, 가운데 큰 탑, 가운데 계단)를 블렌더로 지어 GLB로 내보냅니다: python3 borobudur.py <저장할 폴더>
# 지금도 쓰이는 불교 사원이므로 단정하게 만듭니다. 부조는 무늬로만, 감실은 비워 두고, 사람은 올리지 않습니다.
# 종 모양 탑(bell, bell_s)은 하나만 만들어 게임에서 여러 개로 놓습니다(InstancedMesh). 자리는 places.js의 idHQ가 같은 식으로 계산합니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector
atlas(dict(wall=(2,2,252,252), balu=(258,2,252,124), stone2=(258,130,252,124), stone=(514,2,252,252), floor=(770,2,252,252), lattice=(2,258,252,252), stair=(258,258,124,252), dark=(388,260,120,120), cap=(386,386,124,124), path=(514,258,252,252), lotus=(770,258,252,252)))
E0 = 1.2
def outline(a, e=E0):   # 층단의 평면: 네모에 가운데가 튀어나오고 모서리가 층층이 들어간 꼴(시계 반대 방향)
    q = [(a+e, -.62*a), (a+e, .62*a), (a, .62*a), (a, .86*a), (.93*a, .86*a), (.93*a, .93*a), (.86*a, .93*a), (.86*a, a), (.62*a, a), (.62*a, a+e)]; P = []
    for k in range(4): c, s = math.cos(k*math.pi/2), math.sin(k*math.pi/2); P += [(x*c-y*s, x*s+y*c) for x, y in q[1:]]
    return P
def band(b, P, y0, y1, reg, tw, hint_out=1, skip=None):   # 평면 둘레를 따라 선 벽
    n = len(P)
    for i in range(n):
        (x0, z0), (x1, z1) = P[i], P[(i+1) % n]; L = math.hypot(x1-x0, z1-z0)
        if L < .01: continue
        nx, nz = (z1-z0)/L*hint_out, -(x1-x0)/L*hint_out
        if skip and skip((x0+x1)/2, (z0+z1)/2, nx, nz): continue
        m = max(1, round(L/tw)); tiled(b, (x0, y0, z0), (x1-x0, 0, z1-z0), (0, y1-y0, 0), m, 1, reg if L > tw*.6 else 'stone', (nx, 0, nz))
def ringtop(b, P0, P1, y, reg):   # 두 평면 사이의 바닥(위를 보는 면)
    n = len(P0)
    for i in range(n): b.face([(P0[i][0], y, P0[i][1]), (P0[(i+1) % n][0], y, P0[(i+1) % n][1]), (P1[(i+1) % n][0], y, P1[(i+1) % n][1]), (P1[i][0], y, P1[i][1])], reg, (0, 1, 0))
LEV = [(37-i*4.25, 2.4 if i == 0 else 3.4) for i in range(6)]
def temple(hq):
    b = B(); y = 0; gap = lambda x, z, nx, nz: (abs(x) < 2.4 and abs(nz) > .5) or (abs(z) < 2.4 and abs(nx) > .5)   # 계단 자리는 비웁니다
    for i, (a, h) in enumerate(LEV):
        P = outline(a); band(b, P, y, y+h, 'wall' if i else 'stone', 3.6 if i else 4.5); nxt = outline(LEV[i+1][0]) if i < 5 else outline(3, 0); ringtop(b, P, nxt, y+h, 'floor')
        if i:   # 난간: 바깥(감실), 안, 위
            Pi = outline(a-.7); band(b, P, y+h, y+h+1.7, 'balu', 3.4, 1, gap); band(b, Pi, y+h, y+h+1.7, 'stone2', 3.4, -1, gap)
            for k in range(len(P)):
                (x0, z0), (x1, z1) = P[k], P[(k+1) % len(P)]
                if not gap((x0+x1)/2, (z0+z1)/2, (z1-z0), -(x1-x0)) or math.hypot(x1-x0, z1-z0) < 3: b.face([(x0, y+h+1.7, z0), (x1, y+h+1.7, z1), (Pi[(k+1) % len(P)][0], y+h+1.7, Pi[(k+1) % len(P)][1]), (Pi[k][0], y+h+1.7, Pi[k][1])], 'cap', (0, 1, 0))
        y += h
    for (r, h, n) in ((16.3, 1.5, 32), (12.3, 1.5, 24), (8.6, 1.5, 16)):   # 둥근 단 셋
        n = n if hq else n//2; round_(b, 0, 0, r, y, y+h, 'stone', n, 1)
        for k in range(n): a0, a1 = k*2*math.pi/n, (k+1)*2*math.pi/n; b.face([(math.sin(a0)*r, y+h, math.cos(a0)*r), (math.sin(a1)*r, y+h, math.cos(a1)*r), (math.sin(a1)*(r-4.2), y+h, math.cos(a1)*(r-4.2)), (math.sin(a0)*(r-4.2), y+h, math.cos(a0)*(r-4.2))], 'floor', (0, 1, 0))
        y += h
    # 가운데 큰 탑: 연꽃 받침, 종 모양 몸, 네모 받침, 뾰족한 끝
    prof = [(5.6, 0), (5.8, .5), (5.2, 1.0), (5.3, 1.6), (5.2, 3.4), (4.7, 5.2), (3.6, 6.8), (2.0, 7.7)]; n = 20 if hq else 10
    for k in range(len(prof)-1): (r0, y0), (r1, y1) = prof[k], prof[k+1]; round_(b, 0, 0, r0, y+y0, y+y1, 'lotus' if k < 2 else 'stone', n, 1, r1)
    prism(b, 0, 0, 2.2, y+7.7, y+9.1, 'cap', 1, 1); b.face([(-2.2, y+9.1, 2.2), (2.2, y+9.1, 2.2), (2.2, y+9.1, -2.2), (-2.2, y+9.1, -2.2)], 'cap', (0, 1, 0)); round_(b, 0, 0, 1.2, y+9.1, y+14.5, 'stone', 8, 2, .12)
    # 가운데 계단(네 방향)과 층마다 선 문
    for q in range(4):
        s = B(); yy = 0
        for i, (a, h) in enumerate(LEV):
            z0 = a+E0+h*1.0 if i == 0 else LEV[i-1][0]+E0-4.25+h+.6; z0 = a+E0+h; z1 = a+E0
            s.face([(-2, yy, z0), (2, yy, z0), (2, yy+h, z1), (-2, yy+h, z1)], 'stair', (0, 1, 1), uv=((0, 1), (1, 1), (1, 1-min(1, h/3.4)), (0, 1-min(1, h/3.4))))
            for sx in (-1, 1): s.face([(sx*2, yy, z0), (sx*2, yy, z1), (sx*2, yy+h, z1), (sx*2, yy+h, z1)], 'stone2', (sx, 0, 0), uv=((0, 1), (1, 1), (1, 0), (1, 0))); s.box((sx*2.4, yy, (z0+z1)/2), (.8, h+.9, z0-z1), 'stone2', 'cap', bottom=False) if hq else None
            s.face([(-2, yy+h, z1), (2, yy+h, z1), (2, yy+h, z1-4.25+E0), (-2, yy+h, z1-4.25+E0)], 'floor', (0, 1, 0)) if i < 5 else None
            if i and hq:   # 문: 두 기둥과 층층 올린 윗돌
                for sx in (-1, 1): s.box((sx*2.9, yy+h, z1-.35), (1.2, 3.6, 1.2), 'stone2', 'cap', bottom=False)
                s.box((0, yy+h+3.6, z1-.35), (7.4, .9, 1.4), 'cap'); s.box((0, yy+h+4.5, z1-.35), (5.2, .8, 1.2), 'stone2', 'cap'); s.box((0, yy+h+5.3, z1-.35), (3, .7, 1), 'cap')
            yy += h
        b.join(s, (0, 0, 0), q*math.pi/2)
    return b
def bell(hq, small=False):   # 종 모양 탑 하나(높이 2.8쯤). 몸통에는 마름모 구멍 무늬
    b = B(); n = (10 if hq else 6) if not small else (8 if hq else 5); prof = [(1.1, 0), (1.15, .12), (1.0, .2), (1.02, .5), (.95, 1.0), (.7, 1.4), (.34, 1.6)]
    for k in range(len(prof)-1): (r0, y0), (r1, y1) = prof[k], prof[k+1]; round_(b, 0, 0, r0, y0, y1, 'lattice' if 2 <= k <= 4 and not small else 'stone', n, 1, r1) if not (2 <= k <= 4 and not small) else None
    if not small:   # 몸통은 무늬 한 장이 두 면에 걸치도록 따로 붙입니다
        for s in range(n):
            a0, a1 = s*2*math.pi/n, (s+1)*2*math.pi/n
            for k in (2, 3, 4):
                (r0, y0), (r1, y1) = prof[k], prof[k+1]; P = lambda a, r, yy: V((math.sin(a)*r, yy, math.cos(a)*r)); u0, u1 = (s % 2)/2, (s % 2)/2+.5; v0, v1 = 1-(y0-.2)/1.2, 1-(y1-.2)/1.2
                b.quad([P(a0, r0, y0), P(a1, r0, y0), P(a1, r1, y1), P(a0, r1, y1)], 'lattice', [V((math.sin(a0), .3, math.cos(a0))), V((math.sin(a1), .3, math.cos(a1))), V((math.sin(a1), .3, math.cos(a1))), V((math.sin(a0), .3, math.cos(a0)))], ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    prism(b, 0, 0, .36, 1.6, 1.86, 'cap', 1, 1); b.face([(-.36, 1.86, .36), (.36, 1.86, .36), (.36, 1.86, -.36), (-.36, 1.86, -.36)], 'cap', (0, 1, 0)); round_(b, 0, 0, .2, 1.86, 2.8, 'stone', 6 if hq else 4, 1, .03)
    if small: prism(b, 0, 0, 1.25, -1.1, 0, 'stone2', 1, 1); b.face([(-1.25, 0, 1.25), (1.25, 0, 1.25), (1.25, 0, -1.25), (-1.25, 0, -1.25)], 'cap', (0, 1, 0))   # 난간 위의 받침
    return b
def court(hq):   # 경기장 둘레의 바닥 돌(26 x 28)과 사원으로 가는 돌길(너비 7)
    b = B(); tiled(b, (-13, .08, 14), (26, 0, 0), (0, 0, -28), 6, 7, 'path', (0, 1, 0)); tiled(b, (-3.5, .06, -14), (7, 0, 0), (0, 0, -23), 2, 6, 'path', (0, 1, 0))
    for (p, q, hint) in (((-13, 14), (13, 14), (0, 0, 1)), ((13, 14), (13, -14), (1, 0, 0)), ((-13, -14), (-13, 14), (-1, 0, 0))): b.face([(p[0], -.2, p[1]), (q[0], -.2, q[1]), (q[0], .08, q[1]), (p[0], .08, p[1])], 'stone2', hint, uv=((0, .1), (1, .1), (1, 0), (0, 0)))
    return b
if __name__ == '__main__':
    start(); random.seed(62); S = [sun(16, 70)]   # 씨앗을 정해 두어 다시 만들어도 같은 파일이 나옵니다
    emit('boro', temple(1), S, 6., lift=.15); emit('boro_lo', temple(0), S, 6., lift=.15); emit('bell', bell(1), S, 3., lift=.2); emit('bell_lo', bell(0), S, 3., lift=.2); emit('bells', bell(1, True), S, 3., lift=.2); emit('bells_lo', bell(0, True), S, 3., lift=.2); emit('court', court(1), S, 3., flat=(1, 1))
    save(out+'/id_raw.glb')
