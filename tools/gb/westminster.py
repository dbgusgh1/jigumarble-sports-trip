# 영국 국회의사당(웨스트민스터 궁)과 빅벤(엘리자베스 타워), 웨스트민스터 다리를 블렌더로 지어 GLB로 내보냅니다: python3 westminster.py <저장할 폴더>
# 앞면(+z)이 강과 경기장 쪽입니다. 시계는 네 면 모두 10시 10분을 가리킵니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]
atlas(dict(stone=(2,2,252,252), wall=(258,2,252,508), shaft=(514,2,252,508), butt=(770,2,252,252), para=(768,258,256,140), roof=(4,262,248,246), clock=(0,512,512,512), belfry=(514,514,252,252), spire=(770,514,252,252), gold=(516,772,248,120), dark=(516,900,120,120), green=(644,900,120,120), stone2=(770,770,252,252)))
V = Vector
def tiled(b, o, du, dv, nu, nv, reg, hint):   # 그림 한 장을 가로 nu, 세로 nv번 되풀이해 붙인 면
    o, du, dv = V(o), V(du), V(dv)
    for i in range(nu):
        for j in range(nv): p = o+du*i/nu+dv*j/nv; b.face([p, p+du/nu, p+du/nu+dv/nv, p+dv/nv], reg, hint, uv=((0, 1), (1, 1), (1, 0), (0, 0)))
def prism(b, cx, cz, hw, y0, y1, reg, nu, nv, hw1=None, sides=4, rot=0):   # 네모(또는 여러 모) 기둥의 옆면. hw1을 주면 위가 좁아집니다
    hw1 = hw if hw1 is None else hw1
    for s in range(sides):
        a0, a1 = rot+(s-.5)*2*math.pi/sides, rot+(s+.5)*2*math.pi/sides; k = 1/math.cos(math.pi/sides); P = lambda a, r, y: V((cx+math.sin(a)*r*k, y, cz+math.cos(a)*r*k)); am = (a0+a1)/2
        for i in range(nu):
            for j in range(nv):
                f0, f1, g0, g1 = i/nu, (i+1)/nu, j/nv, (j+1)/nv; L = lambda f, g: P(a0, hw+(hw1-hw)*g, y0+(y1-y0)*g).lerp(P(a1, hw+(hw1-hw)*g, y0+(y1-y0)*g), f)
                b.quad([L(f0, g0), L(f1, g0), L(f1, g1), L(f0, g1)], reg, None, ((0, 1), (1, 1), (1, 0), (0, 0))) if (L(f1, g0)-L(f0, g0)).cross(L(f0, g1)-L(f0, g0)).dot(V((math.sin(am), .0, math.cos(am)))) > 0 else b.quad([L(f1, g0), L(f0, g0), L(f0, g1), L(f1, g1)], reg, None, ((1, 1), (0, 1), (0, 0), (1, 0)))
def cap(b, cx, cz, hw, y, reg='stone', up=1):
    b.face([(cx-hw, y, cz+hw), (cx+hw, y, cz+hw), (cx+hw, y, cz-hw), (cx-hw, y, cz-hw)], reg, (0, up, 0))
def pinnacle(b, x, z, y, h, r, hq):   # 뾰족한 작은 탑
    prism(b, x, z, r, y, y+h*.45, 'butt', 1, 1); prism(b, x, z, r*1.25, y+h*.45, y+h, 'gold' if 0 else 'stone', 1, 1, .04)
def clock_tower(b, cx, cz, hq):
    hw = 5.5; prism(b, cx, cz, hw, 0, 52, 'shaft', 1, 3)
    for s in range(4):   # 몸통의 세로 갈빗대(면마다 둘)
        q = s*math.pi/2; C, S_ = math.cos(q), math.sin(q)
        for x in (-hw/3, hw/3): prism(b, cx+x*C+(hw+.12)*S_, cz-x*S_+(hw+.12)*C, .22, 0, 52, 'butt', 1, 4)
    for sx in (-1, 1):
        for sz in (-1, 1): prism(b, cx+sx*hw, cz+sz*hw, .85, 0, 66, 'butt', 1, 6); pinnacle(b, cx+sx*(hw+.9), cz+sz*(hw+.9), 66, 8.5, .8, hq)
    prism(b, cx, cz, 6.5, 52, 53.2, 'para', 2, 1); cap(b, cx, cz, 6.5, 52, 'stone', -1); prism(b, cx, cz, 6.4, 53.2, 65.2, 'stone', 2, 2); prism(b, cx, cz, 6.8, 65.2, 66.2, 'para', 2, 1); cap(b, cx, cz, 6.8, 65.2, 'stone', -1); cap(b, cx, cz, 6.8, 66.2)
    for s in range(4):   # 시계판과 바늘: 바깥에서 보아 왼쪽 아래, 오른쪽 아래, 오른쪽 위, 왼쪽 위 순서(숫자가 뒤집히지 않게)
        q = s*math.pi/2; C, S_ = math.cos(q), math.sin(q); P = lambda x, y, w: V((cx+x*C+w*S_, 59.2+y, cz-x*S_+w*C)); R = 5.0; w0 = 6.4+.06
        b.quad([P(-R, -R, w0), P(R, -R, w0), P(R, R, w0), P(-R, R, w0)], 'clock', None, ((0, 1), (1, 1), (1, 0), (0, 0)))
        for (th, L, wd, w1) in ((math.radians(305), 2.55, .5, .16), (math.radians(60), 4.0, .32, .22)):   # 10시 10분: 짧은바늘 305도, 긴바늘 60도(12시에서 시계 방향)
            dx, dy = math.sin(th), math.cos(th); nx, ny = dy, -dx; a = (-dx*.7, -dy*.7); e = (dx*L, dy*L); pts = [(a[0]-nx*wd/2, a[1]-ny*wd/2), (a[0]+nx*wd/2, a[1]+ny*wd/2), (e[0]+nx*wd/4, e[1]+ny*wd/4), (e[0]-nx*wd/4, e[1]-ny*wd/4)]
            b.face([P(x, y, 6.4+w1) for x, y in pts], 'dark', (S_, 0, C), uv=((.2, .2), (.4, .2), (.4, .4), (.2, .4)))
    prism(b, cx, cz, 5.9, 66.2, 71.5, 'belfry', 1, 1); prism(b, cx, cz, 6.3, 71.5, 72.2, 'para', 2, 1); cap(b, cx, cz, 6.3, 71.5, 'stone', -1)
    prism(b, cx, cz, 6.3, 72.2, 80.5, 'spire', 1, 2, 2.9); prism(b, cx, cz, 2.6, 80.5, 84.5, 'belfry', 1, 1); prism(b, cx, cz, 3.1, 84.5, 85.1, 'gold', 1, 1); cap(b, cx, cz, 3.1, 84.5, 'gold', -1); prism(b, cx, cz, 3.1, 85.1, 95.5, 'spire', 1, 2, .25); prism(b, cx, cz, .22, 95.5, 99.5, 'gold', 1, 1, .05)
def palace(b, hq):
    X0, X1, ZF, ZB, H = 13., -117., 5., -21., 26.; nb = 24; bw = (X0-X1)/nb
    for i in range(nb):   # 강 쪽 긴 벽: 칸마다 창 네 층, 버팀벽과 작은 탑
        xa = X1+bw*i; tiled(b, (xa, 0, ZF), (bw, 0, 0), (0, H, 0), 1, 2, 'wall', (0, 0, 1)); tiled(b, (xa, H, ZF+.25), (bw, 0, 0), (0, 2.2, 0), 1, 1, 'para', (0, 0, 1))
        b.face([(xa, H, ZF), (xa+bw, H, ZF), (xa+bw, H, ZF+.25), (xa, H, ZF+.25)], 'stone', (0, -1, 0)); b.face([(xa, H+2.2, ZF+.25), (xa+bw, H+2.2, ZF+.25), (xa+bw, H+2.2, ZF-.6), (xa, H+2.2, ZF-.6)], 'stone', (0, 1, 0))
        for (p, q, hint) in (((xa-.45, ZF+1.3), (xa+.45, ZF+1.3), (0, 0, 1)), ((xa+.45, ZF), (xa+.45, ZF+1.3), (1, 0, 0)), ((xa-.45, ZF), (xa-.45, ZF+1.3), (-1, 0, 0))): tiled(b, (p[0], 0, p[1]), (q[0]-p[0], 0, q[1]-p[1]), (0, H+1.5, 0), 1, 4, 'butt', hint)
        pinnacle(b, xa, ZF+.65, H+1.5, 6.5, .62, hq)
        if i % 2 == 0:   # 가파른 슬레이트 지붕
            for (z0, z1, hint) in ((ZF-.6, -8, (0, .6, 1)), (ZB, -8, (0, .6, -1))): tiled(b, (xa, H+1.2, z0), (bw*2, 0, 0), (0, 9.5, z1-z0), 1, 1, 'roof', hint)
    tiled(b, (X1, H+10.7, -8), (X0-X1, 0, 0), (0, 1.3, 0), 12, 1, 'para', (0, 0, 1)); tiled(b, (X1, 0, ZB), (X0-X1, 0, 0), (0, H, 0), 6, 1, 'stone', (0, 0, -1))
    for xe, sx in ((X0, 1), (X1, -1)): tiled(b, (xe, 0, ZB), (0, 0, ZF-ZB), (0, H, 0), 2, 2, 'wall', (sx, 0, 0)); b.face([(xe, H, ZB), (xe, H, ZF), (xe, H+10.7, -8), (xe, H+10.7, -8)], 'stone', (sx, 0, 0))
    for px, pw, ph in ((4., 8.5, 33.), (-52., 10., 35.), (-108., 8.5, 33.)):   # 앞으로 내민 탑 모양 건물 셋
        zf = ZF+2.6
        tiled(b, (px-pw, 0, zf), (2*pw, 0, 0), (0, ph, 0), 3, 2, 'wall', (0, 0, 1))
        for sx in (-1, 1): tiled(b, (px+sx*pw, 0, ZF), (0, 0, zf-ZF), (0, ph, 0), 1, 3, 'butt', (sx, 0, 0)); prism(b, px+sx*pw, zf, 1.5, 0, ph+5, 'butt', 1, 6, sides=8 if hq else 4); prism(b, px+sx*pw, zf, 1.7, ph+5, ph+12, 'spire', 1, 1, .08, sides=8 if hq else 4)
        tiled(b, (px-pw, ph, zf+.2), (2*pw, 0, 0), (0, 2, 0), 3, 1, 'para', (0, 0, 1)); b.face([(px-pw, ph+2, zf+.2), (px+pw, ph+2, zf+.2), (px+pw, ph+2, ZF-2), (px-pw, ph+2, ZF-2)], 'stone', (0, 1, 0))
        prism(b, px, ZF-3, pw*.8, ph+1.5, ph+11, 'roof', 1, 1, pw*.3); prism(b, px, ZF-3, pw*.34, ph+11, ph+12, 'gold', 1, 1)
    prism(b, -56, -8, 6.2, H+4, 50, 'belfry', 1, 2, sides=8, rot=math.pi/8); prism(b, -56, -8, 6.6, 50, 51.2, 'para', 1, 1, sides=8, rot=math.pi/8); prism(b, -56, -8, 6.2, 51.2, 76, 'spire', 1, 3, .15, sides=8, rot=math.pi/8); prism(b, -56, -8, .2, 76, 80, 'gold', 1, 1, .04)   # 가운데 뾰족탑
    # 빅토리아 타워
    vx, vz, vh = -120., -10., 11.5; prism(b, vx, vz, vh, 0, 56, 'shaft', 2, 3); prism(b, vx, vz, vh, 56, 68, 'belfry', 2, 1); prism(b, vx, vz, vh+.4, 68, 70.4, 'para', 3, 1); cap(b, vx, vz, vh+.4, 70.4); cap(b, vx, vz, vh+.4, 68, 'stone', -1)
    for sx in (-1, 1):
        for sz in (-1, 1): prism(b, vx+sx*vh, vz+sz*vh, 2.0, 0, 75, 'butt', 1, 8, sides=8 if hq else 4); prism(b, vx+sx*vh, vz+sz*vh, 2.3, 75, 76.2, 'para', 1, 1, sides=8 if hq else 4); prism(b, vx+sx*vh, vz+sz*vh, 2.2, 76.2, 88, 'spire', 1, 1, .1, sides=8 if hq else 4)
    prism(b, vx, vz, .16, 70.4, 98, 'dark', 1, 1, .06)
    # 강가 축대와 테라스
    tiled(b, (-131, -4, 14), (146, 0, 0), (0, 5.4, 0), 24, 1, 'stone2', (0, 0, 1)); tiled(b, (-131, 1.4, 14), (146, 0, 0), (0, 0, -9), 12, 1, 'stone', (0, 1, 0)); tiled(b, (-131, 1.4, 14), (146, 0, 0), (0, 1.0, 0), 24, 1, 'para', (0, 0, 1))
    tiled(b, (15, -4, 14), (0, 0, -40), (0, 5.4, 0), 6, 1, 'stone2', (1, 0, 0))
def bridge(hq):   # 웨스트민스터 다리: 낮은 아치 일곱, 초록 쇠 난간. x 방향으로 놓임(길이 154, 너비 13)
    b = B(); n = 7; L = 154.; sp = L/n; S = 10 if hq else 5; top = 6.2
    for sg in (1, -1):
        z = sg*6.5
        for i in range(n):
            x0 = -L/2+sp*i; r = sp/2-1.6; P = [(x0+sp/2-r*math.cos(j/S*math.pi), -1.+(top-2.2)*math.sin(j/S*math.pi)) for j in range(S+1)]
            for j in range(S): (xa, ya), (xb, yb) = P[j], P[j+1]; b.face([(xa, ya, z), (xb, yb, z), (xb, top-.9, z), (xa, top-.9, z)], 'green', (0, 0, sg), uv=((j/S, 1), ((j+1)/S, 1), ((j+1)/S, 0), (j/S, 0)))
            b.face([(x0, -4, z), (x0+1.6, -4, z), (x0+1.6, top-.9, z), (x0, top-.9, z)], 'stone2', (0, 0, sg)); b.face([(x0+sp-1.6, -4, z), (x0+sp, -4, z), (x0+sp, top-.9, z), (x0+sp-1.6, top-.9, z)], 'stone2', (0, 0, sg))
            b.face([(x0, top-.9, z), (x0+sp, top-.9, z), (x0+sp, top+.6, z), (x0, top+.6, z)], 'para', (0, 0, sg), uv=((0, 1), (1, 1), (1, .55), (0, .55)))
            if sg > 0:
                for j in range(S): (xa, ya), (xb, yb) = P[j], P[j+1]; b.face([(xa, ya, 6.5), (xb, yb, 6.5), (xb, yb, -6.5), (xa, ya, -6.5)], 'dark', (x0+sp/2-(xa+xb)/2, -1-(ya+yb)/2, 0), uv=((0, 0), (.5, 0), (.5, .5), (0, .5)))
                b.box((x0, -4, 0), (3.2, top+3.1, 15), 'stone2'); b.face([(x0, top-.3, 6.5), (x0+sp, top-.3, 6.5), (x0+sp, top-.3, -6.5), (x0, top-.3, -6.5)], 'roof', (0, 1, 0))
    return b
def west(hq): b = B(); clock_tower(b, 20, 0, hq); palace(b, hq); return b
if __name__ == '__main__':
    start(); S0 = [sun(34, 52)]
    emit('west', west(1), S0, 12.); emit('west_lo', west(0), S0, 12.); emit('wbridge', bridge(1), [rotY(sun(34, 52), -math.pi/2)], 8.); emit('wbridge_lo', bridge(0), [rotY(sun(34, 52), -math.pi/2)], 8.)
    save(out+'/gb_raw.glb')
