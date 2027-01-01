// 3D 엔진: 하늘, 구름, 물, 재질, 나무, 산, 사람
import * as T from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
import { EffectComposer } from '../vendor/EffectComposer.js';
import { RenderPass } from '../vendor/RenderPass.js';
import { UnrealBloomPass } from '../vendor/UnrealBloomPass.js';
import { OutputPass } from '../vendor/OutputPass.js';
export { T };
export const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
export const sm = (a, b, v) => { const t = cl((v - a) / (b - a)); return t * t * (3 - 2 * t) };
let seed = 5; export const setSeed = s => seed = s, rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 };
const h2 = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s) };
export const vn = (x, z) => { const i = Math.floor(x), j = Math.floor(z), u = sm(0, 1, x - i), v = sm(0, 1, z - j); return lerp(lerp(h2(i, j), h2(i + 1, j), u), lerp(h2(i, j + 1), h2(i + 1, j + 1), u), v) };
export const fbm = (x, z, o = 5) => { let s = 0, a = .5; while (o--) { s += a * vn(x, z); x = x * 2.03 + 17; z = z * 2.03 + 9; a *= .5 } return s };

/* ── 렌더러 ── */
export const ren = new T.WebGLRenderer({ canvas: document.getElementById('view'), antialias: true, powerPreference: 'high-performance' });
ren.toneMapping = T.ACESFilmicToneMapping; ren.shadowMap.enabled = true; ren.shadowMap.type = T.PCFSoftShadowMap;
export const cam = new T.PerspectiveCamera(50, 1, .1, 6000);
export const Q = { high: true, time: { value: 0 } };
let comp = null, rp, bloom; const GR = { value: new T.Vector3() }; // 색 보정: 대비, 채도, 가장자리 어둡기(장면마다 userData.grade)
export function size() {
  const w = innerWidth, h = innerHeight; ren.setPixelRatio(Math.min(devicePixelRatio || 1, Q.high ? 1.6 : .85)); ren.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  if (comp) { comp.dispose(); comp = null }
  if (Q.high) { const p = ren.getPixelRatio(); comp = new EffectComposer(ren, new T.WebGLRenderTarget(w * p, h * p, { type: T.HalfFloatType, samples: 4 })); comp.setPixelRatio(p); comp.setSize(w, h); comp.addPass(rp = new RenderPass(new T.Scene(), cam)); comp.addPass(bloom = new UnrealBloomPass(new T.Vector2(w / 2, h / 2), .16, .5, 1)); const op = new OutputPass(); op.material.uniforms.gr = GR; op.material.fragmentShader = op.material.fragmentShader.replace('void main()', 'uniform vec3 gr;\nvoid main()').replace(/\}\s*$/, `vec3 c=clamp(gl_FragColor.rgb,0.,1.);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.+gr.y);c=mix(c,c*c*(3.-2.*c),gr.x);c+=gr.x*.05*(vec3(1.,.86,.62)*l-vec3(.45,.6,.75)*(1.-l)*.35);vec2 q=vUv-.5;c*=1.-gr.z*smoothstep(.25,.95,dot(q,q)*2.4);gl_FragColor.rgb=clamp(c,0.,1.);}`); comp.addPass(op) }
}
export function quality(h) { Q.high = h; ren.shadowMap.enabled = h; size() }
export function render(scene) { if (comp) { rp.scene = scene; bloom.strength = scene.userData.bloom ?? .16; GR.value.fromArray(scene.userData.grade || [0, 0, 0]); comp.render() } else ren.render(scene, cam) }
addEventListener('resize', size);

/* ── 셰이더 공통 잡음 ── */
export const NOISE = `
float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vnoise(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vnoise(p);p=p*2.03+7.1;a*=.5;}return s;}
float fbm6(vec3 p){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*vnoise(p);p=p*2.07+7.1;a*=.5;}return s;}`;

/* ── 재질: 세상 좌표로 무늬를 입혀 이미지 없이도 질감이 납니다 ── */
const cache = {};
const PAT = {
  plain: `float n=fbm(p*uS);diffuseColor.rgb*=.86+.28*n;hg=n*.02;`,
  fine: `float n=vnoise(p*uS*22.);diffuseColor.rgb*=.95+.1*n;hg=n*.0015;`,
  brick: `vec2 b=q/vec2(1.1,.42)/uS;b.x+=.5*mod(floor(b.y),2.);vec2 f=fract(b),e=smoothstep(vec2(0.),vec2(.05,.12),f)*smoothstep(vec2(0.),vec2(.05,.12),1.-f);float m=e.x*e.y,n=fbm(p*1.7);diffuseColor.rgb*=mix(.55,1.,m)*(.76+.3*h13(vec3(floor(b),3.))+.22*n);hg=m*.05+n*.04;`,
  window: `vec2 b=q/vec2(1.9,3.1)/uS;vec2 c=floor(b),f=fract(b);float w=step(.24,f.x)*step(f.x,.76)*step(.2,f.y)*step(f.y,.78)*step(abs(wn.y),.5);float fr=w*(step(abs(f.x-.5),.03)+step(abs(f.y-.55),.02));float n=fbm(p*.7);diffuseColor.rgb*=.85+.28*n;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.05,.07,.1),w*(1.-.6*min(fr,1.)));rgh=mix(rgh,.12,w);hg=(1.-w)*.06+step(.94,f.y)*.05;lit=vec3(1.,.72,.38)*w*step(.35,h13(vec3(c,7.)))*uL;`,
  roof: `float u=abs(wn.x)>abs(wn.z)?p.z:p.x,v=abs(wn.x)>abs(wn.z)?p.x:p.z;float r=abs(sin(u*uS*5.)),k=fract(v*uS*1.6);diffuseColor.rgb*=.5+.5*r;diffuseColor.rgb*=.82+.25*k+.2*vnoise(p*2.);hg=r*.06+k*.02;`,
  plank: `float k=q.x/(.24*uS),f=fract(k);float g=smoothstep(0.,.05,f)*smoothstep(0.,.05,1.-f),n=fbm(vec3(q.x*9.,q.y*.8,1.)*2.);diffuseColor.rgb*=mix(.35,1.,g)*(.72+.28*h13(vec3(floor(k),1.,2.))+.35*n-.1);hg=g*.02+n*.01;`,
  tile: `vec2 f=fract(q/uS);vec2 e=smoothstep(vec2(0.),vec2(.03),f)*smoothstep(vec2(0.),vec2(.03),1.-f);float m=e.x*e.y,n=fbm(p*1.3);diffuseColor.rgb*=mix(.6,1.,m)*(.86+.2*h13(vec3(floor(q/uS),5.))*n+.12*n);hg=m*.02;rgh*=.85+.4*n;`,
  grass: `float a=fbm(p*.09),b=fbm(p*1.1),c=vnoise(vec3(p.x*34.,0.,p.z*13.)),d=vnoise(vec3(p.x*15.,1.,p.z*37.));diffuseColor.rgb*=vec3(.62+.75*a,.66+.62*a,.7+.3*a)*(.7+.5*b)*(.6+.36*c+.42*d);hg=(c+d)*.03;diffuseColor.rgb=mix(vec3(dot(diffuseColor.rgb,vec3(.3,.59,.11))),diffuseColor.rgb,.74)*1.1;`,
  mow: `float c=vnoise(vec3(p.x*40.,0.,p.z*16.)),b=fbm(p*.8),s=step(.5,fract(p.z/uS));diffuseColor.rgb*=(.84+.24*s)*(.72+.42*c)*(.85+.3*b);hg=c*.02;diffuseColor.rgb=mix(vec3(dot(diffuseColor.rgb,vec3(.3,.59,.11))),diffuseColor.rgb,.72)*1.15;`,
  sand: `float r=sin(p.x*2.+p.z*7.+fbm(p*.7)*9.)*.5+.5,n=vnoise(p*55.),b=fbm(p*.14);diffuseColor.rgb*=(.84+.1*r)*(.85+.2*n)*(.8+.42*b);hg=r*.025+n*.006;`,
  snow: `float n=fbm(p*.5),g=vnoise(p*70.);diffuseColor.rgb*=.86+.2*n;diffuseColor.rgb+=step(.985,g)*.25;hg=n*.16;`,
  road: `float n=vnoise(p*48.),b=fbm(p*.4);diffuseColor.rgb*=(.7+.42*n)*(.78+.42*b);hg=n*.01;rgh=.78+.2*n;`,
  rock: `float n=fbm6(p*uS*.5),s=fbm(vec3(p.x*.2,p.y*2.2,p.z*.2)*uS);diffuseColor.rgb*=.5+.6*n+.42*s;hg=(n+s*.5)*.5/uS;`,
  leaf: `float n=vnoise(p*1.7);diffuseColor.rgb*=.62+.7*n;`,
  cloth: `float n=fbm(p*vec3(2.6,1.1,2.6)),k=vnoise(p*60.);diffuseColor.rgb*=.8+.32*n+.08*k;hg=n*.02+k*.0006;`,
  hair: `float n=vnoise(p*vec3(60.,7.,60.)),k=fbm(p*8.);diffuseColor.rgb*=.55+.7*n+.3*k;hg=n*.004;rgh=.38+.3*n;`,
  mesh: `vec2 u=abs(fract(p.xy*30.)-.5);float g=step(.36,max(u.x,u.y));diffuseColor.rgb*=.35+1.1*g;hg=g*.002;`,
  vest: `vec2 u=vec2(atan(p.x,p.z)*1.6,p.y*1.15);vec2 f=abs(fract(u*1.15)-.5);float e=smoothstep(.5,.43,max(f.x,f.y));float dot_=length((p.xy-vec2(0.,.62))*vec2(1.,1.))*step(0.,p.z);diffuseColor.rgb*=.72+.32*e;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.92),smoothstep(.25,.235,dot_)*smoothstep(.19,.205,dot_));hg=e*.012;`,
  gear: `float n=vnoise(p*46.),X=abs(p.x);float ln=smoothstep(.012,.004,abs(X-.085-.05*p.y));ln=max(ln,smoothstep(.012,.004,abs(p.y-.1+X*.35))*step(.1,X));vec2 v=vec2(abs(fract(p.z*5.5)-.5)/5.5,p.y-.3);float vt=smoothstep(.02,.014,length(v*vec2(1.,.45)))*step(X,.07);float ear=smoothstep(.035,.028,length(vec2(p.y+.035,p.z+.01)))*step(.24,X);float d=max(max(ln*.6,vt),ear);diffuseColor.rgb*=(.94+.1*n)*mix(1.,.28,d);hg=n*.0006-d*.012;rgh=.5+.15*n;`,
  wave: `float n=fbm(p*2.);diffuseColor.rgb*=.9+.2*n;`
};
export function mat(kind = 'plain', color = 0xffffff, o = {}) {
  const key = kind + color + JSON.stringify(o); if (cache[key]) return cache[key];
  const { s = 1, lit = 0, local = false, r = .85, m = 0, v = false, bump = 1, ...x } = o;
  const M = new T.MeshStandardMaterial({ color, roughness: r, metalness: m, vertexColors: v, ...x });
  M.onBeforeCompile = f => {
    f.uniforms.uS = { value: s }; f.uniforms.uL = { value: lit };
    f.vertexShader = 'varying vec3 vWp;varying vec3 vWn;\n' + f.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 w4=vec4(transformed,1.);vec3 n4=objectNormal;
      #ifdef USE_INSTANCING
      w4=instanceMatrix*w4;n4=mat3(instanceMatrix)*n4;
      #endif
      ${local ? 'vWp=transformed*3.;vWn=objectNormal;' : 'vWp=(modelMatrix*w4).xyz;vWn=normalize(mat3(modelMatrix)*n4);'}`);
    f.fragmentShader = 'uniform float uS,uL;varying vec3 vWp;varying vec3 vWn;\n' + NOISE + '\n' + f.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec3 p=vWp,wn=normalize(vWn);vec2 q=abs(wn.y)>.7?p.xz:(abs(wn.x)>abs(wn.z)?p.zy:p.xy);float hg=0.,rgh=roughness;vec3 lit=vec3(0.);{${PAT[kind]}}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(rgh,.04,1.);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        {float fade=${bump.toFixed(2)}*smoothstep(90.,8.,length(vViewPosition));vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 g=sign(dt)*(dFdx(hg)*r1+dFdy(hg)*r2);normal=normalize(max(abs(dt),1e-9)*normal-fade*g);}`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=lit;');
  };
  M.customProgramCacheKey = () => kind + local + bump; return cache[key] = M;
}
export const glow = (c, i = 1) => cache['g' + c + i] || (cache['g' + c + i] = new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i) }));

/* ── 하늘 ── */
const skyM = new T.ShaderMaterial({
  side: T.BackSide, depthWrite: false, uniforms: { sun: { value: new T.Vector3() }, z: { value: new T.Color() }, h: { value: new T.Color() }, sc: { value: new T.Color() }, cv: { value: .5 }, sd: { value: 1 }, nt: { value: 0 } },
  vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: NOISE + `varying vec3 d;uniform vec3 sun,z,h,sc;uniform float cv,sd,nt;
  float dens(vec2 p){float b=fbm6(vec3(p,sd)),e=fbm(vec3(p*5.,sd+4.));return smoothstep(1.-cv,1.-cv+.24,b*1.25+e*.17-.05);}
  void main(){vec3 v=normalize(d);float y=max(v.y,0.),mu=max(dot(v,sun),0.);
   vec3 c=mix(h,z,1.-exp(-y*4.2));c+=sc*(pow(mu,5.)*.16+pow(mu,32.)*.3+pow(mu,300.)*1.2)*(1.-nt);c+=sc*smoothstep(.99955,.9998,mu)*28.;
   if(nt>0.){float s=h13(floor(v*230.));c+=step(.9985,s)*nt*y*1.4;}
   if(v.y>.012){vec2 p=v.xz/(v.y+.09)*.85;float a=dens(p);if(a>0.){vec2 l=normalize(sun.xz+1e-4)*.12;float s1=dens(p+l),s2=dens(p+l*2.6);float sh=exp(-(a*.45+s1*.9+s2*.7));
     vec3 dark=mix(z,h,.7)*.8,lt=mix(vec3(1.),sc,.55)*(1.05-.72*nt);vec3 cc=mix(dark,lt,sh*.85+.26);cc+=sc*pow(mu,7.)*(1.-a)*1.3;
     c=mix(c,cc,a*smoothstep(.012,.13,v.y)*.96);}}
   float g=smoothstep(.0,-.12,v.y);c=mix(c,h*.55,g);gl_FragColor=vec4(c,1.);}`
});
const skyS = new T.Scene(); skyS.add(new T.Mesh(new T.SphereGeometry(50, 32, 24), skyM));
const pm = new T.PMREMGenerator(ren);
export const SKY = {
  day: { el: 48, az: 38, z: 0x2a6fc4, h: 0xb5d6ee, sc: 0xfff2dc, si: 3.6, cv: .5, fog: .0011, ex: .82 },
  morning: { el: 22, az: 55, z: 0x3f7cc0, h: 0xf0d6b8, sc: 0xffd9a3, si: 3.5, cv: .48, fog: .0016, ex: .85 },
  gold: { el: 12, az: -60, z: 0x3f6fb8, h: 0xffc896, sc: 0xffbd7c, si: 3.6, cv: .54, fog: .0017, ex: .88 },
  dusk: { el: 5, az: 150, z: 0x14265c, h: 0x8c6f86, sc: 0xffa878, si: .9, cv: .42, fog: .0011, ex: 1.05 },
  snow: { el: 26, az: 48, z: 0x3a79c2, h: 0xd9e6f0, sc: 0xfff0dd, si: 3.2, cv: .5, fog: .0016, ex: .74 },
  dry: { el: 36, az: 40, z: 0x3a80c9, h: 0xe9dcc0, sc: 0xffe9c4, si: 3.8, cv: .42, fog: .0010, ex: .8 }
};
export const G = { box: new T.BoxGeometry(1, 1, 1), sph: new T.SphereGeometry(1, 24, 16), cyl: new T.CylinderGeometry(1, 1, 1, 24), cone: new T.ConeGeometry(1, 1, 20), dome: new T.SphereGeometry(1, 28, 14, 0, 6.2832, 0, 1.5708), py: new T.ConeGeometry(.7071, 1, 4).rotateY(Math.PI / 4), tor: new T.TorusGeometry(1, .06, 8, 40), low: new T.IcosahedronGeometry(1, 1) };
const _m = new T.Matrix4(), _q = new T.Quaternion(), _e = new T.Euler(), _v = new T.Vector3(), _s = new T.Vector3();

export class Stage {
  constructor(sky = 'day', o = {}) {
    const S = this.sky = { ...SKY[sky], ...o }, sc = this.scene = new T.Scene(); this.bag = new Map(); this.upd = []; this.own = [];
    const el = S.el * Math.PI / 180, az = S.az * Math.PI / 180; this.dir = new T.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
    const u = skyM.uniforms; u.sun.value.copy(this.dir); u.z.value.set(S.z); u.h.value.set(S.h); u.sc.value.set(S.sc); u.cv.value = S.cv; u.sd.value = S.sd || 3.7; u.nt.value = S.nt || 0;
    this.cube = new T.WebGLCubeRenderTarget(Q.high ? 1024 : 512, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); new T.CubeCamera(.1, 100, this.cube).update(ren, skyS);
    this.env = pm.fromCubemap(this.cube.texture); sc.background = this.cube.texture; sc.environment = this.env.texture;
    sc.fog = new T.FogExp2(new T.Color(S.h).lerp(new T.Color(S.z), .18).multiplyScalar(.92), S.fog); ren.toneMappingExposure = S.ex; sc.userData.bloom = S.bloom;
    const L = this.sun = new T.DirectionalLight(S.sc, S.si); L.castShadow = true; L.shadow.mapSize.set(2048, 2048); L.shadow.bias = -.0004; L.shadow.normalBias = .05; this.shade(S.sh || 26); sc.add(L, L.target); this.follow(0, 0, 0);
    this.sprayInit();
  }
  shade(r) { Object.assign(this.sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 1, far: 260 }); this.sun.shadow.camera.updateProjectionMatrix() }
  follow(x, y, z) { this.sun.target.position.set(x, y, z); this.sun.position.set(x, y, z).addScaledVector(this.dir, 120) }
  // 멈춰 있는 물체는 재질별로 모아 한 번에 그립니다
  add(m, g, x = 0, y = 0, z = 0, sx = 1, sy = sx, sz = sx, rx = 0, ry = 0, rz = 0) {
    let c = (typeof g === 'string' ? G[g] : g).clone(); c.deleteAttribute('uv'); c.deleteAttribute('uv1'); if (!c.index) c.setIndex([...Array(c.attributes.position.count).keys()]);
    _m.compose(_v.set(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz)), _s.set(sx, sy, sz)); if (this.base) _m.premultiply(this.base); c.applyMatrix4(_m); const k = m.uuid; if (!this.bag.has(k)) this.bag.set(k, { m, l: [] }); this.bag.get(k).l.push(c)
  }
  at(x, y, z, ry = 0, s = 1, fn) { const o = this.base; this.base = new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(0, ry, 0)), new T.Vector3(s, s, s)); if (o) this.base.premultiply(o); fn(); this.base = o }
  obj(g, m, x = 0, y = 0, z = 0, sh = true) { const o = new T.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = sh; this.scene.add(o); this.own.push(g); return o }
  inst(g, m, list, sh = true) { const o = new T.InstancedMesh(g, m, list.length), c = new T.Color(); list.forEach((a, i) => { _m.compose(_v.set(a[0], a[1], a[2]), _q.setFromEuler(_e.set(a[7] || 0, a[6] || 0, a[8] || 0)), _s.set(a[3], a[4] ?? a[3], a[5] ?? a[3])); o.setMatrixAt(i, _m); if (a[9] !== undefined) o.setColorAt(i, c.set(a[9])) }); o.castShadow = sh; o.receiveShadow = true; o.frustumCulled = false; this.scene.add(o); return o }
  finish() { for (const { m, l } of this.bag.values()) { const g = mergeGeometries(l), o = new T.Mesh(g, m); o.castShadow = !m.transparent; o.receiveShadow = true; this.scene.add(o); this.own.push(g); l.forEach(x => x.dispose()) } this.bag.clear(); return this }
  /* 물보라, 눈가루, 불꽃 */
  sprayInit() {
    const n = 700, g = new T.BufferGeometry(); this.sp = { p: new Float32Array(n * 3), v: new Float32Array(n * 3), a: new Float32Array(n * 2), c: new Float32Array(n * 3), l: new Float32Array(n), L: new Float32Array(n), g: new Float32Array(n), A: new Float32Array(n), i: 0, n };
    g.setAttribute('position', new T.BufferAttribute(this.sp.p, 3)); g.setAttribute('a', new T.BufferAttribute(this.sp.a, 2)); g.setAttribute('c', new T.BufferAttribute(this.sp.c, 3));
    const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: 500 } }, vertexShader: 'attribute vec2 a;attribute vec3 c;varying vec3 vc;varying float o;uniform float k;void main(){vc=c;o=a.y;vec4 q=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*q;gl_PointSize=min(a.x*k/-q.z,220.);}', fragmentShader: NOISE + 'varying vec3 vc;varying float o;void main(){vec2 u=gl_PointCoord*2.-1.;float d=dot(u,u);float f=smoothstep(1.,.0,d)*(.45+.75*vnoise(vec3(gl_PointCoord*7.,vc.x*9.+o*2.)));gl_FragColor=vec4(vc,f*o);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.pt = new T.Points(g, m); this.pt.frustumCulled = false; this.pt.renderOrder = 5; this.scene.add(this.pt)
  }
  spray(x, y, z, o = {}) { const s = this.sp, { n = 6, v = [0, 2, 0], j = 1.5, size = .5, life = .8, g = 6, c = [1, 1, 1], a = .7 } = o; for (let q = 0; q < n; q++) { const i = s.i = (s.i + 1) % s.n; s.p.set([x + (Math.random() - .5) * j * .3, y + (Math.random() - .5) * j * .2, z + (Math.random() - .5) * j * .3], i * 3); s.v.set([v[0] + (Math.random() - .5) * j * 2, v[1] + (Math.random() - .3) * j * 1.6, v[2] + (Math.random() - .5) * j * 2], i * 3); s.a.set([size * (.6 + Math.random() * .8), a], i * 2); s.c.set(c, i * 3); s.l[i] = s.L[i] = life * (.6 + Math.random() * .7); s.g[i] = g; s.A[i] = a } }
  tick(dt) {
    Q.time.value += dt; const s = this.sp; for (let i = 0; i < s.n; i++)if (s.l[i] > 0) { s.l[i] -= dt; const k = i * 3; s.v[k + 1] -= s.g[i] * dt; for (let q = 0; q < 3; q++)s.p[k + q] += s.v[k + q] * dt; s.a[i * 2] *= 1 + dt * 1.1; s.a[i * 2 + 1] = s.A[i] * Math.max(0, s.l[i] / s.L[i]) } else s.a[i * 2 + 1] = 0;
    const g = this.pt.geometry.attributes; g.position.needsUpdate = g.a.needsUpdate = g.c.needsUpdate = true; this.pt.material.uniforms.k.value = innerHeight * ren.getPixelRatio() / (2 * Math.tan(cam.fov * Math.PI / 360)); for (const f of this.upd) f(dt, Q.time.value)
  }
  dispose() { this.cube.dispose(); this.env.dispose(); this.own.forEach(g => g.dispose()); this.pt.geometry.dispose(); this.sun.shadow.map?.dispose() }
}

/* ── 물 ── 반복되는 잔물결 법선 그림을 계산해 세 겹으로 흘립니다 */
let wt; function waveTex() {
  if (wt) return wt; const N = 256, h = new Float32Array(N * N), w = []; setSeed(11); for (let i = 0; i < 46; i++) { const a = rnd() * 6.283, k = 1 + Math.floor(rnd() * rnd() * 22), x = Math.round(Math.cos(a) * k), y = Math.round(Math.sin(a) * k); if (x || y) w.push([x, y, rnd() * 6.28, 1 / Math.hypot(x, y) ** 1.15]) }
  for (let j = 0; j < N; j++)for (let i = 0; i < N; i++) { let s = 0; for (const q of w) s += Math.sin((q[0] * i + q[1] * j) / N * 6.28318 + q[2]) * q[3]; h[j * N + i] = s } const d = new Uint8Array(N * N * 4); for (let j = 0; j < N; j++)for (let i = 0; i < N; i++) { const a = h[j * N + (i + 1) % N] - h[j * N + (i + N - 1) % N], b = h[((j + 1) % N) * N + i] - h[((j + N - 1) % N) * N + i], l = Math.hypot(a * 3, b * 3, 1); d.set([128 - a * 3 / l * 127, 128 - b * 3 / l * 127, 128 + 127 / l, cl(h[j * N + i] * .09 + .5) * 255], (j * N + i) * 4) }
  wt = new T.DataTexture(d, N, N); wt.wrapS = wt.wrapT = T.RepeatWrapping; wt.magFilter = T.LinearFilter; wt.minFilter = T.LinearMipmapLinearFilter; wt.generateMipmaps = true; wt.anisotropy = 8; wt.needsUpdate = true; return wt
}
export const WATER_FRAG = `uniform samplerCube env;uniform sampler2D wt;uniform vec3 sun,sc,deep,shal,fogC;uniform float t,rough,fogD,scale;uniform vec2 off;
 vec3 ripple(vec2 p,float k){vec2 a=texture2D(wt,p*.021*scale+vec2(t*.008,t*.011)).xy,b=texture2D(wt,p*.067*scale-vec2(t*.017,-t*.009)).xy,c=texture2D(wt,p*.23*scale+vec2(-t*.03,t*.041)).xy;vec2 n=((a-.5)*1.1+(b-.5)*.9+(c-.5)*.6*k)*rough;return normalize(vec3(n.x,1.,n.y));}
 vec3 shade(vec3 P,vec3 n,vec3 body,float gl){vec3 V=normalize(cameraPosition-P);float f=.02+.98*pow(clamp(1.-dot(n,V),0.,1.),5.);f=min(f,.85);vec3 R=reflect(-V,n);R.y=abs(R.y);vec3 r=textureLod(env,vec3(-R.x,R.yz),1.5).rgb;r=min(r,vec3(3.));
  vec3 H=normalize(V+sun);float s=pow(max(dot(n,H),0.),420.)*gl+pow(max(dot(n,H),0.),60.)*.12;return mix(body,r,f)+sc*s*3.2;}`;
export function water(st, { size = 1600, y = 0, deep = 0x04354a, shal = 0x1a8a96, rough = .55, scale = 1, x = 0, z = 0, w, d } = {}) {
  const u = { env: { value: st.cube.texture }, wt: { value: waveTex() }, sun: { value: st.dir }, sc: { value: new T.Color(st.sky.sc) }, deep: { value: new T.Color(deep) }, shal: { value: new T.Color(shal) }, fogC: { value: st.scene.fog.color }, fogD: { value: st.scene.fog.density }, t: Q.time, rough: { value: rough }, scale: { value: scale }, off: { value: new T.Vector2() } };
  const m = new T.ShaderMaterial({ uniforms: u, vertexShader: 'varying vec3 P;void main(){vec4 w=modelMatrix*vec4(position,1.);P=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: WATER_FRAG + `varying vec3 P;void main(){float d=length(cameraPosition-P);vec3 n=ripple(P.xz+off,smoothstep(120.,10.,d));n=normalize(mix(n,vec3(0,1,0),smoothstep(60.,900.,d)*.75));vec3 V=normalize(cameraPosition-P);vec3 b=mix(deep,shal,.25+.5*pow(max(V.y,0.),1.5)+.4*(n.x+n.z));vec3 c=shade(P,n,b,1.);c=mix(fogC,c,exp(-fogD*fogD*d*d));gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
  const g = new T.PlaneGeometry(w || size, d || size); g.rotateX(-Math.PI / 2); const o = new T.Mesh(g, m); o.position.set(x, y, z); st.scene.add(o); st.own.push(g); o.userData.u = u; return o
}

/* ── 지형, 산 ── */
export function ground(st, m, { size = 700, seg = 90, h = () => 0, x = 0, z = 0 } = {}) { const g = new T.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++)p.setY(i, h(p.getX(i) + x, p.getZ(i) + z)); g.computeVertexNormals(); const o = st.obj(g, m, x, 0, z); o.castShadow = false; return o }
export function mountains(st, { r0 = 260, r1 = 1100, h = 170, a0 = 0, a1 = 6.283, snow = 2, low = 0x51663b, mid = 0x6f6a5a, top = 0xf4f7fb, sd = 0, f = .006, y = -4, pow = 1.4 } = {}) {
  const A = 220, B = 46, g = new T.PlaneGeometry(1, 1, A, B), p = g.attributes.position, c = [], k = new T.Color(), L = new T.Color(low), M = new T.Color(mid), W = new T.Color(top), full = a1 - a0 > 6;
  for (let j = 0, i = 0; j <= B; j++)for (let q = 0; q <= A; q++, i++) { const a = lerp(a0, a1, q / A), t = j / B, r = lerp(r0, r1, t ** 1.3), x = Math.sin(a) * r, z = Math.cos(a) * r; let n = fbm(x * f + sd, z * f + sd * 2, 6); n = 1 - Math.abs(n * 2 - 1); const e = full ? 1 : sm(0, .08, q / A) * sm(1, .92, q / A), Y = y + h * Math.pow(n, pow) * sm(0, .55, t) * e * (1.15 - .5 * t) + 3 * fbm(x * .03, z * .03, 3); p.setXYZ(i, x, Y, z) }
  g.computeVertexNormals(); const N = g.attributes.normal; if (N.getY(5) < 0) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { const s = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = s } g.computeVertexNormals() }
  for (let i = 0; i < p.count; i++) { const Y = p.getY(i) / h, s = N.getY(i), n = vn(p.getX(i) * .05, p.getZ(i) * .05); k.copy(L).lerp(M, cl(sm(.15, .55, Y + n * .25 - .1) + sm(.82, .55, s))); k.lerp(W, sm(snow - .06, snow + .1, Y + n * .18) * sm(.35, .66, s)); c.push(k.r, k.g, k.b) }
  g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); g.deleteAttribute('uv'); const o = st.obj(g, mat('rock', 0xffffff, { v: true, s: .12, r: .95 })); o.castShadow = false; return o
}

/* ── 나무와 풀 ── */
let leafT; function leafTex() { if (leafT) return leafT; const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); setSeed(3); for (let i = 0; i < 120; i++) { const a = rnd() * 6.283, r = Math.sqrt(rnd()) * 54, g = 150 + rnd() * 105; x.save(); x.translate(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); x.rotate(rnd() * 6.28); x.fillStyle = `rgb(${g * .95},${g},${g * .8})`; x.beginPath(); x.ellipse(0, 0, 7 + rnd() * 4, 2.6 + rnd() * 1.4, 0, 0, 7); x.fill(); x.restore() } leafT = new T.CanvasTexture(c); leafT.colorSpace = T.SRGBColorSpace; return leafT }
let canopyG = {}; function canopy(kind) {
  if (canopyG[kind]) return canopyG[kind]; const v = [], n = [], u = [], ix = []; setSeed(kind.length * 7 + 1); const N = kind === 'fir' ? 230 : 190, d = new T.Vector3(), r = new T.Vector3(), w = new T.Vector3();
  for (let i = 0; i < N; i++) { let c, s; if (kind === 'fir') { const h = rnd(), a = rnd() * 6.283, R = (1 - h) * (.75 + .25 * ((h * 9) % 1)) * .42; c = [Math.cos(a) * R, h, Math.sin(a) * R]; s = .13 + .12 * (1 - h); d.set(Math.cos(a), .5, Math.sin(a)) } else { d.set(rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1); const l = d.length() || 1; d.multiplyScalar((.55 + .45 * rnd()) / l); const b = kind === 'flat' ? [1.5, .2, 1.5] : [1, .82, 1]; const lob = 1 + .2 * Math.sin(d.x * 6) * Math.cos(d.z * 5); c = [d.x * b[0] * lob, d.y * b[1] * lob, d.z * b[2] * lob]; s = kind === 'flat' ? .3 : .34; d.y += .25 }
    d.normalize(); r.set(rnd() - .5, rnd() - .5, rnd() - .5).normalize(); w.crossVectors(r, d.clone().add(new T.Vector3(rnd() - .5, rnd() - .5, rnd() - .5))).normalize(); r.cross(w).normalize(); const o = v.length / 3; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { v.push(c[0] + (r.x * a + w.x * b) * s, c[1] + (r.y * a + w.y * b) * s, c[2] + (r.z * a + w.z * b) * s); n.push(d.x, d.y, d.z); u.push(a * .5 + .5, b * .5 + .5) } ix.push(o, o + 1, o + 2, o, o + 2, o + 3) }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setIndex(ix); return canopyG[kind] = g
}
const leafM = () => cache.leafM || (cache.leafM = (() => { const m = new T.MeshStandardMaterial({ map: leafTex(), alphaTest: .45, side: T.DoubleSide, roughness: .8 }); m.onBeforeCompile = f => { f.uniforms.t = Q.time; f.vertexShader = 'uniform float t;\n' + f.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat ph=instanceMatrix[3].x+instanceMatrix[3].z;transformed.x+=sin(t*1.3+ph+position.y*2.)*.018;'); f.fragmentShader = f.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;') }; return m })());
// list: [x, z, 크기, 색?]
export function trees(st, kind, list, y = () => 0) {
  const tr = [], lf = [], C = { oak: [0x5d7440, 0x6b8148, 0x52693a], fir: [0x24452c, 0x2d5133, 0x1f3d2a], flat: [0x66803a, 0x75893f], olive: [0x7d8f63, 0x87976d], pink: [0xe9b4c0, 0xe2a3b3], poplar: [0x54693d, 0x5f7445] }[kind];
  for (const [x, z, s, col] of list) { const Y = y(x, z), c = col ?? C[Math.floor(rnd() * C.length)], r = rnd() * 6.28; if (kind === 'fir') { tr.push([x, Y + s * .1, z, s * .02, s * .24, s * .02]); lf.push([x, Y + s * .1, z, s * .95, s * .92, s * .95, r, 0, 0, c]) } else if (kind === 'flat') { tr.push([x, Y + s * .36, z, s * .035, s * .8, s * .035, 0, .06, .08]); lf.push([x + .02 * s, Y + s * .78, z, s * .42, s * .42, s * .42, r, 0, 0, c], [x + s * .25, Y + s * .66, z + s * .1, s * .24, s * .24, s * .24, r, 0, 0, c]) } else if (kind === 'poplar') { tr.push([x, Y + s * .15, z, s * .025, s * .4, s * .025]); lf.push([x, Y + s * .6, z, s * .2, s * .48, s * .2, r, 0, 0, c]) } else { tr.push([x, Y + s * .24, z, s * .04, s * .56, s * .04]); lf.push([x, Y + s * .68, z, s * .34, s * .33, s * .34, r, 0, 0, c], [x + s * .17, Y + s * .54, z + s * .1, s * .2, s * .18, s * .2, r + 1, 0, 0, c]) } }
  st.inst(G.cyl, mat('rock', kind === 'fir' ? 0x4a372a : 0x6b5641, { s: 3 }), tr); st.inst(canopy(kind === 'fir' ? 'fir' : kind === 'flat' ? 'flat' : 'round'), leafM(), lf)
}
export function palms(st, list) {
  const fr = cache.frond || (cache.frond = (() => { const v = [], ix = []; for (let i = 0; i <= 12; i++) { const t = i / 12, x = t * 2.6, y = .75 * Math.sin(t * 2.3) - t * t * 1.15, w = .4 * Math.sin(Math.PI * Math.min(1, t * .93 + .07)); v.push(x, y - w * .45, -w, x, y, 0, x, y - w * .45, w); if (i < 12) { const o = i * 3; ix.push(o, o + 3, o + 1, o + 1, o + 3, o + 4, o + 1, o + 4, o + 2, o + 2, o + 4, o + 5) } } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals(); return g })());
  const tr = [], lf = []; for (const [x, z, s, y = 0] of list) { let px = x, pz = z; const b = (rnd() - .5) * .14 * s, d = (rnd() - .5) * .14 * s; for (let i = 0; i < 6; i++) { const t = i / 6; tr.push([x + b * t * t * 2, y + s * (t + .083), z + d * t * t * 2, .19 - .012 * i, s / 5.7, .19 - .012 * i]); px = x + b * 2; pz = z + d * 2 } for (let i = 0; i < 17; i++)lf.push([px, y + s, pz, s * .13 + .5, s * .13 + .5, s * .13 + .5, i * 2.4 + rnd(), 0, (i % 3) * .38 - .3, [0x4f7d2e, 0x5f8c36, 0x3f6d2a][i % 3]]) }
  st.inst(G.cyl, mat('rock', 0x8a7458, { s: 4 }), tr); st.inst(fr, mat('leaf', 0xffffff, { side: T.DoubleSide, r: .6 }), lf)
}
export function grassField(st, n, R, test, y = () => 0, cols = [0x6f8f3a, 0x86a046, 0x5d7f33], hgt = .3, cx = 0, cz = 0) {
  const g = cache.blade || (cache.blade = (() => { const v = [], c = [], nn = []; for (let i = 0; i < 7; i++) { const a = i * .9, r = .12 + .05 * (i % 3), x = Math.cos(a) * r, z = Math.sin(a) * r, w = .022, h = .7 + .35 * ((i * 7) % 5) / 5; v.push(x - w * Math.sin(a), 0, z + w * Math.cos(a), x + w * Math.sin(a), 0, z - w * Math.cos(a), x * 2.3, h, z * 2.3); for (let k = 0; k < 3; k++)nn.push(x * 1.5, 1, z * 1.5); c.push(.45, .45, .45, .45, .45, .45, 1.15, 1.15, 1.15) } const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(v, 3)); q.setAttribute('normal', new T.Float32BufferAttribute(nn, 3)); q.setAttribute('color', new T.Float32BufferAttribute(c, 3)); return q })());
  const m = cache.bladeM || (cache.bladeM = (() => { const q = new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide, roughness: .8 }); q.onBeforeCompile = f => { f.uniforms.t = Q.time; f.vertexShader = 'uniform float t;\n' + f.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvec4 w=instanceMatrix[3];transformed.x+=sin(t*1.7+w.x*.4+w.z*.3)*.14*position.y*position.y;'); f.fragmentShader = f.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;') }; return q })());
  const l = []; if (!Q.high) n = n * .3 | 0; for (let i = 0; i < n * 2 && l.length < n; i++) { const a = rnd() * 6.283, r = Math.sqrt(rnd()) * R, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; if (!test(x, z)) continue; const s = hgt * (.6 + .9 * vn(x * .3, z * .3)); l.push([x, y(x, z), z, s * 1.3, s, s * 1.3, rnd() * 6, 0, 0, cols[Math.floor(rnd() * cols.length)]]) } st.inst(g, m, l, false)
}

/* ── 사람의 자세 ── 몸은 body.js */
// 자세: 관절 이름 → [x, y, z] 회전. 팔다리는 x가 음수면 앞으로 갑니다
export function pose(h, p, k = 1) { for (const n in h.J) { if (n === 'hip') { const a = p.hip || [0, 0, 0]; h.J.hip.position.y += ((p.y ?? .93) - h.J.hip.position.y) * k; rot(h.J.hip, a, k) } else rot(h.J[n], p[n] || [0, 0, 0], k) } if (h.live) h.live() }
const rot = (j, a, k) => { j.rotation.x += (a[0] - j.rotation.x) * k; j.rotation.y += ((a[1] || 0) - j.rotation.y) * k; j.rotation.z += ((a[2] || 0) - j.rotation.z) * k };
export const POSE = {
  idle: t => ({ y: .925 + Math.sin(t * 2) * .003, sp: [.02 + Math.sin(t * 2) * .012], nk: [0, Math.sin(t * .6) * .25], shL: [.05, 0, .1], shR: [.05, 0, -.1], elL: [-.2], elR: [-.2], thL: [0, 0, .03], thR: [0, 0, -.03] }),
  walk: (t, a = 1) => { const s = Math.sin(t), c = Math.cos(t), kn = x => Math.max(0, x); return { y: .915 + Math.abs(c) * .02 * a, hip: [0, s * .09 * a], sp: [.05 * a, -s * .16 * a], nk: [0, s * .06], thL: [-s * .55 * a], thR: [s * .55 * a], knL: [.12 + kn(c) * .95 * a], knR: [.12 + kn(-c) * .95 * a], anL: [-.1 + s * .2], anR: [-.1 - s * .2], shL: [s * .5 * a, 0, .09], shR: [-s * .5 * a, 0, -.09], elL: [-.35 - kn(-s) * .3], elR: [-.35 - kn(s) * .3] } },
  run: (t, a = 1) => { const s = Math.sin(t), c = Math.cos(t), kn = x => Math.max(0, x); return { y: .885 + Math.abs(c) * .06, hip: [.05, s * .16], sp: [.2, -s * .3], nk: [-.12, s * .12], thL: [-.25 - s * .92 * a], thR: [-.25 + s * .92 * a], knL: [.3 + kn(c) * 1.65 * a], knR: [.3 + kn(-c) * 1.65 * a], anL: [.15 + s * .3], anR: [.15 - s * .3], shL: [s * .85 * a, 0, .12], shR: [-s * .85 * a, 0, -.12], elL: [-1.55], elR: [-1.55] } },
  /* 육상 달리기: 한 발로 딛고(0~.24) 밀고 나서 두 발이 모두 뜨는(.24~.5) 진짜 달리기. 값은 [때, 허벅지, 무릎, 발목](라디안). air는 떠 있는 동안 0에서 1로 늘어나는 값(딛는 동안은 0) */
  race: (t, a = 1) => { const p = ((t / 6.28319) % 1 + 1) % 1, L = gait(p), Rr = gait((p + .5) % 1), c = Math.cos(6.28319 * (p - .82)), c2 = -c, h = p % .5, air = h > .24 ? (h - .24) / .26 : 0, lean = .1; return { air, y: .9, hip: [lean, -c * .13, Math.sin(6.28319 * (p - .12)) * .05], sp: [.06, c * .24, -Math.sin(6.28319 * (p - .12)) * .04], nk: [-.12, -c * .11], thL: [L[0] * a - lean, 0, .02], thR: [Rr[0] * a - lean, 0, -.02], knL: [.12 + (L[1] - .12) * a], knR: [.12 + (Rr[1] - .12) * a], anL: [L[2] * a], anR: [Rr[2] * a], shL: [.16 + c * .6 * a, 0, .16], shR: [.16 + c2 * .6 * a, 0, -.16], elL: [-1.62 + c * .22], elR: [-1.62 + c2 * .22] } }
};
const GK = [[0, -.5, .3, .16], [.06, -.42, .66, -.2], [.12, -.19, .82, -.43], [.18, .13, .66, -.37], [.24, .46, .28, .2], [.33, .44, .78, .42], [.44, .1, 1.62, .25], [.55, -.45, 1.95, .05], [.66, -.84, 1.6, -.06], [.77, -.98, 1.02, -.1], [.88, -.84, .44, -.02]], gait = p => { const n = GK.length; let i = n - 1; while (i > 0 && GK[i][0] > p) i--; const at = j => { const k = ((j % n) + n) % n; return [GK[k][0] + (j - k) / n, GK[k]] }, [t0, A] = at(i - 1), [t1, B] = at(i), [t2, C] = at(i + 1), [t3, D] = at(i + 2), w = t2 - t1, u = (p - t1) / w, h1 = u * u * (3 - 2 * u), h2 = u * (1 - u) * (1 - u) * w, h3 = u * u * (u - 1) * w; return [1, 2, 3].map(k => B[k] + (C[k] - B[k]) * h1 + (C[k] - A[k]) / (t2 - t0) * h2 + (D[k] - B[k]) / (t3 - t1) * h3) };
const seat = (() => { const L = [], K = []; const p = (a, g, x, y, z, sx, sy, sz, rx = 0, rz = 0) => { const c = g.clone(); c.deleteAttribute('uv'); c.applyMatrix4(new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, 0, rz)), new T.Vector3(sx, sy, sz))); a.push(c) }; const S = new T.SphereGeometry(1, 9, 7), C = new T.CylinderGeometry(.8, 1, 1, 7); p(L, C, 0, .72, 0, .15, .5, .1); p(L, S, 0, .93, 0, .19, .09, .11); for (const s of [-1, 1]) { p(L, C, s * .2, .8, .03, .05, .3, .05, -.3, s * .15); p(K, C, s * .2, .64, .16, .036, .26, .036, -1.25); p(K, C, s * .08, .46, .2, .07, .4, .075, -1.5); p(K, C, s * .08, .23, .4, .05, .42, .05) } p(K, C, 0, 1.03, 0, .05, .1, .05); p(K, S, 0, 1.15, .01, .078, .11, .092); const col = (l, f) => l.map((g, i) => { const n = g.attributes.position.count, c = []; for (let q = 0; q < n; q++)c.push(...f(i, g.attributes.position, q)); g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); return g }); const skin = [1, 1, 1], jean = [.2, .24, .36], hair = [.12, .09, .08]; return [mergeGeometries(L), mergeGeometries(col(K, (i, p, q) => i === 7 && (p.getY(q) > 1.19 || p.getZ(q) < -.03) ? hair : [1, 2, 4, 5].includes(i) ? jean : skin))] })();
export function crowd(st, x, z, w, rows, ry = 0, y = 0, d = .9) { const b = [], c = [0xb9493e, 0xe2ded4, 0x3f638f, 0xcfa148, 0x4d7a60, 0x33363d, 0xa8708a, 0x7f8fa6, 0x8d8478, 0xf0efe9], h = []; for (let r = 0; r < rows; r++)for (let i = 0; i < w / .62; i++) { if (rnd() < .1) continue; const a = (i + .5) * .62 - w / 2 + (rnd() - .5) * .12, q = r * d, X = x + Math.cos(ry) * a - Math.sin(ry) * q, Z = z - Math.sin(ry) * a - Math.cos(ry) * q, Y = y + r * .45, k = .95 + rnd() * .12, t = ry + (rnd() - .5) * .5; b.push([X, Y, Z, k, k, k, t, 0, 0, c[Math.floor(rnd() * c.length)]]); h.push([X, Y, Z, k, k, k, t, 0, 0, [0xd7a27e, 0x9a6844, 0xf0c6a4, 0x5a3825, 0xe0b08a][Math.floor(rnd() * 5)]]) } const B = st.inst(seat[0], mat('fine', 0xffffff, { r: .9 }), b, false), H = st.inst(seat[1], mat('fine', 0xffffff, { r: .75, v: true }), h, false); (st.crowds ||= []).push([B, H]); if (!st.cheer) { let up = 0; st.cheer = () => up = 1.8; st.upd.push((dt, t) => { up = Math.max(0, up - dt); const v = Math.abs(Math.sin(t * 7)) * .2 * Math.min(1, up); for (const [p, q] of st.crowds) p.position.y = q.position.y = v }) } }
export function stand(st, x, z, w, rows, ry = 0) { st.at(x, 0, z, ry, 1, () => { for (let r = 0; r < rows; r++)st.add(mat('plain', 0xb9bcc0, { r: .9 }), 'box', 0, .22 + r * .225, -r * .9 - .3, w + .6, .45 + r * .45, .9) }); crowd(st, x, z, w, rows, ry, .45) }
