# 케냐 사바나: 기린, 코끼리, 얼룩말(몸 모양과 무늬), 흰개미집, 바위를 블렌더로 만들어 GLB로 내보냅니다: python3 savanna.py <저장할 폴더>
# 모두 하나씩만 만들어 게임에서 여러 번 놓습니다(InstancedMesh). 방향을 돌려 놓으므로 햇빛은 '위에서 오는 빛'으로만 구워 배 쪽이 어둡게 합니다.
# 동물은 +z를 보고 서 있고, 발바닥이 y = 0입니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector
atlas(dict(giraffe=(4,4,248,248), zebra=(260,4,248,248), eleph=(516,4,248,248), earth=(772,4,248,248), rock=(4,260,248,248), hoof=(262,262,116,116), ivory=(390,262,116,116), mane=(262,390,116,116), tan=(390,390,116,116)))
def blob(b, c, r, reg, d=(0, 0, 1), n=10, m=6, uv=(0, 1, 0, 1)):   # 타원 공. d 방향이 긴 축, r = (옆, 위, 길이)
    c, d = V(c), V(d).normalized(); X = V((1, 0, 0)); U = d.cross(X).normalized(); U = U if U.y > 0 else -U
    def P(i, j): t = -math.pi/2+math.pi*i/m; f = j*2*math.pi/n; return c+d*r[2]*math.sin(t)+(X*r[0]*math.cos(f)+U*r[1]*math.sin(f))*math.cos(t)
    def Nn(p): q = p-c; return (X*(q.dot(X)/r[0]**2)+U*(q.dot(U)/r[1]**2)+d*(q.dot(d)/r[2]**2)).normalized()
    for i in range(m):
        for j in range(n):
            Q = [P(i, j), P(i, j+1), P(i+1, j+1), P(i+1, j)]; u0, u1, v0, v1 = uv[0]+(uv[1]-uv[0])*j/n, uv[0]+(uv[1]-uv[0])*(j+1)/n, uv[2]+(uv[3]-uv[2])*i/m, uv[2]+(uv[3]-uv[2])*(i+1)/m
            b.face(Q, reg, tuple(Nn(sum(Q, V())/4)), [Nn(q) for q in Q], ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
def leg(b, x, z, top, knee, r, reg, n, bend=0.):   # 다리: 윗다리, 아랫다리, 발굽
    b.tube((x, top, z), (x, knee, z+bend), r, r*.62, n, reg, 1); b.tube((x, knee, z+bend), (x, .12, z), r*.62, r*.5, n, reg, 1); b.tube((x, .12, z), (x, 0, z), r*.62, r*.66, n, 'hoof', 1, 'hoof')
def giraffe(hq):
    b = B(); n = 10 if hq else 6
    blob(b, (0, 2.55, 0), (.5, .62, 1.05), 'giraffe', (0, .18, 1), n, 6 if hq else 4)                                  # 몸(어깨가 높음)
    b.tube((0, 2.75, .7), (0, 5.0, 1.72), .36, .17, n, 'giraffe', 4 if hq else 2)                                      # 긴 목
    blob(b, (0, 5.2, 1.95), (.17, .19, .42), 'tan', (0, -.35, 1), 8 if hq else 5, 4); blob(b, (0, 5.08, 2.28), (.12, .11, .2), 'mane', (0, -.35, 1), 6, 3)   # 머리와 주둥이
    for a in (-1, 1): b.tube((a*.07, 5.36, 1.78), (a*.08, 5.62, 1.72), .028, .04, 5, 'mane', 1, 'mane'); blob(b, (a*.22, 5.34, 1.74), (.12, .05, .07), 'tan', (1, 0, 0), 5, 3)   # 뿔과 귀
    for a in (-1, 1):
        leg(b, a*.27, .68, 2.3, 1.15, .14, 'giraffe', 6 if hq else 4, .04); leg(b, a*.27, -.68, 2.2, 1.1, .14, 'giraffe', 6 if hq else 4, -.06)
    for k in range(5 if hq else 3): f0, f1 = k/5, (k+1)/5; p = lambda f: V((0, 2.95+2.15*f, .52+1.02*f)); b.face([p(f0)+V((0, 0, -.12)), p(f1)+V((0, 0, -.12)), p(f1)+V((0, .14, -.3)), p(f0)+V((0, .14, -.3))], 'mane', (1, 0, 0)); b.face([p(f0)+V((0, 0, -.12)), p(f1)+V((0, 0, -.12)), p(f1)+V((0, .14, -.3)), p(f0)+V((0, .14, -.3))], 'mane', (-1, 0, 0))   # 갈기
    b.tube((0, 2.55, -1.0), (0, 1.5, -1.18), .05, .03, 5, 'giraffe', 1); b.tube((0, 1.5, -1.18), (0, 1.15, -1.2), .06, .02, 5, 'mane', 1)
    return b
def eleph(hq):
    b = B(); n = 12 if hq else 7
    blob(b, (0, 1.95, 0), (.98, 1.05, 1.55), 'eleph', (0, 0, 1), n, 7 if hq else 4); blob(b, (0, 2.4, 1.55), (.66, .78, .72), 'eleph', (0, -.2, 1), n, 5 if hq else 3)   # 몸과 머리
    for a in (-1, 1):
        blob(b, (a*.95, 2.35, 1.25), (.12, .82, .62), 'eleph', (0, 0, 1), 8 if hq else 5, 4)                           # 큰 귀
        b.tube((a*.3, 1.75, 2.05), (a*.42, 1.25, 2.65), .09, .03, 6, 'ivory', 2, 'ivory')                              # 상아
        leg(b, a*.52, .9, 1.5, .8, .32, 'eleph', 8 if hq else 5); leg(b, a*.52, -.9, 1.5, .8, .32, 'eleph', 8 if hq else 5)
    T = [(0, 2.2, 2.2, .3), (0, 1.7, 2.45, .24), (0, 1.15, 2.5, .18), (0, .7, 2.42, .14), (0, .42, 2.55, .1)]              # 코
    for k in range(len(T)-1): b.tube(T[k][:3], T[k+1][:3], T[k][3], T[k+1][3], 8 if hq else 5, 'eleph', 1)
    b.tube((0, 2.2, -1.5), (0, 1.2, -1.66), .06, .03, 5, 'eleph', 1)
    return b
def zebra(hq):
    b = B(); n = 10 if hq else 6
    blob(b, (0, 1.22, 0), (.36, .42, .82), 'zebra', (0, 0, 1), n, 6 if hq else 4); b.tube((0, 1.35, .55), (0, 1.95, 1.05), .27, .17, n, 'zebra', 2)   # 몸과 목
    blob(b, (0, 2.0, 1.25), (.14, .17, .34), 'zebra', (0, -.45, 1), 8 if hq else 5, 4); blob(b, (0, 1.88, 1.52), (.1, .1, .13), 'hoof', (0, -.45, 1), 6, 3)   # 머리와 주둥이
    for a in (-1, 1):
        blob(b, (a*.1, 2.24, 1.1), (.05, .12, .04), 'tan', (0, 1, 0), 5, 3); leg(b, a*.2, .55, 1.0, .52, .1, 'zebra', 6 if hq else 4, .03); leg(b, a*.2, -.55, 1.0, .52, .1, 'zebra', 6 if hq else 4, -.05)
    for s in (1, -1): b.face([(0, 1.5, .5), (0, 2.1, 1.02), (0, 2.26, .92), (0, 1.66, .4)], 'hoof', (s, 0, 0))                # 갈기
    b.tube((0, 1.35, -.8), (0, .75, -.95), .04, .02, 5, 'hoof', 1)
    return b
def mound(hq):   # 흰개미집: 울퉁불퉁한 붉은 흙 탑
    b = B(); R = random.Random(3); n = 9 if hq else 6; prof = [(1.0, 0), (.82, .5), (.6, 1.1), (.5, 1.7), (.3, 2.3), (.12, 2.75)]
    ring = lambda r, y: [V((math.sin(k*2*math.pi/n)*r*R.uniform(.8, 1.2), y+R.uniform(-.08, .08), math.cos(k*2*math.pi/n)*r*R.uniform(.8, 1.2))) for k in range(n)]; RG = [ring(r, y) for r, y in prof]
    for i in range(len(RG)-1):
        for k in range(n): Q = [RG[i][k], RG[i][(k+1) % n], RG[i+1][(k+1) % n], RG[i+1][k]]; c = sum(Q, V())/4; b.face(Q, 'earth', (c.x, .4, c.z))
    b.face([RG[-1][0], RG[-1][n//3], RG[-1][2*n//3], RG[-1][2*n//3]], 'earth', (0, 1, 0)); return b
def rock(hq):   # 사바나의 둥근 바위 무더기
    b = B()
    for (c, r) in (((0, .7, 0), (1.5, 1.0, 1.2)), ((1.5, .4, .5), (.9, .6, .8)), ((-.9, .3, 1.0), (.7, .5, .6))): blob(b, c, r, 'rock', (.2, .1, 1), 8 if hq else 5, 4)
    return b
if __name__ == '__main__':
    start(); random.seed(54); S = [V((0.05, 1, 0.05)).normalized()]
    for nm, f in (('giraffe', giraffe), ('eleph', eleph), ('zebra', zebra), ('mound', mound), ('rock', rock)): emit(nm, f(1), S, 2., lift=.35); emit(nm+'_lo', f(0), S, 2., lift=.35)
    save(out+'/ke_raw.glb')
