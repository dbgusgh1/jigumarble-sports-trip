# 열대 나무(높이 1인 모델): 야자수 palm0(곧은 것), palm1(휜 것), 넓은잎 열대 나무 trop0. 말레이시아와 브라질에서도 씁니다. python3 trees4.py <저장할 폴더>
import sys, os, math, random
src = open(os.path.dirname(os.path.abspath(__file__))+'/trees.py', encoding='utf8').read(); exec(src[:src.index('for n, f in ((')])   # trees.py의 도구(M, tube, pad, oak, emit)를 그대로 씁니다
def palm(seed, lean):   # 야자수: 휜 줄기 끝에서 사방으로 뻗어 늘어지는 깃 모양 잎. 잎은 풀잎 그림(넷째 칸)을 잎줄기 양쪽에 붙여 만듭니다
    R = random.Random(seed); b, l = M(), M(); P = []; n = 12
    for i in range(n): t = i/(n-1); P.append(Vector((lean*t*t*.22, t*.74-.03*(i == 0), lean*t*t*.06)))
    tube(b, P, [.034-.016*min(1, i/3)+.004*(i == n-1) for i in range(n)], 7); top = P[-1]; F = 22
    for k in range(F):
        a = k*2.39996+R.uniform(-.2, .2); el = 1.05-1.5*(k/(F-1))+R.uniform(-.1, .1); L = R.uniform(.5, .6)*(1 if el < .7 else .75); d = Vector((math.cos(a)*math.cos(el), math.sin(el), math.sin(a)*math.cos(el))); p = top.copy(); S = [p.copy()]; seg = 6
        for j in range(seg): d = (d+Vector((0, -.2-.1*j, 0))).normalized(); p = p+d*L/seg; S.append(p.copy())
        side = Vector((-math.sin(a), 0, math.cos(a)))
        for j in range(seg):
            p0, p1 = S[j], S[j+1]; w0, w1 = .15*math.sin(math.pi*(j+.35)/(seg+.6)), .15*math.sin(math.pi*(j+1.35)/(seg+.6)); u0, u1 = 3/4+.01+(j % 2)*.115, 3/4+.125+(j % 2)*.115; sh = .62+.38*min(1, j/3)
            for sg in (-1, 1):
                o = side*sg+Vector((0, -.5, 0)); N = Vector((side.x*sg*.3, 1, side.z*sg*.3)).normalized(); c = sh*R.uniform(.88, 1.06)
                l.add([p0, p1, p1+o*w1, p0+o*w0], [N]*4, [(u0, 1), (u1, 1), (u1, .25), (u0, .25)], [(c, c, c)]*4)
    return b, l
def trop(seed):   # 잎이 크고 무성한 열대 나무
    R = random.Random(seed); b, l0 = oak(seed, 1); l = M(); cen = Vector((0, .62, 0))
    for k in range(26):   # 큰 잎 뭉치를 먼저 넣어, 멀리서 잎을 줄여 그려도 풍성하게 남습니다
        d = Vector((R.gauss(0, 1), R.gauss(0, 1)*.7, R.gauss(0, 1))).normalized(); pad(l, cen+Vector((d.x*.27, .08+d.y*.2, d.z*.27)), .12, 5, .105, 1, R, .85, cen)
    o = len(l.v); l.v += l0.v; l.n += l0.n; l.t += l0.t; l.c += l0.c; l.f += [tuple(i+o for i in f) for f in l0.f]; return b, l
for n, f in (('palm0', palm(4, .35)), ('palm1', palm(9, 1.)), ('trop0', trop(12))): emit(n+'_b', f[0]); emit(n+'_l', f[1])
bpy.ops.export_scene.gltf(filepath=out+'/trees4_raw.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
