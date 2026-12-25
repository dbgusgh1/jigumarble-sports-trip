# 나라 건물을 짓는 공용 도구(한국 궁궐 palace.py와 같은 방식): 면 쌓기(B), 그늘 굽기(bake), 내보내기(emit)
# 좌표는 게임과 같습니다(y가 위, +z가 경기장 쪽). 그늘(R)과 햇빛 가림(G, B)은 꼭짓점 색으로 구워 넣습니다.
import bpy, sys, os, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = {}
def atlas(d): A.clear(); A.update({k: (x/1024, y/1024, w/1024, h/1024) for k, (x, y, w, h) in d.items()})
def sun(el, az): el, az = math.radians(el), math.radians(az); return Vector((math.sin(az)*math.cos(el), math.sin(el), math.cos(az)*math.cos(el)))
class B:
    def __init__(s): s.v, s.n, s.t, s.f = [], [], [], []
    def quad(s, P, reg, nrm=None, uv=((0,1),(1,1),(1,0),(0,0))):
        P = [Vector(p) for p in P]; n = (P[1]-P[0]).cross(P[3]-P[0]); 
        if n.length < 1e-9: n = (P[2]-P[1]).cross(P[0]-P[1])
        if n.length < 1e-9: return
        n.normalize(); r = A[reg]; o = len(s.v)
        for i, p in enumerate(P): s.v.append(p); s.n.append(Vector(nrm[i]).normalized() if nrm else n); s.t.append((r[0]+r[2]*uv[i][0], r[1]+r[3]*uv[i][1]))
        s.f.append((o, o+1, o+2, o+3))
    def wall(s, a, b, h, reg, nx=1, ny=1, rep=1):   # a에서 b까지 서 있는 면(밖에서 볼 때 a가 왼쪽)
        a, b = Vector(a), Vector(b)
        for i in range(nx):
            for j in range(ny):
                p, q = a.lerp(b, i/nx), a.lerp(b, (i+1)/nx); y0, y1 = Vector((0, h*j/ny, 0)), Vector((0, h*(j+1)/ny, 0)); u0, u1 = i*rep/nx, (i+1)*rep/nx; k = math.floor(u0+1e-6); v0, v1 = 1-j/ny, 1-(j+1)/ny
                s.quad([p+y0, q+y0, q+y1, p+y1], reg, uv=((u0-k, v0), (min(u1-k, 1), v0), (min(u1-k, 1), v1), (u0-k, v1)))
    def box(s, c, d, reg, top=None, front=None, ry=0, nx=1, rep=1, ny=1, bottom=True):
        x, y, z = c; w, h, e = d[0]/2, d[1], d[2]/2; C, Sn = math.cos(ry), math.sin(ry); P = lambda a, b, q: (x + a*C + q*Sn, y + b, z - a*Sn + q*C)
        s.wall(P(-w, 0, e), P(w, 0, e), h, front or reg, nx, ny, rep); s.wall(P(w, 0, -e), P(-w, 0, -e), h, front or reg, nx, ny, rep); s.wall(P(w, 0, e), P(w, 0, -e), h, reg, 1, ny); s.wall(P(-w, 0, -e), P(-w, 0, e), h, reg, 1, ny)
        for i in range(nx):
            a, b = -w+2*w*i/nx, -w+2*w*(i+1)/nx; s.quad([P(a, h, e), P(b, h, e), P(b, h, -e), P(a, h, -e)], top or reg)
            if bottom: s.quad([P(a, 0, -e), P(b, 0, -e), P(b, 0, e), P(a, 0, e)], top or reg)
    def tube(s, a, b, r0, r1, n, reg, seg=1, cap=None):
        a, b = Vector(a), Vector(b); ax = (b-a).normalized(); u = ax.cross(Vector((0,0,1)) if abs(ax.z) < .9 else Vector((0,1,0))).normalized(); w = ax.cross(u)
        D = [u*math.cos(i/n*6.28319)+w*math.sin(i/n*6.28319) for i in range(n+1)]
        for j in range(seg):
            p, q = a.lerp(b, j/seg), a.lerp(b, (j+1)/seg); R0, R1 = r0+(r1-r0)*j/seg, r0+(r1-r0)*(j+1)/seg
            for i in range(n): s.quad([p+D[i]*R0, p+D[i+1]*R0, q+D[i+1]*R1, q+D[i]*R1], reg, [D[i], D[i+1], D[i+1], D[i]], ((i/n, 1-j/seg), ((i+1)/n, 1-j/seg), ((i+1)/n, 1-(j+1)/seg), (i/n, 1-(j+1)/seg)))
        if cap:
            for i in range(0, n, 2): 
                e = lambda k: b + D[k % n]*r1; f = lambda k: (.5+.5*math.cos(k/n*6.283), .5+.5*math.sin(k/n*6.283)); s.quad([b, e(i), e(i+1), e(i+2)], cap, uv=((.5,.5), f(i), f(i+1), f(i+2)))
    def face(s, P, reg, hint, nrm=None, uv=((0,1),(1,1),(1,0),(0,0))):   # hint 쪽을 보도록 알아서 뒤집는 면
        P = [Vector(p) for p in P]; n = (P[1]-P[0]).cross(P[3]-P[0])
        if n.length < 1e-9: n = (P[2]-P[1]).cross(P[0]-P[1])
        if n.dot(Vector(hint)) < 0: P = [P[1], P[0], P[3], P[2]]; uv = (uv[1], uv[0], uv[3], uv[2]); nrm = [nrm[1], nrm[0], nrm[3], nrm[2]] if nrm else None
        s.quad(P, reg, nrm, uv)
    def join(s, o, at=(0, 0, 0), ry=0):   # 다른 묶음을 옮겨 붙이기
        C, S = math.cos(ry), math.sin(ry); R = lambda p: Vector((p.x*C+p.z*S, p.y, -p.x*S+p.z*C)); n = len(s.v); a = Vector(at)
        s.v += [R(p)+a for p in o.v]; s.n += [R(q) for q in o.n]; s.t += o.t; s.f += [tuple(i+n for i in f) for f in o.f]
def tiled(b, o, du, dv, nu, nv, reg, hint):   # 그림 한 장을 가로 nu, 세로 nv번 되풀이해 붙인 면
    o, du, dv = Vector(o), Vector(du), Vector(dv)
    for i in range(nu):
        for j in range(nv): p = o+du*i/nu+dv*j/nv; b.face([p, p+du/nu, p+du/nu+dv/nv, p+dv/nv], reg, hint, uv=((0, 1), (1, 1), (1, 0), (0, 0)))
def round_(b, cx, cz, r, y0, y1, reg, n=10, nv=1, r1=None, rot=0.):   # 둥근(여러 모) 기둥이나 원뿔의 옆면. reg는 이름이나 '면 번호 -> 이름' 함수, r1을 주면 위가 좁아집니다
    r1 = r if r1 is None else r1; P = lambda a, g: Vector((cx+math.sin(a)*(r+(r1-r)*g), y0+(y1-y0)*g, cz+math.cos(a)*(r+(r1-r)*g)))
    for s in range(n):
        a0, a1 = rot+s*2*math.pi/n, rot+(s+1)*2*math.pi/n; N0, N1 = Vector((math.sin(a0), (r-r1)/max(y1-y0, .01), math.cos(a0))), Vector((math.sin(a1), (r-r1)/max(y1-y0, .01), math.cos(a1)))
        for j in range(nv): b.quad([P(a0, j/nv), P(a1, j/nv), P(a1, (j+1)/nv), P(a0, (j+1)/nv)], reg(s) if callable(reg) else reg, [N0, N1, N1, N0])
def prism(b, cx, cz, hw, y0, y1, reg, nu, nv, hw1=None, sides=4, rot=0):   # 네모(또는 여러 모) 기둥의 옆면. hw1을 주면 위가 좁아집니다
    hw1 = hw if hw1 is None else hw1
    for s in range(sides):
        a0, a1 = rot+(s-.5)*2*math.pi/sides, rot+(s+.5)*2*math.pi/sides; k = 1/math.cos(math.pi/sides); P = lambda a, r, y: Vector((cx+math.sin(a)*r*k, y, cz+math.cos(a)*r*k)); am = (a0+a1)/2
        for i in range(nu):
            for j in range(nv):
                f0, f1, g0, g1 = i/nu, (i+1)/nu, j/nv, (j+1)/nv; L = lambda f, g: P(a0, hw+(hw1-hw)*g, y0+(y1-y0)*g).lerp(P(a1, hw+(hw1-hw)*g, y0+(y1-y0)*g), f)
                b.quad([L(f0, g0), L(f1, g0), L(f1, g1), L(f0, g1)], reg, None, ((0, 1), (1, 1), (1, 0), (0, 0))) if (L(f1, g0)-L(f0, g0)).cross(L(f0, g1)-L(f0, g0)).dot(Vector((math.sin(am), .0, math.cos(am)))) > 0 else b.quad([L(f1, g0), L(f0, g0), L(f0, g1), L(f1, g1)], reg, None, ((1, 1), (0, 1), (0, 0), (1, 0)))
def cap(b, cx, cz, hw, y, reg='stone', up=1):
    b.face([(cx-hw, y, cz+hw), (cx+hw, y, cz+hw), (cx+hw, y, cz-hw), (cx-hw, y, cz-hw)], reg, (0, up, 0))
RAY = [(lambda r, a: (r*math.cos(a), r*math.sin(a), math.sqrt(1-r*r)))(math.sqrt((i+.5)/40), i*2.39996) for i in range(40)]
def bake(b, suns, ground=True, far=9.):   # 그늘과 햇빛
    v = b.v+[Vector(p) for p in ((-300, 0, -300), (-300, 0, 300), (300, 0, 300), (300, 0, -300))]; T = BVHTree.FromPolygons(v, b.f+[tuple(range(len(b.v), len(b.v)+4))]); C, memo = [], {}
    cen = {}
    for f in b.f:
        c = sum((b.v[i] for i in f), Vector())/4
        for i in f: cen[i] = c
    for i, (p, n) in enumerate(zip(b.v, b.n)):
        k = (*(round(q, 2) for q in p), *(round(q, 1) for q in n))
        if k not in memo:
            o = p.lerp(cen[i], .06)+n*.03; t = n.cross(Vector((0, 1, 0)) if abs(n.y) < .9 else Vector((1, 0, 0))).normalized(); u = n.cross(t); h = 0
            for a, c, z in RAY: q = T.ray_cast(o, t*a+u*c+n*z, far); h += 0 if q[0] is None else 1-q[3]/far*.8
            s = [sum(T.ray_cast(o, (S+Vector((random.uniform(-.02,.02), random.uniform(-.02,.02), random.uniform(-.02,.02)))).normalized())[0] is None for _ in range(4))/4 for S in suns]; memo[k] = (1-h/40, *s)
        C.append(memo[k])
    return C
def rotY(v, a): return Vector((v.x*math.cos(a)+v.z*math.sin(a), v.y, -v.x*math.sin(a)+v.z*math.cos(a)))
M = None
def start():
    global M; bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from texmat import texmat; M = texmat('build')
def emit(name, b, suns, far=9., flat=None, lift=0., glow=None):   # glow(자리, 법선, 그늘) -> 0~1: 밤 장면의 조명 밝기를 파랑 칸에 넣습니다   # lift: 그늘을 덜 어둡게(0~1). 흐린 날이나 눈 오는 장면에 씁니다   # flat=(그늘, 햇빛): 굽지 않고 같은 값을 줍니다(비치는 격자처럼 굽기가 맞지 않는 것)
    C = [(flat[0]*(.8+.2*min(1, max(0, n.y+.6))), flat[1], flat[1]) for n in b.n] if flat else [(lift+(1-lift)*c[0], *c[1:]) for c in bake(b, suns, far=far)];
    if glow: C = [(c[0], c[1], glow(p, n, c[0])) for c, p, n in zip(C, b.v, b.n)]
    me = bpy.data.meshes.new(name); Z = lambda p: (p.x, -p.z, p.y); me.from_pydata([Z(p) for p in b.v], [], b.f); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: t = b.t[l.vertex_index]; uv.data[l.index].uv = (t[0], 1-t[1])
    ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(C): ca.data[i].color = (c[0], c[1], c[2] if len(c) > 2 else 1, 1)
    me.normals_split_custom_set_from_vertices([Z(n) for n in b.n]); me.materials.append(M); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); print(name, len(b.f)*2, '삼각형')
def save(path): bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_yup=True)
