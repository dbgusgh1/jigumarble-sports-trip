// 친구들의 모습: 위치를 받아 부드럽게 움직이고, 이름표와 인사 동작을 보여 줍니다
import { T, cam, cl, lerp, Q } from './world.js';
import { human, pose, POSE, plant } from './body.js';
export const TOPS = [0x2f7fd0, 0xe04a34, 0x2f9f6a, 0xf0b429, 0x7a52b8, 0xf08a3c, 0x23a5b5, 0xe06a9a], BOT = [0x26324a, 0x2a2a30, 0x3a4a6a, 0x4a4038], STY = ['short', 'long', 'bun', 'cap'], SKIN = [0xe0b08a, 0xd9a47c, 0xe8bd99, 0xc99570];
export const MOODS = ['손 흔들기', '만세', '춤추기', '박수', '발차기'], SAYS = ['안녕!', '같이 가자!', '잘했어!', '여기야!', '축구하자!', '겨뤄 보자!', '고마워!', '최고야!'];
const hash = s => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h };
export const makeBody = (i, id, lo = 1) => { const k = hash(id), c = cl(i.c | 0, 0, 7); return human({ top: TOPS[c], bottom: BOT[k % 4], shoe: [0xf2f2f2, 0x20242a, 0xe5432d][k % 3], skin: SKIN[(k >> 3) % 4], hair: [0x1a1412, 0x2c1c14, 0x120d0b][(k >> 5) % 3], style: STY[cl(i.h | 0, 0, 3)], cap: TOPS[c], sleeve: .45, leg: k % 5 === 0 ? .4 : 1, sex: (i.h | 0) === 1 || (i.h | 0) === 2 ? 'f' : (k >> 7) % 2 ? 'f' : 'm', v: k >> 9, lo }) };
const U = Math.sin; export const JUMP = { y: .93, sp: [.1], nk: [-.1], thL: [-.75, 0, .08], knL: [1.1], thR: [.1, 0, -.08], knR: [.7], shL: [-1.1, 0, 1.0], elL: [-.6], shR: [-1.1, 0, -1.0], elR: [-.6] };
export const mood = (e, t) => { const b = Math.abs(U(t * 7)); return [
  { ...POSE.idle(t), shR: [-.15, 0, -2.5 + U(t * 11) * .3], elR: [-.35], nk: [0, 0, .08] },
  { y: .9 + b * .04, sp: [-.1], nk: [-.25], shL: [-2.7, 0, .35 + U(t * 9) * .15], elL: [-.15], shR: [-2.7, 0, -.35 - U(t * 9) * .15], elR: [-.15], thL: [-.1 - b * .3], knL: [.2 + b * .5], thR: [-.1 - b * .3], knR: [.2 + b * .5] },
  { y: .88, hip: [0, U(t * 6) * .35, U(t * 6) * .1], sp: [.05, -U(t * 6) * .4, U(t * 6) * .12], nk: [0, U(t * 6) * .2], shL: [-1.5 + U(t * 12) * .5, 0, .7], elL: [-1.3], shR: [-1.5 - U(t * 12) * .5, 0, -.7], elR: [-1.3], thL: [-.25 + U(t * 6) * .3, 0, .15], knL: [.5], thR: [-.25 - U(t * 6) * .3, 0, -.15], knR: [.5] },
  { ...POSE.idle(t), shL: [-1.05, 0, -.18 + U(t * 16) * .12], elL: [-1.0], shR: [-1.05, 0, .18 - U(t * 16) * .12], elR: [-1.0] },
  (() => { const u = t % 1.3, k = u < .5 ? U(u / .5 * Math.PI) : 0; return { y: .9, hip: [-.1 * k, -.3 * k], sp: [.15 * k, .2 * k], thR: [-1.9 * k, 0, -.1], knR: [.35 * (1 - k)], thL: [-.1], knL: [.25], shL: [-.9, 0, .4], elL: [-1.6], shR: [-.7, 0, -.4], elR: [-1.6] } })()][e] || POSE.idle(t) };
export class Crew {
  constructor(L, scene) { this.L = L; this.sc = scene; this.A = new Map(); this.box = document.getElementById('names'); this.box.replaceChildren(); this.f = 0 }
  drop(id) { const a = this.A.get(id); if (!a) return; this.sc.remove(a.h); a.h.skin.skeleton.dispose(); a.el.remove(); this.A.delete(id) }
  dispose() { for (const id of [...this.A.keys()]) this.drop(id) }
  bubble(a, s) { a.sy.textContent = s; a.sy.hidden = false; a.say = 4 }
  /* 받은 글: x,z,높이,방향,빠르기,동작번호 */
  tick(dt, me, team, onExtra) {
    const L = this.L, now = performance.now(); this.f++; for (const id of this.A.keys()) if (!L.Q.has(id) || !L.P.has(id)) this.drop(id); let made = 0;
    for (const [id, q] of L.Q) {
      if (id === L.id) continue; const i = L.P.get(id); if (!i) continue; let a = this.A.get(id); if (a && a.look !== i.c + ',' + i.h) { this.drop(id); a = null } const [body, ex] = q.s.split(';'), n = body.split(',').map(Number); if (n.length < 6 || n.some(v => !Number.isFinite(v)) || Math.abs(n[0]) > 400 || Math.abs(n[1]) > 400) continue;
      if (!a) { if (made || this.A.size >= 40) continue; made = 1; const h = makeBody(i, id), e = document.createElement('div'), nm = document.createElement('b'), sy = document.createElement('span'); sy.hidden = true; e.append(sy, nm); this.box.append(e); a = { h, el: e, nm, sy, x: n[0], z: n[1], y: n[2], f: n[3], ph: Math.random() * 6, v: 0, e: n[5], em: -1, et: 0, say: 0, look: i.c + ',' + i.h, small: [] }; h.traverse(o => { if (o.isMesh && !o.isSkinnedMesh && o.scale.x < .03) a.small.push(o) }); this.sc.add(h); this.A.set(id, a) }
      if (ex && a.ex !== ex) { a.ex = ex; onExtra && onExtra(id, ex) } if (n[5] !== a.e) { a.e = n[5]; const c = n[5] % 100; if (n[5] > 0 && now - q.t < 3000) { if (c < 10) { a.em = c; a.et = 2.8 } else this.bubble(a, SAYS[c - 10] || '') } }
      const age = Math.min(1.2, (now - q.t) / 1000), v = Math.min(12, Math.max(0, n[4])), tx = n[0] + Math.sin(n[3]) * v * age, tz = n[1] + Math.cos(n[3]) * v * age, k = 1 - Math.exp(-dt * 9), d0 = Math.hypot(tx - a.x, tz - a.z); if (d0 > 9) { a.x = tx; a.z = tz } const ox = a.x, oz = a.z; a.x += (tx - a.x) * k; a.z += (tz - a.z) * k; a.y += (n[2] - a.y) * (1 - Math.exp(-dt * 12)); let df = n[3] - a.f; df = Math.atan2(Math.sin(df), Math.cos(df)); a.f += df * (1 - Math.exp(-dt * 11)); const sp = Math.min(10, Math.hypot(a.x - ox, a.z - oz) / Math.max(dt, .001)); a.v += (sp - a.v) * Math.min(1, dt * 8);
      a.et = Math.max(0, a.et - dt); if (a.say > 0 && (a.say -= dt) <= 0) a.sy.hidden = true; const D = Math.hypot(a.x - me.x, a.z - me.z), h = a.h; h.position.set(a.x, a.y, a.z); h.rotation.y = a.f; a.ph += a.v * dt * 1.75; const near = D < 13; if (a.near !== near) { a.near = near; for (const o of a.small) o.visible = near } const far = D > 30; if (a.far !== far) { a.far = far; h.traverse(o => { if (o.isMesh) o.castShadow = !far }) }
      if (!far || (this.f + h.t * 10 | 0) % 3 === 0) { const air = n[2] > .3 && Math.abs(n[2] - a.y) > .12; pose(h, air ? JUMP : a.v > .5 ? (a.v < 3.4 ? POSE.walk(a.ph * 1.15, .95) : POSE.run(a.ph * 1.2, .8)) : a.et > 0 ? mood(a.em, a.et) : POSE.idle(now / 1000 + h.t), 1 - Math.exp(-dt * 12 * (far ? 3 : 1))); if (!air && !far) plant(h, a.y, 1) }
      const p = _v.set(a.x, a.y + 1.84, a.z).project(cam), on = p.z < 1 && D < 46 && Math.abs(p.x) < 1.1 && Math.abs(p.y) < 1.1; a.el.hidden = !on; if (on) { if (a.nm.textContent !== i.n) a.nm.textContent = i.n; const tc = team(id); if (a.tc !== tc) { a.tc = tc; a.el.className = tc } const s = cl(1.15 - D * .018, .55, 1); a.el.style.transform = `translate(${((p.x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - p.y) / 2 * innerHeight).toFixed(1)}px) translate(-50%,-100%) scale(${s.toFixed(2)})`; a.el.style.zIndex = 100 - (D | 0) }
    }
  }
}
const _v = new T.Vector3();
