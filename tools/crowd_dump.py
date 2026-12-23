# 게임 속 사람을 앉은 자세와 일어나 환호하는 자세로 굳혀 자료로 뽑습니다(crowd.py가 씁니다)
import subprocess, time, sys, json
from playwright.sync_api import sync_playwright
R = sys.argv[1]; sv = subprocess.Popen(['node', R+'/server.js', '8151'], stdout=subprocess.DEVNULL); time.sleep(1)
HT = '''<canvas id="view"></canvas><script type="importmap">{"imports":{"three":"/vendor/three.module.min.js"}}</script><script type="module">
import {T} from '/js/world.js';import {human,pose} from '/js/body.js';
const sit=(a,b)=>({y:.55,hip:[.0],sp:[.1+a*.1,b*.15],nk:[.02,b*.3],thL:[-1.5,0,.1+a*.06],thR:[-1.5,0,-.1-b*.05],knL:[1.42],knR:[1.5],shL:[-.62,0,.16],elL:[-.75,0,0],shR:[-.62,0,-.16],elR:[-.75]});
const clap=a=>({y:.92,sp:[-.08],nk:[-.12],thL:[0,0,.08],thR:[-.05,0,-.08],knR:[.08],shL:[a?-2.75:-1.2,0,a?.35:.25],elL:[a?-.3:-1.5],shR:[a?-2.6:-1.2,0,a?-.4:-.25],elR:[a?-.45:-1.5]});
const out={};const v=new T.Vector3();
const dump=(n,o,p)=>{const h=human({...o,lo:1,shoe:0x333333});pose(h,p,1);h.updateMatrixWorld(true);const L=[];h.traverse(m=>{if(!m.isMesh)return;const g=m.geometry,q=g.attributes.position,I=g.index.array,P=[],pt=g.attributes.pt?[...g.attributes.pt.array]:null;const kind=m.isSkinnedMesh?(m===h.skin?'skin':g.attributes.pt?'cloth':'shoe'):'x';if(kind==='x')return;const map={},ix=[],pp=[];for(const i of I){if(map[i]===undefined){map[i]=P.length/3;v.fromBufferAttribute(q,i);if(m.isSkinnedMesh)m.applyBoneTransform(i,v);v.applyMatrix4(m.matrixWorld);P.push(+v.x.toFixed(4),+v.y.toFixed(4),+v.z.toFixed(4));if(pt)pp.push(pt[i])}ix.push(map[i])}L.push({kind,P,I:ix,pt:pp})});const w=new T.Vector3().setFromMatrixPosition(h.J.hd.matrixWorld),f=new T.Vector3(0,0,1).transformDirection(h.J.hd.matrixWorld),u=new T.Vector3(0,1,0).transformDirection(h.J.hd.matrixWorld);out[n]={L,hd:w.toArray(),f:f.toArray(),u:u.toArray()}};
const m={skin:0xe0b08a,hair:0x1a1412,style:'short',sleeve:.45},f={...m,style:'long'};
dump('sit0',m,sit(0,1));dump('sit1',f,sit(1,-1));dump('up0',m,clap(1));dump('up1',f,clap(1));window.out=out</script>'''
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader']); g = b.new_page(); g.on('pageerror', lambda e: print('ERR', e)); g.route('**/t.html', lambda r: r.fulfill(body=HT, content_type='text/html')); g.goto('http://127.0.0.1:8151/t.html'); g.wait_for_function('window.out', timeout=60000); json.dump(g.evaluate('out'), open(sys.argv[2], 'w'))
finally: sv.terminate()
