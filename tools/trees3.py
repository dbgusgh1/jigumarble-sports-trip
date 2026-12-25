# 다듬은 가로수와 전나무(높이 1인 모델): 프랑스 가로수 plane0, 전나무 fir0/fir1, 눈 쌓인 전나무 firs0/firs1(눈은 _s). python3 trees3.py <저장할 폴더>
import sys, os, math, random
src = open(os.path.dirname(os.path.abspath(__file__))+'/trees.py', encoding='utf8').read(); exec(src[:src.index('for n, f in ((')])   # trees.py의 도구(M, tube, pad, emit)를 그대로 씁니다
def plane(seed):   # 파리의 가로수: 곧은 줄기 위에 네모나게 다듬은 잎
    R = random.Random(seed); b, l = M(), M(); P = [Vector((0, i*.075-.03, 0)) for i in range(8)]; tube(b, P, [.032, .026, .024, .022, .021, .019, .016, .012], 8); top = P[-1]; cen = Vector((0, .74, 0)); X, Y0, Y1 = .27, .5, 1.0
    for i in range(7):
        a = i*.9+R.uniform(-.2, .2); q = [P[5+i % 3]]; dd = Vector((math.cos(a)*.7, .8, math.sin(a)*.7))
        for j in range(4): dd = (dd+Vector((R.uniform(-.2, .2), .1, R.uniform(-.2, .2)))).normalized(); q.append(q[-1]+dd*.085)
        tube(b, q, [.014, .011, .008, .005, .003], 5)
    pts = []
    for ix in range(4):
        for iy in range(4):
            for iz in range(4):
                edge = ix in (0, 3) or iy in (0, 3) or iz in (0, 3)
                if edge or (ix+iy+iz) % 2 == 0: pts.append(Vector((-X+2*X*ix/3+R.uniform(-.015, .015), Y0+(Y1-Y0)*iy/3+R.uniform(-.012, .012), -X+2*X*iz/3+R.uniform(-.015, .015))))
    R.shuffle(pts)
    for ps in (0, 1):   # 두 번에 나눠 넣어, 멀리서 잎을 줄여 그려도 고르게 남습니다
        for p in pts: pad(l, p, .075, 3 if ps == 0 else 2, .074, 1, R, .9, cen)
    return b, l
def fir(seed, snow):   # 전나무: 층층이 처진 가지. snow면 가지 위에 눈
    R = random.Random(seed); b, l, s = M(), M(), M(); P = [Vector((0, i*.1-.03, 0)) for i in range(11)]; tube(b, P, [.03*(1-i/11)+.003 for i in range(11)], 7); L = 13; B = []
    for i in range(L):
        t = i/(L-1); y = .16+t*.8; r = .3*(1-t)**.8+.025; n = 6 if t < .6 else 4
        for k in range(n): a = k/n*6.283+i*1.1+R.uniform(-.25, .25); B.append((a, y+R.uniform(-.015, .015), r*R.uniform(.85, 1.1)))
    for ps in (0, 1):
        for (a, y, r) in B:
            d = Vector((math.cos(a), 0, math.sin(a))); f = (.42, .9) if ps == 0 else (.68,)
            for q in f:
                c = d*r*q+Vector((0, y-.045*q*q*(r/.3), 0)); pad(l, c, r*.3+.02, 4 if ps == 0 else 3, .05, 0, R, .32, Vector((0, y-.3, 0)))
                if snow and (ps == 0 or R.random() < .5): pad(s, c+Vector((0, .018, 0)), r*.26+.016, 3, .044, 1, R, .12, Vector((0, y-.6, 0)))
    pad(l, Vector((0, .99, 0)), .035, 6, .04, 0, R, 1.6, Vector((0, .8, 0)))
    if snow: pad(s, Vector((0, 1.0, 0)), .03, 3, .035, 1, R, .5, Vector((0, .5, 0)))
    return (b, l, s) if snow else (b, l)
for n, f in (('plane0', plane(3)), ('plane1', plane(8)), ('fir0', fir(2, 0)), ('fir1', fir(7, 0)), ('firs0', fir(2, 1)), ('firs1', fir(7, 1))):
    emit(n+'_b', f[0]); emit(n+'_l', f[1])
    if len(f) > 2: emit(n+'_s', f[2])
bpy.ops.export_scene.gltf(filepath=out+'/trees3_raw.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
