# 관중 모델 줄이기: python3 crowd.py <crowd.json> <저장할 폴더>. 색: 빨강=웃옷, 초록=피부, 파랑=머리카락, 검정=바지
import bpy, sys, json
from mathutils import Vector
D = json.load(open(sys.argv[1])); bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from texmat import texmat; mt = texmat('c'); Z = lambda p: Vector((p[0], -p[2], p[1]))
def obj(name, v, f, cols, F=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(cols): ca.data[i].color = (*c, 1)
    uv = me.uv_layers.new(name='UVMap')   # 얼굴 좌표(미터): 게임에서 눈썹과 눈을 그립니다
    for l in me.loops: uv.data[l.index].uv = (F[l.vertex_index][0], 1-F[l.vertex_index][1]) if F else (0, 10)
    return o
def dec(o, n):
    bpy.context.view_layer.objects.active = o; [x.select_set(x is o) for x in bpy.data.objects]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.004); bpy.ops.object.mode_set(mode='OBJECT'); t = sum(len(p.vertices)-2 for p in o.data.polygons)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n/max(1, t)); bpy.ops.object.modifier_apply(modifier='d'); o.data.shade_smooth()
for n, d in D.items():
    hd, F, U = Vector(d['hd']), Vector(d['f']), Vector(d['u']); S = F.cross(U); fem = n[-1] == '1'; obs = []
    for L in d['L']:
        P = [Vector(L['P'][i:i+3]) for i in range(0, len(L['P']), 3)]; I = [L['I'][i:i+3] for i in range(0, len(L['I']), 3)]
        if L['kind'] == 'skin':
            loc = [((p-hd).dot(S), (p-hd).dot(U), (p-hd).dot(F)) for p in P]; ishead = [q[1] > -.015 and abs(q[0]) < .14 and abs(q[2]) < .2 for q in loc]; cols = []
            top = max(q[1] for q, h in zip(loc, ishead) if h); 
            for i, (q, h) in enumerate(zip(loc, ishead)):
                y = q[1]/top; hair = h and ((q[2] < .02+.09*max(0, y-.55) and y > (.12 if fem else .3)) or y > .84); 
                if hair: c = (P[i]-(hd+U*top*.55)); P[i] = P[i]+c.normalized()*(.026 if fem else .014)
                cols.append((0, 0, 1) if hair else (0, 1, 0))
            H = [t for t in I if all(ishead[k] for k in t)]; Bd = [t for t in I if not all(ishead[k] for k in t)]
            for nm, tri, cnt in (('h', H, 270), ('b', Bd, 100)):
                mp = {}; [mp.setdefault(k, len(mp)) for t in tri for k in t]; ks = list(mp); o = obj(n+nm, [Z(P[k]) for k in ks], [[mp[k] for k in t] for t in tri], [cols[k] for k in ks], [(loc[k][0], loc[k][1]-.055) if loc[k][2] > .02 else (.3, 0) for k in ks] if nm == 'h' else None); dec(o, cnt); obs.append(o)
            if fem:   # 긴 머리
                bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6); o = bpy.context.object
                for v in o.data.vertices: q = v.co.copy(); p = hd+U*(-.005+q.z*.17)+F*(-.055+q.y*-.052)+S*(q.x*(.1-.015*q.z)); v.co = Z(p)
                ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); [setattr(x, 'color', (0, 0, 1, 1)) for x in ca.data]; o.data.uv_layers[0].name = 'UVMap'; [setattr(x, 'uv', (0, 10)) for x in o.data.uv_layers[0].data]; o.data.shade_smooth(); obs.append(o)
        else:
            cols = [(0, 0, 0) if L['kind'] == 'shoe' or L['pt'][i] > .5 else (1, 0, 0) for i in range(len(P))]; o = obj(n+L['kind'], [Z(p) for p in P], I, cols); dec(o, 44 if L['kind'] == 'shoe' else 240); obs.append(o)
    [x.select_set(x in obs) for x in bpy.data.objects]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = n; o.data.materials.clear(); o.data.materials.append(mt)
    o.data.color_attributes.active_color_index = 0; print(n, sum(len(p.vertices)-2 for p in o.data.polygons), [a.name for a in o.data.color_attributes])
bpy.ops.export_scene.gltf(filepath=sys.argv[2]+'/crowd_raw.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
