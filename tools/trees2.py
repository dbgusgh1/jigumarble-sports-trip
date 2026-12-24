# 지중해 나무(높이 1인 모델): 올리브, 사이프러스, 우산소나무. python3 trees2.py <저장할 폴더>
import sys, os, math, random
src = open(os.path.dirname(os.path.abspath(__file__))+'/trees.py', encoding='utf8').read(); exec(src[:src.index('for n, f in ((')].replace('sys.argv[1]', 'sys.argv[1]'))   # trees.py의 도구(M, tube, pad, emit)를 그대로 씁니다
def olive(seed):   # 굵고 뒤틀린 줄기가 낮게 갈라지고, 넓고 성긴 잎 뭉치
    R = random.Random(seed); b, l = M(), M(); p = Vector(); d = Vector((R.uniform(-.2, .2), 1, R.uniform(-.2, .2))).normalized(); P, W = [p.copy()], [.07]
    for i in range(4): d = (d+Vector((R.uniform(-.3, .3), .25, R.uniform(-.3, .3)))).normalized(); p = p+d*.075; P.append(p.copy()); W.append(.058-i*.006)
    P[0].y = -.03; W[0] = .085; tube(b, P, W, 8); cen = Vector((0, .6, 0)); tips = []
    for i in range(5):
        a = i*1.257+R.uniform(-.3, .3); L = R.uniform(.42, .56); q = [P[-1 if i % 2 else -2]]; dd = Vector((math.cos(a)*.9, .62, math.sin(a)*.9))
        for j in range(5): dd = (dd+Vector((R.uniform(-.35, .35), R.uniform(-.05, .2), R.uniform(-.35, .35)))).normalized(); q.append(q[-1]+dd*L/5)
        tube(b, q, [.034, .026, .019, .013, .008, .004], 5); tips += [q[-1], q[3], (q[-1]+q[3])/2+Vector((R.uniform(-.1, .1), .08, R.uniform(-.1, .1)))]
    tips.append(P[-1]+Vector((0, .42, 0)))
    for ps in (0, 1):   # 두 번에 나눠 넣어, 멀리서 잎을 줄여 그려도 고르게 남습니다
        for i, t in enumerate(tips): pad(l, t, .19 if i % 3 == 0 else .15, 13 if ps == 0 else 9, .078, 1, R, .7, cen)
    return b, l
def cypress(seed):   # 곧고 가느다란 불꽃 모양
    R = random.Random(seed); b, l = M(), M(); P = [Vector((0, i*.066-.03, 0)) for i in range(11)]; tube(b, P, [.024*(1-i/12)+.003 for i in range(11)], 6)
    for ps in (0, 1):   # 두 번에 나눠 넣어, 멀리서 잎을 줄여 그려도 고르게 남습니다
        for i in range(22):
            y = .1+i*.041; t = (y-.1)/.9; r = .092*(math.sin(min(1, t*1.25)*math.pi*.5)**.7)*(1-t**2.6)+.012
            for k in range(3): a = i*1.9+k*2.1+ps; c = Vector((math.cos(a)*r*.4, y, math.sin(a)*r*.4)); pad(l, c, r*1.0, 5 if ps == 0 else 3, .05, 0, R, 1.6, Vector((0, y-.25, 0)))
    return b, l
def umbrella(seed):   # 우산소나무: 긴 맨줄기 위에 납작한 우산
    R = random.Random(seed); b, l = M(), M(); p = Vector(); d = Vector((R.uniform(-.1, .1), 1, R.uniform(-.1, .1))).normalized(); P, W = [p.copy()], [.036]
    for i in range(8): d = (d+Vector((R.uniform(-.1, .1), .3, R.uniform(-.1, .1)))).normalized(); p = p+d*.085; P.append(p.copy()); W.append(.03*(1-i/14))
    P[0].y = -.03; W[0] = .046; tube(b, P, W, 8); cen = Vector((0, .55, 0))
    for i in range(9):
        a = i*2.4+R.uniform(-.3, .3); L = R.uniform(.26, .4); q = [P[-1]]; dd = Vector((math.cos(a), .55, math.sin(a)))
        for j in range(4): dd = (dd+Vector((R.uniform(-.2, .2), -.08, R.uniform(-.2, .2)))).normalized(); q.append(q[-1]+dd*L/4)
        tube(b, q, [.016, .012, .009, .006, .003], 5); pad(l, q[-1]+Vector((0, .03, 0)), .15, 26, .045, 0, R, .34, cen); pad(l, q[2]+Vector((0, .07, 0)), .12, 14, .045, 0, R, .3, cen)
    pad(l, P[-1]+Vector((0, .16, 0)), .2, 34, .045, 0, R, .3, cen); return b, l
for n, f in (('olive0', olive(4)), ('olive1', olive(12)), ('cyp0', cypress(2)), ('umb0', umbrella(6))): emit(n+'_b', f[0]); emit(n+'_l', f[1])
bpy.ops.export_scene.gltf(filepath=out+'/trees2_raw.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
