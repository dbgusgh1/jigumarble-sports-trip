# 소나무와 넓은잎나무(높이 1인 모델): python3 trees.py <저장할 폴더>
import bpy, sys, math, random
from mathutils import Vector, Quaternion
out = sys.argv[1]; U = Vector((0, 1, 0))
class M:
    def __init__(s): s.v, s.n, s.t, s.c, s.f = [], [], [], [], []
    def add(s, P, N, T, C): o = len(s.v); s.v += P; s.n += N; s.t += T; s.c += C; s.f.append(tuple(range(o, o+len(P))))
def tube(m, pts, rad, k, v0=0):
    prev = None; vv = v0
    for i in range(len(pts)):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); a = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); b = d.cross(a); D = [a*math.cos(q/k*6.28319)+b*math.sin(q/k*6.28319) for q in range(k+1)]; R = [pts[i]+x*rad[i] for x in D]
        if prev:
            L = (pts[i]-pts[i-1]).length*9
            for q in range(k): g = lambda y: min(1, .45+y*4); m.add([prev[0][q], prev[0][q+1], R[q+1], R[q]], [prev[1][q], prev[1][q+1], D[q+1], D[q]], [(q/k*2, vv), ((q+1)/k*2, vv), ((q+1)/k*2, vv+L), (q/k*2, vv+L)], [(g(p.y),)*3 for p in (prev[0][q], prev[0][q+1], R[q+1], R[q])])
            vv += L
        prev = (R, D)
def pad(m, c, r, n, size, cell, rnd, flat, cen):   # 잎 뭉치: 바깥을 보는 카드들
    for _ in range(n):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); q = .45+.55*rnd.random()**.6; p = c+Vector((d.x*r, d.y*r*flat, d.z*r))*q
        N = (Vector((d.x, d.y+.55, d.z))*.6+(p-cen).normalized()*.5).normalized(); f = (d+Vector((rnd.uniform(-.7, .7), rnd.uniform(-.2, .9), rnd.uniform(-.7, .7)))).normalized(); a = f.cross(U if abs(f.y) < .95 else Vector((1, 0, 0))).normalized(); b = a.cross(f); a = a*1
        s = size*rnd.uniform(.75, 1.25); ao = min(1, .34+.5*q*max(0, .45+.55*d.y)+.3*q); h = rnd.uniform(.86, 1.1)
        m.add([p-a*s-b*s, p+a*s-b*s, p+a*s+b*s, p-a*s+b*s], [N]*4, [(cell/4+.004, 1), ((cell+1)/4-.004, 1), ((cell+1)/4-.004, 0), (cell/4+.004, 0)], [(ao*h, ao*h, ao*h)]*4)
def pine(seed):
    R = random.Random(seed); b, l = M(), M(); p = Vector(); d = Vector((R.uniform(-.25, .25), 1, R.uniform(-.25, .25))).normalized(); P, W = [p.copy()], [.034]
    for i in range(11): d = (d+Vector((R.uniform(-.34, .34), .12, R.uniform(-.34, .34)))).normalized(); p = p+d*.082; P.append(p.copy()); W.append(.03*(1-i/13)+.003)
    P[0].y = -.03; W[0] = .046; tube(b, P, W, 8); cen = Vector((0, .62, 0))
    for i in range(10):
        t = 5+i*.62; k = min(int(t), 10); o = P[k].lerp(P[k+1], t-k); a = i*2.4+R.uniform(-.4, .4); L = .32*(1.12-i*.075)*R.uniform(.8, 1.15); q = [o]; dd = Vector((math.cos(a), .1, math.sin(a)))
        for j in range(4): dd = (dd+Vector((R.uniform(-.25, .25), R.uniform(-.12, .25), R.uniform(-.25, .25)))).normalized(); q.append(q[-1]+dd*L/4)
        tube(b, q, [.012, .0095, .007, .005, .003], 5); pad(l, q[-1]+Vector((0, .02, 0)),   .125*R.uniform(.85, 1.2), 30, .043, 0, R, .42, cen); pad(l, q[2]+Vector((0, .03, 0)), .085, 14, .04, 0, R, .4, cen)
    pad(l, P[-1], .13, 34, .043, 0, R, .5, cen); return b, l
def oak(seed, cell=1):
    R = random.Random(seed); b, l = M(), M(); p = Vector(); d = U.copy(); P, W = [p.copy()], [.04]
    for i in range(6): d = (d+Vector((R.uniform(-.14, .14), .2, R.uniform(-.14, .14)))).normalized(); p = p+d*.095; P.append(p.copy()); W.append(.032*(1-i/9))
    P[0].y = -.03; tube(b, P, W, 8); cen = Vector((0, .62, 0)); tips = [P[-1]+Vector((0, .2, 0))]
    for i in range(8):
        k = 2+i//2; a = i*2.4+R.uniform(-.3, .3); L = R.uniform(.24, .33); q = [P[min(k, 6)]]; dd = Vector((math.cos(a), .75, math.sin(a)))
        for j in range(4): dd = (dd+Vector((R.uniform(-.3, .3), .06, R.uniform(-.3, .3)))).normalized(); q.append(q[-1]+dd*L/4)
        tube(b, q, [.017, .013, .009, .006, .003], 5); tips.append(q[-1]); tips.append(q[2])
    for i, t in enumerate(tips): pad(l, t, .15 if i % 2 or i == 0 else .12, 17, .072, cell, R, .85, cen)
    return b, l
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from texmat import texmat; mt = texmat('t')
def emit(name, m):
    Z = lambda p: (p.x, -p.z, p.y); me = bpy.data.meshes.new(name); me.from_pydata([Z(p) for p in m.v], [], m.f); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: t = m.t[l.vertex_index]; uv.data[l.index].uv = (t[0], 1-t[1])
    ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(m.c): ca.data[i].color = (*c, 1)
    me.normals_split_custom_set_from_vertices([Z(n) for n in m.n]); me.materials.append(mt); bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me)); print(name, len(m.f)*2)
for n, f in (('pine0', pine(3)), ('pine1', pine(11)), ('oak0', oak(5)), ('bloom0', oak(9, 2))): emit(n+'_b', f[0]); emit(n+'_l', f[1])
bpy.ops.export_scene.gltf(filepath=out+'/trees_raw.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
