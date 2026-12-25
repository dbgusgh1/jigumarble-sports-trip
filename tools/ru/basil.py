# 성 바실리 대성당, 성벽과 시계탑, 긴 상가 건물을 블렌더로 지어 GLB로 내보냅니다: python3 basil.py <저장할 폴더>
# 양파 지붕의 개수(가운데 금 1 + 둘레 9)와 색 조합은 예전 장면과 같습니다. 문화와 건축만 담고 정치·군사 상징은 넣지 않습니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector
R_ = dict(brick=(2,2,252,252), win=(258,2,124,252), zig=(386,2,124,252), band=(512,1,256,126), koko=(512,129,256,126), groof=(770,2,252,252), gold=(516,260,248,120), tent=(770,258,252,124), snow=(516,388,248,120), dark=(772,388,248,120), stone=(2,514,508,252), gum=(514,514,252,252), kwall=(770,514,252,252), kclock=(2,770,252,252), cobble=(260,772,248,248), white=(516,772,504,248))
for k in range(8): R_['on%d' % k] = ((k % 4)*128+1, 256+(k//4)*128+1, 126, 126)
atlas(R_)
def ring(b, cx, cz, r0, y0, r1, y1, reg, n, nv=1, rep=1, rot=0, uvf=None):   # 여러 모 기둥의 옆면(위아래 반지름이 달라도 됨)
    for s in range(n):
        a0, a1 = rot+s*2*math.pi/n, rot+(s+1)*2*math.pi/n; P = lambda a, r, y: V((cx+math.sin(a)*r, y, cz+math.cos(a)*r)); am = (a0+a1)/2
        for j in range(nv):
            g0, g1 = j/nv, (j+1)/nv; ra, rb, ya, yb = r0+(r1-r0)*g0, r0+(r1-r0)*g1, y0+(y1-y0)*g0, y0+(y1-y0)*g1; u0, u1 = (s*rep/n) % 1, (s*rep/n) % 1+rep/n
            if u1 > 1.0001: u0, u1 = 0, rep/n
            b.face([P(a0, ra, ya), P(a1, ra, ya), P(a1, rb, yb), P(a0, rb, yb)], reg, (math.sin(am), .3 if r1 < r0 else 0, math.cos(am)), uv=((u0, 1-g0), (u1, 1-g0), (u1, 1-g1), (u0, 1-g1)))
PF = [(.72, 0), (.95, .25), (1.12, .6), (1.13, .95), (.98, 1.35), (.68, 1.75), (.34, 2.1), (.13, 2.5), (.05, 3.0)]
def onion(b, cx, cz, y, r, reg, kind, hq):   # 양파 지붕: 감긴 줄, 마름모, 가로 줄 무늬에 맞춰 겉을 올록볼록하게
    n = 32 if hq else 16; m = 3 if hq else 2; pts = []
    for i in range(len(PF)-1):
        for k in range(m): f = k/m; pts.append((PF[i][0]+(PF[i+1][0]-PF[i][0])*f, PF[i][1]+(PF[i+1][1]-PF[i][1])*f))
    pts.append(PF[-1]); rep = 8
    def P(i, j):
        a = i/n*2*math.pi; pr, py = pts[j]; t = math.sin(a*8+py*5) if kind == 0 else (math.sin(a*10)*math.sin(py*9) if kind == 1 else math.sin(py*13)); e = 1+.045*t*(1 if hq else 0); return V((cx+math.sin(a)*pr*e*r, y+py*r, cz+math.cos(a)*pr*e*r))
    for j in range(len(pts)-1):
        for i in range(n):
            u0 = (i*rep/n) % 1; u1 = u0+rep/n; sh = (pts[j][1]*.9) % 1 if kind == 0 else 0; v0, v1 = (pts[j][1]*1.3) % 1, (pts[j][1]*1.3) % 1+(pts[j+1][1]-pts[j][1])*1.3
            if v1 > 1: v0, v1 = 0, v1-v0
            if kind == 0: u0 = (u0+sh) % 1; u1 = u0+rep/n; u0, u1 = (0, rep/n) if u1 > 1 else (u0, u1)
            c = (P(i, j)+P(i+1, j+1))/2; b.face([P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)], reg, (c.x-cx, .2, c.z-cz), uv=((u0, 1-v0), (u1, 1-v0), (u1, 1-v1), (u0, 1-v1)))
    top = y+3.0*r; ring(b, cx, cz, .09, top-.1, .07, top+3.2, 'gold', 6); b.box((cx, top+2.15, cz), (1.1, .14, .14), 'gold'); b.box((cx, top+1.5, cz), (.6, .1, .12), 'gold')
def chapel(b, x, z, r, h, i, hq):   # 둘레의 탑 하나: 여덟 모 벽돌 몸통, 흰 띠, 박공 장식, 창, 양파 지붕
    n = 8; rot = math.pi/8; k = 1/math.cos(math.pi/8)
    ring(b, x, z, r*1.08*k, 0, r*k, h*.33, 'brick', n, 2, 2, rot); ring(b, x, z, r*k, h*.33, r*k, h*.62, 'win', n, 1, 8, rot); ring(b, x, z, r*k, h*.62, r*k, h*.84, 'zig' if i % 2 else 'koko', n, 1, 8 if i % 2 else 4, rot); ring(b, x, z, r*k, h*.84, r*.98*k, h, 'brick', n, 1, 2, rot)
    for (yy, kk) in ((.33, 1.14), (.62, 1.12), (.84, 1.1), (1.0, 1.08)): ring(b, x, z, r*kk*k, h*yy-.3, r*kk*k, h*yy+.3, 'band', n, 1, 4, rot); ring(b, x, z, r*kk*k, h*yy+.3, r*k*.98, h*yy+.3, 'snow', n, 1, 1, rot); ring(b, x, z, r*k*.98, h*yy-.3, r*kk*k, h*yy-.3, 'white', n, 1, 1, rot)
    ring(b, x, z, r*.98*k, h, r*.74, h+.01, 'snow', n, 1, 1, rot); ring(b, x, z, r*.72, h, r*.72, h+2, 'band', 12 if hq else 8, 1, 4); onion(b, x, z, h+1.7, r*1.08, 'on%d' % (i % 8), i % 3, hq)
def basil(hq):
    b = B(); Z = 0
    # 밑단과 회랑: 돌 받침, 둥근 아치 회랑, 초록 지붕
    for s in range(4):
        q = s*math.pi/2; C, S_ = math.cos(q), math.sin(q); hw, hd = (23, 21) if s % 2 == 0 else (21, 23); P = lambda x, y, w: V((x*C+(hd+w)*S_, y, -x*S_+(hd+w)*C)); nrm = (S_, 0, C); nb = 12
        for k in range(6): xa, xb = -hw+2*hw*k/6, -hw+2*hw*(k+1)/6; b.face([P(xa, 0, 0), P(xb, 0, 0), P(xb, 3.2, 0), P(xa, 3.2, 0)], 'stone', nrm, uv=((0, 1), (1, 1), (1, .4), (0, .4))); b.face([P(xa, 3.2, 0), P(xb, 3.2, 0), P(xb, 3.2, -2), P(xa, 3.2, -2)], 'snow', (0, 1, 0))
        for k in range(nb):
            xa, xb = -hw+1+2*(hw-1)*k/nb, -hw+1+2*(hw-1)*(k+1)/nb; w = -1.2
            b.face([P(xa, 3.2, w), P(xb, 3.2, w), P(xb, 7.4, w), P(xa, 7.4, w)], 'koko', nrm, uv=((0, 1), (.25, 1), (.25, .0), (0, .0))); b.face([P(xa, 7.4, w+.15), P(xb, 7.4, w+.15), P(xb, 8.3, w+.15), P(xa, 8.3, w+.15)], 'band', nrm, uv=((0, 1), (.25, 1), (.25, 0), (0, 0)))
            b.face([P(xa, 8.3, w+.5), P(xb, 8.3, w+.5), P(xb, 11.4, w-8.5), P(xa, 11.4, w-8.5)], 'groof' if k % 3 else 'snow', (S_, 1, C), uv=((0, 1), (.25, 1), (.25, 0), (0, 0)))
    # 가운데 탑: 여덟 모 몸통, 겹겹의 박공, 천막 지붕, 작은 금빛 양파
    rot = math.pi/8; k8 = 1/math.cos(math.pi/8); ring(b, 0, Z, 7.6*k8, 8, 7*k8, 17, 'win', 8, 1, 8, rot); ring(b, 0, Z, 7*k8, 17, 6.6*k8, 23, 'koko', 8, 1, 4, rot); ring(b, 0, Z, 6.6*k8, 23, 5.8*k8, 28, 'koko', 8, 1, 4, rot); ring(b, 0, Z, 5.8*k8, 28, 5.6*k8, 31, 'zig', 8, 1, 8, rot)
    for yy, rr in ((17, 7.4), (23, 7.0), (28, 6.3), (31, 6.2)): ring(b, 0, Z, rr*k8, yy-.35, rr*k8, yy+.35, 'band', 8, 1, 4, rot); ring(b, 0, Z, rr*k8, yy+.35, rr*k8*.9, yy+.36, 'snow', 8, 1, 1, rot)
    ring(b, 0, Z, 6*k8, 31.3, 1.4, 53.5, 'tent', 8, 4, 8, rot); ring(b, 0, Z, 1.5, 53.5, 1.5, 55, 'band', 8, 1, 4)
    n = 16; pts = PF
    for j in range(len(pts)-1):
        for i in range(n): P = lambda i_, j_: V((math.sin(i_/n*6.2832)*pts[j_][0]*1.9, 55+pts[j_][1]*1.9, Z+math.cos(i_/n*6.2832)*pts[j_][0]*1.9)); c = (P(i, j)+P(i+1, j+1))/2; b.face([P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)], 'gold', (c.x, .2, c.z-Z), uv=((i % 4/4, 1), (i % 4/4+.25, 1), (i % 4/4+.25, 0), (i % 4/4, 0)))
    ring(b, 0, Z, .1, 60.6, .08, 64.4, 'gold', 6); b.box((0, 63.2, Z), (1.3, .16, .16), 'gold'); b.box((0, 62.4, Z), (.7, .12, .14), 'gold')
    for i in range(4): a = .785+i*math.pi/2; chapel(b, math.sin(a)*15, Z+math.cos(a)*15, 4.2, 25, i, hq)       # 큰 탑 넷(대각선)
    for i in range(4): a = i*math.pi/2; chapel(b, math.sin(a)*14, Z+math.cos(a)*14, 3.0, 18, i+4, hq)        # 작은 탑 넷
    chapel(b, 19, Z+15, 2.0, 20, 2, hq)                                                                       # 종탑
    for sx in (-1, 1):   # 앞 계단의 천막 지붕 현관 둘
        x = sx*13; ring(b, x, Z+22.5, 3.2, 3.2, 3.2, 8, 'koko', 4, 1, 1, math.pi/4); ring(b, x, Z+22.5, 3.9, 8, .3, 15, 'tent', 4, 2, 2, math.pi/4); ring(b, x, Z+22.5, .3, 15, .05, 17, 'gold', 4, 1, 1, math.pi/4)
        for k in range(5): b.box((x, k*.64, Z+26+ (4-k)*.9), (5.4, .64, .9), 'stone', top='snow')
    return b
def kwall():   # 붉은 벽돌 성벽 한 토막(길이 3m, x -1.5~1.5). 제비 꼬리 모양 여장
    b = B(); H = 12.
    for sg in (1, -1):
        for j in range(3): b.face([(-1.5, H*j/3, sg*1.5), (1.5, H*j/3, sg*1.5), (1.5, H*(j+1)/3, sg*1.5), (-1.5, H*(j+1)/3, sg*1.5)], 'kwall', (0, 0, sg), uv=((0, 1-j/3*.9), (.3, 1-j/3*.9), (.3, 1-(j+1)/3*.9), (0, 1-(j+1)/3*.9)))
    b.face([(-1.5, H, 1.5), (1.5, H, 1.5), (1.5, H, -1.5), (-1.5, H, -1.5)], 'snow', (0, 1, 0))
    for (xa, xb, top) in ((-1.05, -.25, 14.4), (.25, 1.05, 14.4)):   # 여장 하나를 두 뿔로
        for sg in (1, -1): b.face([(xa, H, 1.5 if sg > 0 else .9), (xb, H, 1.5 if sg > 0 else .9), (xb, top, 1.5 if sg > 0 else .9), (xa, top, 1.5 if sg > 0 else .9)], 'kwall', (0, 0, sg), uv=((0, .9), (.1, .9), (.1, .7), (0, .7)))
        for sx, xe in ((-1, xa), (1, xb)): b.face([(xe, H, 1.5), (xe, H, .9), (xe, top, .9), (xe, top, 1.5)], 'kwall', (sx, 0, 0), uv=((0, .9), (.06, .9), (.06, .7), (0, .7)))
        b.face([(xa, top, 1.5), (xb, top, 1.5), (xb, top, .9), (xa, top, .9)], 'snow', (0, 1, 0))
    b.face([(-1.5, H, 1.5), (1.5, H, 1.5), (1.5, H+1.3, 1.5), (-1.5, H+1.3, 1.5)], 'kwall', (0, 0, 1), uv=((0, .9), (.3, .9), (.3, .8), (0, .8))); b.face([(-1.5, H, .9), (1.5, H, .9), (1.5, H+1.3, .9), (-1.5, H+1.3, .9)], 'kwall', (0, 0, -1), uv=((0, .9), (.3, .9), (.3, .8), (0, .8))); return b
def ktower(h, clock, hq):   # 성벽의 탑: 네모 몸통, 좁아지는 윗단, 시계, 초록 천막 지붕, 금빛 꼭지(별은 넣지 않음)
    b = B(); sq = lambda hw, y0, y1, reg, nv=2, rep=1, hw1=None: ring(b, 0, 0, hw*1.4142, y0, (hw1 or hw)*1.4142, y1, reg, 4, nv, rep, math.pi/4)
    sq(6.5, 0, h*.5, 'kwall', 3, 2); sq(6.9, h*.5-.6, h*.5, 'band', 1, 2); sq(4.8, h*.5, h*.76, 'win' if not clock else 'kwall', 2, 4 if not clock else 1); sq(5.1, h*.76-.5, h*.76, 'band', 1, 2); b.face([(-6.9, h*.5, 6.9), (6.9, h*.5, 6.9), (6.9, h*.5, -6.9), (-6.9, h*.5, -6.9)], 'snow', (0, 1, 0))
    for sx in (-1, 1):
        for sz in (-1, 1): ring(b, sx*5.6, sz*5.6, .7, h*.5, .05, h*.5+4.6, 'white', 4, 1, 1, math.pi/4)
    if clock:
        for s in range(4):
            q = s*math.pi/2; C, S_ = math.cos(q), math.sin(q); P = lambda x, y, w: V((x*C+w*S_, h*.63+y, -x*S_+w*C)); b.quad([P(-3.3, -3.3, 4.86), P(3.3, -3.3, 4.86), P(3.3, 3.3, 4.86), P(-3.3, 3.3, 4.86)], 'kclock', None, ((0, 1), (1, 1), (1, 0), (0, 0)))
            for (th, L, wd) in ((math.radians(305), 1.7, .34), (math.radians(60), 2.6, .22)):   # 10시 10분
                dx, dy = math.sin(th), math.cos(th); nx, ny = dy, -dx; pts = [(-dx*.4-nx*wd/2, -dy*.4-ny*wd/2), (-dx*.4+nx*wd/2, -dy*.4+ny*wd/2), (dx*L+nx*wd/4, dy*L+ny*wd/4), (dx*L-nx*wd/4, dy*L-ny*wd/4)]; b.face([P(x, y, 4.95) for x, y in pts], 'gold', (S_, 0, C), uv=((.1, .1), (.2, .1), (.2, .2), (.1, .2)))
    sq(5.0, h*.76, h*.76+h*.32, 'groof', 3, 2, .25); ring(b, 0, 0, .25, h*1.08, .04, h*1.08+5, 'gold', 6); return b
def gum():   # 긴 상가 건물 한 토막(길이 10m, 앞면이 +z). 크림색 벽, 둥근 창 두 층
    b = B(); H = 22.
    for j in range(2): b.face([(-5, H*j/2, 0), (5, H*j/2, 0), (5, H*(j+1)/2, 0), (-5, H*(j+1)/2, 0)], 'gum', (0, 0, 1), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    b.face([(-5, H, .4), (5, H, .4), (5, H+1.6, .4), (-5, H+1.6, .4)], 'band', (0, 0, 1), uv=((0, 1), (.5, 1), (.5, 0), (0, 0))); b.face([(-5, H, 0), (5, H, 0), (5, H, .4), (-5, H, .4)], 'white', (0, -1, 0)); b.face([(-5, H+1.6, .4), (5, H+1.6, .4), (5, H+3, -8), (-5, H+3, -8)], 'snow', (0, 1, .2)); return b
if __name__ == '__main__':
    start(); S0 = sun(20, 55)
    emit('basil', basil(1), [S0], 7., lift=.5); emit('basil_lo', basil(0), [S0], 7., lift=.5)
    emit('kwall', kwall(), [rotY(S0, -(.25+math.pi/2))], 6., lift=.5); emit('ktower', ktower(58, 1, 1), [rotY(S0, -.25)], 8., lift=.5); emit('ktower2', ktower(34, 0, 1), [rotY(S0, -.25)], 8., lift=.5); emit('gum', gum(), [S0], flat=(.95, 1))
    save(out+'/ru_raw.glb')
