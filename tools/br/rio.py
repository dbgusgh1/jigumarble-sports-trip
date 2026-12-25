# 브라질 리우: 구세주 그리스도상(받침돌 위에 팔을 벌리고 선 모습)과 해변 건물 세 가지를 블렌더로 지어 GLB로 내보냅니다: python3 rio.py <저장할 폴더>
# 그리스도상은 종교 상징이므로 단정하게 만듭니다. 얼굴은 그리지 않고, 긴 옷과 벌린 팔의 큰 모양만 나타냅니다.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/..')
from blib import *
out = sys.argv[1]; V = Vector
atlas(dict(hotelA=(2,2,252,252), hotelB=(258,2,252,252), aptC=(514,2,252,252), stone=(772,4,248,248), robe=(4,260,248,248), ped=(260,260,248,248), roof=(516,260,120,120), dark=(644,260,120,120), curb=(772,260,248,248)))
def ell(b, y0, y1, a0, c0, a1, c1, reg, n, cx=0, cz=0, z1=None):   # 타원 고리(옆면). a는 x 반지름, c는 z 반지름
    z1 = cz if z1 is None else z1
    for s in range(n):
        t0, t1 = s*2*math.pi/n, (s+1)*2*math.pi/n; P = lambda t, a, c, y, zz: V((cx+math.sin(t)*a, y, zz+math.cos(t)*c)); nr = lambda t: V((math.sin(t)/max(a0, .1), .15, math.cos(t)/max(c0, .1))).normalized()
        b.quad([P(t0, a0, c0, y0, cz), P(t1, a0, c0, y0, cz), P(t1, a1, c1, y1, z1), P(t0, a1, c1, y1, z1)], reg, [nr(t0), nr(t1), nr(t1), nr(t0)], ((s/n, 1), ((s+1)/n, 1), ((s+1)/n, 0), (s/n, 0)))
def statue(hq):
    b = B(); n = 16 if hq else 8
    b.box((0, 0, 0), (9, 8.5, 9), 'ped', 'ped', bottom=False); b.box((0, 8.5, 0), (7.4, .6, 7.4), 'curb', bottom=False)                # 받침돌
    prof = [(0, 3.5, 2.6), (6, 3.2, 2.4), (13, 2.9, 2.2), (17, 3.0, 2.2), (20, 3.3, 2.1), (22.5, 3.0, 1.9), (24, 1.6, 1.4), (25, 1.0, 1.0)]   # 긴 옷(아래), 허리, 가슴, 어깨, 목
    for k in range(len(prof)-1): (y0, a0, c0), (y1, a1, c1) = prof[k], prof[k+1]; ell(b, 9.1+y0, 9.1+y1, a0, c0, a1, c1, 'robe' if k < 4 else 'stone', n)
    m = 8 if hq else 4                                                                                                             # 머리(타원 공)
    for k in range(m): t0, t1 = -math.pi/2+k*math.pi/m, -math.pi/2+(k+1)*math.pi/m; ell(b, 36.4+2.3*math.sin(t0), 36.4+2.3*math.sin(t1), max(.05, 1.75*math.cos(t0)), max(.05, 1.9*math.cos(t0)), max(.05, 1.75*math.cos(t1)), max(.05, 1.9*math.cos(t1)), 'stone', n, 0, .25)
    for s in (-1, 1):                                                                                                              # 벌린 팔: 어깨에서 손목까지 가늘어지고, 아래로 넓은 소매가 드리움
        seg = 5 if hq else 3; X = lambda f: s*(2.2+11.2*f); R = lambda f: 1.55-.55*f; Yc = lambda f: 30.6-.5*f
        for j in range(seg):
            f0, f1 = j/seg, (j+1)/seg; m2 = 8 if hq else 6
            for q in range(m2):
                t0, t1 = q*2*math.pi/m2, (q+1)*2*math.pi/m2; P = lambda f, t: V((X(f), Yc(f)+math.cos(t)*R(f), math.sin(t)*R(f)*.85)); N = lambda t: V((0, math.cos(t), math.sin(t)))
                b.quad([P(f0, t0), P(f1, t0), P(f1, t1), P(f0, t1)] if s > 0 else [P(f1, t0), P(f0, t0), P(f0, t1), P(f1, t1)], 'stone', [N(t0), N(t0), N(t1), N(t1)])
            D = lambda f: 5.2-2.6*f                                                                                                # 소매 자락
            for off, hint in ((.5, (0, 0, 1)), (-.5, (0, 0, -1))): b.face([(X(f0), Yc(f0)-D(f0), off), (X(f1), Yc(f1)-D(f1), off), (X(f1), Yc(f1), off*1.4), (X(f0), Yc(f0), off*1.4)], 'robe', hint, uv=((f0, 1), (f1, 1), (f1, .2), (f0, .2)))
            b.face([(X(f0), Yc(f0)-D(f0), .5), (X(f1), Yc(f1)-D(f1), .5), (X(f1), Yc(f1)-D(f1), -.5), (X(f0), Yc(f0)-D(f0), -.5)], 'stone', (0, -1, 0))
        b.face([(X(1), Yc(1)-D(1), .5), (X(1), Yc(1)-D(1), -.5), (X(1), Yc(1), -.7), (X(1), Yc(1), .7)], 'stone', (s, 0, 0))
        b.box((s*14.4, 29.6, .1), (2.2, .9, 1.5), 'stone')                                                                         # 손
    return b
def bldg(kind, hq):   # 해변 건물(한 번 만들어 여러 번 놓습니다)
    b = B(); w, h, d, reg, th, tw = dict(A=(26, 48, 16, 'hotelA', 24, 26), B=(20, 36, 16, 'hotelB', 18, 20), C=(22, 18, 14, 'aptC', 18, 22))[kind]; nv = round(h/th)
    for (p, q, hint, L) in (((-w/2, d/2), (w/2, d/2), (0, 0, 1), w), ((w/2, -d/2), (-w/2, -d/2), (0, 0, -1), w), ((w/2, d/2), (w/2, -d/2), (1, 0, 0), d), ((-w/2, -d/2), (-w/2, d/2), (-1, 0, 0), d)): tiled(b, (p[0], 0, p[1]), (q[0]-p[0], 0, q[1]-p[1]), (0, h, 0), max(1, round(L/tw)), nv, reg, hint)
    b.face([(-w/2, h, d/2), (w/2, h, d/2), (w/2, h, -d/2), (-w/2, h, -d/2)], 'roof', (0, 1, 0)); b.box((w*.2, h, 0), (5, 3, 5), 'curb', 'roof', bottom=False)
    if hq and kind == 'A': b.box((-w*.25, h, 0), (4, 2, 4), 'curb', 'roof', bottom=False)
    return b
if __name__ == '__main__':
    start(); random.seed(55); S = sun(40, 42)
    emit('christ', statue(1), [rotY(S, -.34)], 6., lift=.3); emit('christ_lo', statue(0), [rotY(S, -.34)], 6., lift=.3)
    for k in 'ABC': emit('h'+k, bldg(k, 1), [S], 8., lift=.35); emit('h'+k+'_lo', bldg(k, 0), [S], 8., lift=.35)
    save(out+'/br_raw.glb')
