// 비행 자유 시간: 연료 문제를 다 풀면 착륙 전에 고르는 미션 4가지
// 새 미션을 넣으려면 LIST에 [열쇠, 그림, 이름, 설명]을 넣고, GAMES에 (m) => ({ time, tick(dt, I), text(), good(), end() }) 를 만듭니다.
import { T, cl, glow, G } from './world.js';
export const LIST = [
  ['star', '⭐', '별 모으기', '비행기를 조종해 별을 모으고 먹구름은 피해요'],
  ['pair', '🃏', '국기 짝 맞추기', '카드를 뒤집어 국기와 나라 이름을 맞춰요'],
  ['tray', '🍱', '기내식 지키기', '흔들리는 비행기에서 쟁반의 균형을 잡아요'],
  ['body', '🧘', '기내 스트레칭', '앉은 자리에서 따라 하며 몸을 풀어요']
];
const R = Math.random, mix = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1));[a[i], a[j]] = [a[j], a[i]] } return a };

const GAMES = {
  /* ⭐ 별은 +1, 먹구름은 -1. 날개까지 쳐 주므로 조금 빗나가도 모읍니다 */
  star(m) {
    const F = m.F, grp = new T.Group(), L = []; F.scene.add(grp); let next = .6, n = 0, hit = 0, lane = 0, h = 0;
    const cloud = m.x.cloudMat ||= new T.MeshBasicMaterial({ color: 0x2b3038 }), bolt = glow(0xffe14a, 2.2), gold = glow(0xffb81a, 2.4);
    const starG = m.x.starG ||= (() => { const s = new T.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + Math.PI / 2, r = i % 2 ? .75 : 1.7; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r) } const g = new T.ExtrudeGeometry(s, { depth: .5, bevelEnabled: true, bevelSize: .18, bevelThickness: .18, bevelSegments: 2 }); g.translate(0, 0, -.25); return g })();
    const add = bad => { const o = new T.Group(); if (bad) { for (const [x, y, r] of [[0, 0, 2.1], [-2.1, -.4, 1.5], [2.1, -.3, 1.6], [.6, 1.1, 1.5]]) { const q = new T.Mesh(G.sph, cloud); q.position.set(x, y, 0); q.scale.set(r, r * .8, r * .8); o.add(q) } const b = new T.Mesh(G.cone, bolt); b.position.set(0, -2.7, 0); b.scale.set(.5, -2.2, .3); o.add(b) } else o.add(new T.Mesh(starG, gold)); lane = cl(lane + (R() - .5) * 15, -12, 12); h = cl(h + (R() - .5) * 6, -4, 5); o.position.set(bad ? cl(lane + (R() < .5 ? -9 : 9), -13, 13) : lane, h, -170); o.bad = bad; grp.add(o); L.push(o) };
    F.view = 0;
    return {
      time: 30, tip: '방향키나 조이스틱으로 비행기를 움직여요',
      tick(dt, I, left) { if ((next -= dt) <= 0 && left > 3.5) { add(false); if (R() < .35) add(true); next = 1.05 } const P = F.pl.position; for (let i = L.length - 1; i >= 0; i--) { const o = L[i]; o.position.z += dt * 52; if (!o.bad) o.rotation.y += dt * 3; const dx = Math.abs(o.position.x - P.x), dy = Math.abs(o.position.y - P.y); if (!o.hit && Math.abs(o.position.z) < 3.5 && (o.bad ? dx < 5 && dy < 3 : dx < 7 && dy < 3.6)) { o.hit = 1; o.visible = false; if (o.bad) { hit++; n = Math.max(0, n - 1); m.snd('block'); m.pop('먹구름! -1', 0) } else { n++; m.snd('chime', n % 4) } } if (o.position.z > 45) { grp.remove(o); L.splice(i, 1) } } },
      hud: () => `⭐ ${n}`, text: () => `별 ${n}개를 모았어요`, good: () => n >= 12, end() { F.scene.remove(grp) }
    }
  },
  /* 🃏 국기 6개와 나라 이름 6개 */
  pair(m) {
    const cs = [m.c, ...mix(m.ORDER.filter(c => c !== m.c)).slice(0, 5)], g = m.el('div', 'mcards'); let a = null, busy = 0, n = 0, tries = 0;
    for (const [c, f] of mix(cs.flatMap(c => [[c, 1], [c, 0]]))) { const b = m.el('button', ''), i = m.el('span', ''); b.setAttribute('aria-label', '뒤집힌 카드'); if (f) { const q = new Image(); q.src = m.flagImg[c]; q.alt = '국기'; i.append(q) } else i.textContent = m.C[c].n; b.append(i); b.onclick = () => { if (busy || b.classList.contains('up')) return; b.classList.add('up'); b.setAttribute('aria-label', f ? '국기 카드' : m.C[c].n); m.snd('tick'); if (!a) { a = [b, c]; return } tries++; const [p, d] = a; a = null; if (d === c) { n++; p.classList.add('ok'); b.classList.add('ok'); m.snd('good') } else { busy = 1; setTimeout(() => { for (const q of [p, b]) { q.classList.remove('up'); q.setAttribute('aria-label', '뒤집힌 카드') } busy = 0 }, 850) } }; g.append(b) }
    m.box.append(g);
    return { time: 60, tip: '국기와 나라 이름을 짝지어요', tick() { return n === 6 }, hud: () => `짝 ${n} / 6`, text: () => n === 6 ? `${tries}번 만에 모두 맞혔어요` : `6쌍 중 ${n}쌍을 맞혔어요`, good: () => n >= 5, end() { } }
  },
  /* 🍱 기울기가 커지면 음식이 미끄러집니다 */
  tray(m) {
    const w = m.el('div', 'mtray'), t = m.el('div', 'tr'), f = m.el('div', 'fd', '🍱🥤🍞'); t.append(f); w.append(t); const row = m.el('div', 'mbt'), hold = { l: 0, r: 0 };
    for (const [k, s, a] of [['l', '◀', '왼쪽으로 기울이기'], ['r', '▶', '오른쪽으로 기울이기']]) { const b = m.el('button', '', s); b.setAttribute('aria-label', a); b.onpointerdown = e => { e.preventDefault(); hold[k] = 1; try { b.setPointerCapture(e.pointerId) } catch (x) { } }; b.onpointerup = b.onpointercancel = () => hold[k] = 0; row.append(b) } m.box.append(w, row);
    let a = .06, v = 0, x = 0, vx = 0, spill = 0, t0 = 0, rest = 0, gust = 0, ng = 2;
    return {
      time: 30, tip: '음식이 미끄러지는 반대쪽으로 기울여요',
      tick(dt, I) { t0 += dt; if (rest > 0) { rest -= dt; if (rest <= 0) { a = v = x = vx = 0; f.textContent = '🍱🥤🍞' } } else { if ((ng -= dt) <= 0) { gust = (R() < .5 ? -1 : 1) * (1.1 + t0 * .035); ng = 1.6 + R() * 1.4; m.snd('whoosh', .6) } gust *= Math.exp(-dt * 2.2); const u = cl(I.x + hold.r - hold.l, -1, 1); v += (a * 1.1 + gust + u * 2.9 - v * 1.8) * dt; a = cl(a + v * dt, -.6, .6); vx += (a * 1.9 - vx * .9) * dt; x += vx * dt; if (Math.abs(x) > .5) { spill++; rest = 1.1; f.textContent = '💦'; m.snd('splash'); m.pop('앗, 쏟았어요!', 0) } } t.style.transform = `rotate(${(a * 57.3).toFixed(1)}deg)`; f.style.transform = `translateX(${(x * 200).toFixed(0)}%)`; f.style.left = '50%' },
      hud: () => `쏟은 횟수 ${spill}`, text: () => spill ? `${spill}번 쏟았지만 끝까지 버텼어요` : '한 번도 쏟지 않았어요!', good: () => spill <= 1, end() { }
    }
  },
  /* 🧘 앉아서 하는 동작 5개, 6초씩. 점수를 겨루지 않습니다 */
  body(m) {
    const MV = [['목 옆으로 기울이기', '천천히 왼쪽, 오른쪽'], ['어깨 으쓱', '올렸다가 툭 내려요'], ['깍지 끼고 팔 위로', '숨을 들이마시며 쭉'], ['옆구리 늘이기', '팔을 든 채 좌우로 천천히'], ['무릎 펴기', '한 다리씩 앞으로 쭉']], cv = m.el('canvas', 'mbody'); cv.width = 440; cv.height = 300; const x = cv.getContext('2d'), h = m.el('p', 'mv'), s = m.el('p', 'ms'); m.box.append(cv, h, s); let t = 0, i = -1;
    const ln = (c, w, ...p) => { x.strokeStyle = c; x.lineWidth = w; x.lineCap = x.lineJoin = 'round'; x.beginPath(); p.forEach((q, k) => x[k ? 'lineTo' : 'moveTo'](...q)); x.stroke() };
    const fig = (k, u) => { const q = Math.sin(u * Math.PI / 1.5), up = (1 - Math.cos(u * Math.PI / 1.5)) / 2; x.clearRect(0, 0, 440, 300); ln('#c3ced6', 16, [150, 250], [290, 250]); ln('#c3ced6', 12, [160, 250], [160, 290]); ln('#c3ced6', 12, [280, 250], [280, 290]); const lean = k === 3 ? q * .42 : 0, sh = k === 1 ? -16 * up : 0, bx = 220, by = 232, c = Math.cos(lean), n = Math.sin(lean), P = (a, b) => [bx + a * c - b * n, by + a * n + b * c]; const ll = k === 4 ? Math.max(0, q) : 0, lr = k === 4 ? Math.max(0, -q) : 0; for (const [d, l] of [[-1, ll], [1, lr]]) { const kx = 220 + d * 34, fx = kx + d * 92 * l, fy = 290 - 48 * l; ln('#26324a', 24, [220 + d * 18, 236], [kx, 242], [fx, fy]); ln('#dc3f26', 20, [fx, fy], [fx + d * 12, fy]) } ln('#2b7fc0', 58, P(0, -8), P(0, -72)); const head = k === 0 ? q * .5 : lean * .4, hx = P(0, -92); for (const d of [-1, 1]) { const S0 = P(d * 32, -84 + sh); const arm = k === 2 ? [P(d * (54 - 12 * up), -84 - 48 * up), P(d * (40 - 34 * up), -40 - 122 * up)] : k === 3 ? [P(d * 40, -130), P(d * 6, -166)] : [P(d * 48, -44 + sh), P(d * 34, -6 + sh * .5)]; ln('#2b7fc0', 20, S0, [(S0[0] + arm[0][0]) / 2, (S0[1] + arm[0][1]) / 2]); ln('#e8b48f', 15, S0, ...arm); ln('#2b7fc0', 21, S0, [(S0[0] + arm[0][0]) / 2, (S0[1] + arm[0][1]) / 2]) } x.save(); x.translate(...hx); x.rotate(head); ln('#e8b48f', 16, [0, 4], [0, -10]); x.fillStyle = '#e8b48f'; x.beginPath(); x.arc(0, -36, 31, 0, 7); x.fill(); x.fillStyle = '#2a1c14'; x.beginPath(); x.arc(0, -42, 32, Math.PI * 1.02, Math.PI * 1.98); x.fill(); for (const d of [-1, 1]) { x.beginPath(); x.arc(d * 11, -32, 3.6, 0, 7); x.fill() } ln('#b5543f', 3.5, [-8, -20], [0, -17], [8, -20]); x.restore() };
    return { time: 30, tip: '아프면 바로 멈추고, 숨은 편하게 쉬어요', tick(dt) { t += dt; const k = Math.min(4, t / 6 | 0); if (k !== i) { i = k; h.textContent = `${k + 1}. ${MV[k][0]}`; s.textContent = MV[k][1]; m.snd('chime', k % 4) } fig(k, t % 6) }, hud: () => `동작 ${Math.min(5, i + 1)} / 5`, text: () => '동작 5개를 모두 따라 했어요', good: () => true, end() { } }
  }
};

/* 고르기 → 하기 → 결과. m: { F, c, C, ORDER, flagImg, el, Btn, snd, pop, over(결과 글) } */
export class Mission {
  constructor(m) { this.m = m; m.x = Mission.x; m.box = this.box = document.getElementById('mission'); this.g = null; this.log = []; this.n = 0; this.pick() }
  show(...k) { this.box.className = this.g ? 'in ' + this.k : ''; this.box.replaceChildren(...k); this.box.hidden = false }
  pick() { this.g = null; const { el } = this.m, g = el('div', 'mlist'); for (const [k, i, n, d] of LIST) { const b = el('button', this.log.some(q => q[0] === k) ? 'did' : ''); b.append(el('i', '', i), el('b', '', n), el('small', '', d)); b.onclick = () => this.play(k); g.append(b) } this.show(el('h2', '', this.n ? '하나 더 할까요?' : '문제를 다 풀었어요! 자유 시간이에요'), g, this.out(this.n ? '착륙하러 가기' : '미션 없이 착륙하기')) }
  out(t, c = 'soft') { const r = this.m.el('div', 'row'); r.append(this.m.Btn(t, () => this.close(), c)); return r }
  play(k) { const { el } = this.m; this.m.snd('tick'); this.k = k; this.n++; this.g = 1; this.hud = el('div', 'mhud'); this.show(this.hud); const g = this.g = GAMES[k](this.m); this.left = g.time; this.box.append(el('p', 'mtip', g.tip)); this.tick(0, { x: 0, y: 0 }) }
  tick(dt, I) { const g = this.g; if (!g) return; this.left -= dt; const fin = g.tick(dt, I, this.left); const h = `${g.hud()}   남은 시간 ${Math.max(0, Math.ceil(this.left))}초`; if (this.h !== h) this.hud.textContent = this.h = h; if (fin || this.left <= 0) this.result() }
  result() { const { el, Btn, snd } = this.m, g = this.g, L = LIST.find(q => q[0] === this.k), tx = g.text(), ok = g.good(); g.end(); this.g = null; this.log.push([this.k, `${L[2]}: ${tx}`]); snd('good'); const r = el('div', 'row'); r.append(this.m.Btn(this.m.test ? '게임 고르기로' : '착륙하러 가기', () => this.close())); if (this.m.test) r.append(Btn('한 번 더 하기', () => this.play(this.k), 'soft')); else if (this.n < 2) r.append(Btn('다른 미션 하기', () => this.pick(), 'soft')); this.show(el('h2', '', `${L[1]} ${ok ? '아주 잘했어요!' : '끝까지 해냈어요!'}`), el('p', 'big', tx + (/[!요]$/.test(tx) ? '' : '.')), r) }
  stop() { if (this.g && this.g.end) this.g.end(); this.g = null; this.box.hidden = true; this.box.replaceChildren() }
  close() { this.stop(); this.m.over(this.log.map(q => q[1])) }
}
Mission.x = {};
