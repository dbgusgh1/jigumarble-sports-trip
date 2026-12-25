# 우산 모양 아카시아(높이 1인 모델): acacia0(넓게 퍼진 것), acacia1(조금 기운 것). 케냐에서 씁니다. python3 trees5.py <저장할 폴더>
import sys, os, math, random
src = open(os.path.dirname(os.path.abspath(__file__))+'/trees.py', encoding='utf8').read(); exec(src[:src.index('for n, f in ((')])   # trees.py의 도구(M, tube, pad, emit)를 그대로 씁니다
def acacia(seed, lean):   # 짧은 줄기가 여러 갈래로 갈라져 옆으로 뻗고, 그 끝에 납작하고 넓은 잎 지붕이 얹힌 모양
    R = random.Random(seed); b, l = M(), M(); P = [Vector((0, -.03, 0))]; n = 5
    for i in range(1, n+1): t = i/n; P.append(Vector((lean*.12*t*t+R.uniform(-.01, .01), .42*t, R.uniform(-.012, .012))))
    tube(b, P, [.05, .042, .037, .033, .03, .028], 7); fork = P[-1]; tips = []; K = 6
    for k in range(K):
        a = k*2*math.pi/K+R.uniform(-.3, .3); rr = R.uniform(.34, .56); tip = Vector((lean*.12+math.cos(a)*rr, R.uniform(.78, .88), math.sin(a)*rr)); q = [fork.copy()]
        for j in range(1, 5): t = j/4; q.append(fork.lerp(tip, t)+Vector((0, .1*math.sin(t*math.pi)-.05*t*t*0, 0))+Vector((R.uniform(-.02, .02), 0, R.uniform(-.02, .02))))
        tube(b, q, [.026, .02, .015, .011, .007], 5); tips.append(q[-1]); tips.append(q[3])
        for s in (-1, 1):   # 잔가지
            a2 = a+s*R.uniform(.5, .9); t2 = q[3]+Vector((math.cos(a2)*.2, R.uniform(.04, .1), math.sin(a2)*.2)); tube(b, [q[3], q[3].lerp(t2, .5)+Vector((0, .02, 0)), t2], [.01, .007, .004], 4); tips.append(t2)
    cen = Vector((lean*.12, .7, 0)); jobs = [(t+Vector((0, .05, 0)), R.uniform(.15, .2), 9) for t in tips]
    for _ in range(26): a = R.uniform(0, 6.283); rr = .6*math.sqrt(R.random()); jobs.append((Vector((lean*.12+math.cos(a)*rr, R.uniform(.86, .95)-.1*rr*rr, math.sin(a)*rr)), R.uniform(.13, .18), 7))
    R.shuffle(jobs)   # 잎 뭉치를 섞어 넣어, 멀리서 잎을 줄여 그려도 한쪽만 잘리지 않습니다
    for c, r, cnt in jobs: pad(l, c, r, cnt, .05, 1, R, .28, cen)
    return b, l
for n, f in (('acacia0', acacia(3, .2)), ('acacia1', acacia(8, 1.))): emit(n+'_b', f[0]); emit(n+'_l', f[1])
bpy.ops.export_scene.gltf(filepath=out+'/trees5_raw.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
