#!/bin/sh
# 블렌더 모델과 그림을 모두 다시 만듭니다. 필요: pip install bpy opencv-python pillow, npm i gltfpack, node server.js용 브라우저(playwright)
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); W=../models/world; mkdir -p $W; PACK=${PACK:-npx gltfpack}
python3 kr/atlas.py $W; python3 ground.py $W; python3 kr/palace.py $T; python3 trees.py $T; python3 crowd_dump.py .. $T/c.json; python3 crowd.py $T/c.json $T
O=$(cd $W && pwd); $PACK -i $T/kr_raw.glb -o $O/kr.glb -cc -kn -vtf -vp 14 -vc 7; $PACK -i $T/trees_raw.glb -o $O/trees.glb -cc -kn -kv -vtf -vp 12; $PACK -i $T/crowd_raw.glb -o $O/crowd.glb -cc -kn -kv -vtf -vp 11 -vc 3
# 그리스, 이탈리아, 중국(공용 도구 blib.py)과 지중해 나무
python3 gr/atlas.py $W; python3 it/atlas.py $W; python3 cn/atlas.py $W; python3 gr/parthenon.py $T; python3 it/colosseum.py $T; python3 cn/wall.py $T; python3 trees2.py $T
for c in gr it cn; do $PACK -i $T/${c}_raw.glb -o $O/$c.glb -cc -kn -vtf -vp 14 -vc 7; done; $PACK -i $T/trees2_raw.glb -o $O/trees2.glb -cc -kn -kv -vtf -vp 12; ls -la $O
