#!/bin/sh
# 블렌더 모델과 그림을 모두 다시 만듭니다. 필요: pip install bpy opencv-python pillow, npm i gltfpack, node server.js용 브라우저(playwright)
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); W=../models/world; mkdir -p $W; PACK=${PACK:-npx gltfpack}
python3 kr/atlas.py $W; python3 ground.py $W; python3 kr/palace.py $T; python3 trees.py $T; python3 crowd_dump.py .. $T/c.json; python3 crowd.py $T/c.json $T
O=$(cd $W && pwd); $PACK -i $T/kr_raw.glb -o $O/kr.glb -cc -kn -vtf -vp 14 -vc 7; $PACK -i $T/trees_raw.glb -o $O/trees.glb -cc -kn -kv -vtf -vp 12; $PACK -i $T/crowd_raw.glb -o $O/crowd.glb -cc -kn -kv -vtf -vp 11 -vc 3
# 그리스, 이탈리아, 중국(공용 도구 blib.py)과 지중해 나무
python3 gr/atlas.py $W; python3 it/atlas.py $W; python3 cn/atlas.py $W; python3 gr/parthenon.py $T; python3 it/colosseum.py $T; python3 cn/wall.py $T; python3 trees2.py $T
for c in gr it cn; do $PACK -i $T/${c}_raw.glb -o $O/$c.glb -cc -kn -vtf -vp 14 -vc 7; done; $PACK -i $T/trees2_raw.glb -o $O/trees2.glb -cc -kn -kv -vtf -vp 12
# 프랑스(건물 fr, 에펠탑 fr2)와 다듬은 가로수·전나무(trees3)
python3 fr/atlas.py $W; python3 fr/paris.py $T; python3 trees3.py $T
for c in fr fr2; do $PACK -i $T/${c}_raw.glb -o $O/$c.glb -cc -kn -vtf -vp 14 -vc 7; done; $PACK -i $T/trees3_raw.glb -o $O/trees3.glb -cc -kn -kv -vtf -vp 12
# 영국(국회의사당, 빅벤, 다리)
python3 gb/atlas.py $W; python3 gb/westminster.py $T; $PACK -i $T/gb_raw.glb -o $O/gb.glb -cc -kn -vtf -vp 14 -vc 7
# 러시아(성 바실리 대성당, 성벽과 탑, 긴 상가 건물)
python3 ru/atlas.py $W; python3 ru/basil.py $T; $PACK -i $T/ru_raw.glb -o $O/ru.glb -cc -kn -vtf -vp 14 -vc 7
# 독일(노이슈반슈타인성, 오두막), 헝가리(국회의사당, 세체니 다리, 강변 축대), 인도네시아(보로부두르, 종 모양 탑)와 열대 나무(trees4)
python3 de/atlas.py $W; python3 hu/atlas.py $W; python3 id/atlas.py $W; python3 de/castle.py $T; python3 hu/parliament.py $T; python3 id/borobudur.py $T; python3 trees4.py $T
for c in de hu id; do $PACK -i $T/${c}_raw.glb -o $O/$c.glb -cc -kn -vtf -vp 14 -vc 7; done; $PACK -i $T/trees4_raw.glb -o $O/trees4.glb -cc -kn -kv -vtf -vp 12
# 말레이시아(쌍둥이 빌딩, 둘레 건물, 연못), 브라질(그리스도상, 해변 건물), 케냐(동물, 흰개미집, 바위), 호주(오페라하우스, 하버 브리지와 철골 au2)와 아카시아(trees5)
for c in my br ke au; do python3 $c/atlas.py $W; done; python3 my/towers.py $T; python3 br/rio.py $T; python3 ke/savanna.py $T; python3 au/sydney.py $T; python3 trees5.py $T
for c in my br ke au au2; do $PACK -i $T/${c}_raw.glb -o $O/$c.glb -cc -kn -vtf -vp 14 -vc 7; done; $PACK -i $T/trees5_raw.glb -o $O/trees5.glb -cc -kn -kv -vtf -vp 12; ls -la $O
