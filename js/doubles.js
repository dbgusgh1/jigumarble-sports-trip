// 탁구 복식: 연습(자리와 순서 배우기) → 실전(7점). 우리 팀 두 명을 모두 직접 조종합니다.
// 규칙: 서브는 오른쪽에서 대각선으로, 두 사람이 번갈아 치기, 서브는 2점마다 바뀜(듀스인 6:6부터는 1점마다)
import { T, G, cl, lerp, sm, mat, Q } from './world.js';
import { human, pose, POSE, plant, reach, clip } from './body.js';
import { V, R, rr, PI, fx, look, wide, M, place, damp } from './fx.js';
import { at, court, racket, CF, mkBall, Trail } from './net.js';
// v 상대 빠르기, miss 상대 실수, er 우리 실수(이어 칠수록 늘어남), T 공이 날아가는 시간, help 자동으로 따라가는 도움
const LV = [{ v: 3.4, miss: .13, er: .02, T: 1.05, help: .7 }, { v: 3.9, miss: .075, er: .04, T: .86, help: .42 }, { v: 4.4, miss: .04, er: .06, T: .72, help: .22 }], TO = 7, STRICT = 4; // 끝나는 점수, 스스로 자리를 찾기 시작하는 점수
const NAME = { top: '톱스핀', back: '백스핀' };
export function doubles(code, pl, ui) {
  const C = CF.cn, st = pl.st, sc = st.scene, Y = C.Y, TY = Y + C.ty, lv = ui.lv ?? 1, D = LV[lv], coach = document.getElementById('coach'), P = V(), Pq = V(); court(C, sc);
  const tell = t => { if (coach.textContent !== t) coach.textContent = t; coach.hidden = !t }, say = (t, ok = 1) => ui.pop(t, ok);
  /* 선수 네 명. t: 0 우리, 1 상대 / k: 1번, 2번 */
  const TOP = [[0x2f7fd0, 0xf08a1c], [0xc62a26, 0x7a2f8a]], ringG = new T.RingGeometry(.78, 1, 40), ring = (c, s, op = .9) => { const r = M(ringG, new T.MeshBasicMaterial({ color: c, transparent: true, opacity: op, depthWrite: false, toneMapped: false }), false); r.rotation.x = -PI / 2; r.scale.setScalar(s); r.visible = false; sc.add(r); return r };
  const badge = (n, c) => { const k = document.createElement('canvas'); k.width = k.height = 96; const x = k.getContext('2d'); x.fillStyle = '#' + c.toString(16).padStart(6, '0'); x.beginPath(); x.arc(48, 48, 42, 0, 7); x.fill(); x.lineWidth = 6; x.strokeStyle = '#fff'; x.stroke(); x.fillStyle = '#fff'; x.font = '700 58px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(n, 48, 52); const s = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(k), depthTest: false, transparent: true, toneMapped: false, fog: false, color: 0xb8b8b8 })); s.scale.setScalar(.3); s.renderOrder = 9; sc.add(s); return s };
  const mk = (t, k) => { const s = t ? -1 : 1, h = place(human({ leg: .4, sleeve: .4, sock: 1, skin: k ? 0xd9a47c : 0xe0b08a, hair: k ? 0x3a2418 : 0x15110f, style: k ? 'long' : 'short', top: TOP[t][k], bottom: 0x1b1f27 }), 0, Y, s * 2, s > 0 ? PI : 0); sc.add(h); return { h, t, k, s, x: 0, z: s * 1.95, vx: 0, vz: 0, ph: R() * 9, sw: 0, hit: null, lock: 0, rl: racket('tt', h, 0), nm: `${k + 1}번`, tag: t ? null : badge(k + 1, TOP[0][k]) } };
  const A = [mk(0, 0), mk(0, 1)], B = [mk(1, 0), mk(1, 1)], ALL = [...A, ...B], ball = mkBall('tt'); sc.add(ball); const tr = new Trail(sc, 0xffffff, .014, 18);
  const me = ring(0xffffff, .36), spot = [ring(0x4dff88, .42), ring(0xffc21a, .42)], land = ring(0x4dff88, .22), sh = M(new T.CircleGeometry(1, 20), new T.MeshBasicMaterial({ color: 0, transparent: true, opacity: .4, depthWrite: false }), false); sh.rotation.x = -PI / 2; sc.add(sh);
  const box = M(new T.PlaneGeometry(.74, 1.33), new T.MeshBasicMaterial({ color: 0x4dff88, transparent: true, opacity: .38, depthWrite: false, toneMapped: false }), false); box.rotation.x = -PI / 2; box.visible = false; sc.add(box);
  /* 서브 차례: [넣는 사람, 받는 사람]. 받은 사람이 다음 서브를 넣습니다 */
  const SEQ = [[A[0], B[0]], [B[0], A[1]], [A[1], B[1]], [B[1], A[0]]];
  const g = { sa: 0, sb: 0, s: 'set', q: 0, warn: 0, c: 0, clk: 0, tm: 0, n: 0, best: 0, tut: 1, ok: 0, extra: 0, P: A[0], O: B[0], me: A[0] }; let path = null, order = [];
  const strict = () => !g.tut && Math.max(g.sa, g.sb) >= STRICT, other = p => (p.t ? B : A)[1 - p.k];
  const turnNo = () => { const n = g.sa + g.sb, D2 = 2 * (TO - 1); return n < D2 ? n >> 1 : (D2 >> 1) + n - D2 }, seq = () => g.tut ? SEQ[g.tut < 3 ? 0 : 1] : SEQ[turnNo() % 4];
  const hud = () => ui.vs({ a: '우리 팀', b: ['클럽 복식조', '성 대표 복식조', '국가대표 복식조'][lv], sa: g.tut ? 0 : g.sa, sb: g.tut ? 0 : g.sb, ra: 0, rb: 0, r: 0, t: g.tut ? '연습' : strict() ? `경고 ${g.warn} / 2` : `${TO}점` });
  let bk = ''; const btns = () => { const [S] = seq(), k = g.s === 'set' ? (S.t ? (strict() ? 'r' : 'w') : 's') : 'p'; const nk = k + (g.tut ? 1 : 0); if (nk === bk) return; bk = nk; const sw = ['g', '선수 바꾸기', 'V'], c = g.tut ? ['c', '연습 넘기기', 'C'] : null; ui.btn((k === 's' ? [['a', '톱스핀 서브', 'Z'], ['b', '백스핀 서브', 'X'], c || ['c', '', 'C'], sw] : k === 'r' ? [['a', '준비 완료', 'Z'], ['b', '', 'X'], ['c', '', 'C'], sw] : [['a', '드라이브', 'Z'], ['b', '짧게', 'X'], c || ['c', '', 'C'], sw]), '방향키로 움직이고 V로 조종할 선수를 바꿔요'); for (const b of document.querySelectorAll('#btns button')) if (b.dataset.k !== 'g' && b.firstChild.nodeType !== 3) b.hidden = true };
  ui.cfg('net'); hud();
  /* 자리 확인: 우리 팀에서 서브를 넣거나 받는 사람이 오른쪽(+x), 짝은 왼쪽 */
  const need = () => { const [S, r] = seq(); return S.t ? r : S }, placed = () => { const p = need(), o = other(p); return p.x > .12 && o.x < -.12 };
  const role = () => seq()[0].t ? '받는' : '서브 넣는';
  const newSet = () => { g.s = 'set'; g.tm = 0; g.said = 0; g.hintOn = 0; path = null; g.n = 0; tr.clear(); for (const p of ALL) { p.hit = null; p.sw = 0; p.lock = 0 } const [S, r] = seq(); if (strict()) g.me = g.me || A[0]; else { const p = need(), o = other(p); g.me = p.x > .12 ? o : p } hud(); btns() };
  const serveBall = (S, r, ax, spin) => {
    order = [S, r, other(S), other(r)]; g.s = 'on'; g.n = 0; S.sw = .3; S.sT = .04; S.hy = 1.1; const f = S.s, a = ball.position.clone(), m = V(f * .36, TY + C.r, f * .75), T1 = .3, sp = spin === 'top';
    path = { a, b: m, T: T1, pk: .05, w: 0, by: S, spin, sv: 1, next: { a: m.clone(), b: V(-f * (.38 + ax * .22), TY + C.r, -f * (sp ? 1.12 : .72)), T: (sp ? .62 : .8) * D.T * (g.tut ? 1.35 : 1), pk: sp ? .24 : .3, w: 0, by: S, spin } }; g.bt = 0; g.b1 = 0; ui.snd('racket'); tr.clear(); tr.c.set(sp ? 0xff8a4a : 0x6ac8ff); say(`${NAME[spin]} 서브!`, 1); if (!g.tut && r.t === 0) g.tip = spin === 'back' ? '백스핀이에요. "짧게"로 받으면 안전해요' : '톱스핀이에요. "드라이브"로 받아쳐요'; else g.tip = ''; g.me = A.find(p => p === r) || order.find((p, i) => i && p.t === 0)
  };
  const nextUp = () => order[(g.n + 1) % 4], mine = p => g.s === 'on' && path && path.two && path.by.t !== p.t;
  const shoot = (p, k, ax, q) => {
    const f = p.s, a = ball.position.clone(), inc = path.spin; if (inc === 'back' && k === 'a' && !p.t) { q -= .4; g.why = '백스핀은 "짧게"로 받아야 안전해요' } else if (inc === 'top' && k === 'b' && !p.t) { q -= .2; g.why = '톱스핀은 튀어 올라요. "드라이브"로 받아 보세요' } else g.why = ''; if (g.tut) q = 1; else if (!p.t) q -= R() < D.er + g.n * .012 ? .8 : 0;
    const b = V(cl(ax, -1, 1) * C.W * .8 + (R() - .5) * (1 - q) * .5, TY + C.r, -f * C.L * (k === 'b' ? .45 : rr(.66, .86))), T0 = (k === 'b' ? .82 : .6) * D.T * (g.tut ? 1.4 : 1) * lerp(1.1, .95, q), s = Math.abs(a.z) / (Math.abs(a.z) + Math.abs(b.z)), y = lerp(a.y, b.y, s); let pk = Math.max(.06, (Y + C.net + (k === 'b' ? .16 : .1) - y) / (4 * s * (1 - s))); if (q < .3 && R() < .75) { if (R() < .6) pk = Math.max(0, pk - .16); else b.z = -f * C.L * 1.22 }
    path = { a, b, T: T0, pk, w: 0, by: p, k, spin: k === 'b' ? 'back' : 'top' }; g.bt = 0; g.b1 = 0; g.n++; g.best = Math.max(g.best, g.n); tr.clear(); tr.c.set(k === 'b' ? 0x6ac8ff : 0xffffff); ui.snd('racket'); g.tip = ''; const n = order[(g.n + 2) % 4]; if (!p.t) { g.me = n; g.ok++ }
  };
  const bounce = () => { const p = path; ui.snd('bounce'); st.spray(p.b.x, p.b.y, p.b.z, { n: 3, size: .1, j: .4, life: .25, a: .4, c: [1, 1, 1] }); if (p.next) { path = p.next; g.bt = 0; return } const dx = p.b.x - p.a.x, dz = p.b.z - p.a.z, k = p.spin === 'back' ? .72 : 1; path = { a: p.b.clone(), b: V(p.b.x + dx * .42 * k, Y + .3, p.b.z + Math.sign(dz) * lerp(.85, 1.15, cl(Math.abs(dz) / 2.6)) * k), T: g.tut ? 1.0 : p.spin === 'back' ? .82 : .74, pk: p.spin === 'back' ? .3 : .42, w: 0, by: p.by, k: p.k, spin: p.spin, two: 1 }; g.bt = 0; g.b1 = 1; g.ai = null };
  /* 칠 수 있는 순간 찾기 */
  const find = (p, win) => { let b = null; for (let u = .02; u <= win; u += .02) { const t = g.bt + u; if (t > path.T) break; at(path, t, Pq); const h = Pq.y - Y; if (h < .5 || h > 1.75 || Pq.z * p.s < .8) continue; const d = Math.hypot(Pq.x - (p.x + p.s * .3), Pq.z - p.z + p.s * .25); if (d > (p.t ? 1 : [1.05, .92, .84][lv])) continue; const e = Math.abs(u - .11) / win * .5 + d * .45; if (!b || e < b.e) b = { e, u, d, p: Pq.clone() } } return b };
  const swing = (p, k, ax, q) => { if (p.hit || p.lock > 0) return; const f = mine(p) && find(p, p.t ? .13 : .3); if (f) { p.hit = { t: f.u, k, ax, at: f.p, q: q ?? cl(1.2 - f.e) }; p.sw = f.u + .28; p.sT = f.u; p.hy = f.p.y - Y; return 1 } if (!p.t) { p.sw = .34; p.sT = .1; p.hy = 1.1; p.lock = .25; if (mine(p)) say('공에 더 가까이!', 0) } };
  const target = p => { const q = path.next || path; if (q.two) { at(q, Math.max(g.bt + .05, q.T * .5), Pq); return { x: Pq.x, z: Pq.z, t: Math.max(0, q.T * .5 - g.bt) } } const dx = q.b.x - q.a.x, dz = q.b.z - q.a.z; return { x: q.b.x + dx * .24, z: q.b.z + Math.sign(dz) * .55, t: (path.next ? path.T - g.bt + q.T : q.T - g.bt) + .37 } };
  const point = (t, msg) => { if (g.s !== 'on') return; g.s = 'dead'; g.c = g.tut ? 1.6 : 1.9; g.w = t; if (g.tut) { say(t ? '괜찮아요, 다시 해 봐요!' : '좋아요!', !t); return } t ? g.sb++ : g.sa++; say(msg + (t ? '' : ' 득점!'), !t); ui.snd(t ? 'bad' : 'good'); if (!t && st.cheer) st.cheer(); if (t && g.why) g.after = g.why; hud(); if (!g.st6 && Math.max(g.sa, g.sb) >= STRICT) { g.st6 = 1; g.after = '이제부터 자리 안내가 사라져요. 스스로 자리를 찾고, 경고 2번이면 1점을 잃어요!' } };
  const warn = why => { const tx = `${why} ${need().nm}이 오른쪽에서 ${seq()[0].t ? '받아야' : '서브해야'} 했어요.`; g.warn++; g.hintOn = 1; g.tm = 0; ui.snd('bad'); if (g.warn >= 2) { g.warn = 0; g.sb++; g.s = 'dead'; g.w = 1; g.c = 2.6; path = null; say('경고 2번! 상대 1점', 0) } else say('경고 1번!', 0); g.after = tx; hud() };
  const over = () => Math.max(g.sa, g.sb) >= TO && Math.abs(g.sa - g.sb) >= 2;
  const startMatch = () => { g.tut = 0; g.ok = 0; g.sa = g.sb = 0; g.after = ''; say('실전 시작!', 1); ui.snd('whistle'); A[0].x = .6; A[1].x = -.6; newSet(); tell('2점마다 서브가 바뀌어요. 바닥 표시를 보고 두 선수의 자리를 옮기세요') };
  /* 안내 글 */
  const guide = () => {
    const [S] = seq(), p = need(), o = other(p);
    if (g.s === 'set') {
      if (g.tut === 1) return p.x <= .12 ? `① 복식 서브는 오른쪽에서 넣어요. ${p.nm}을 초록 자리로 옮기세요` : o.x >= -.12 ? `② 짝은 왼쪽에서 기다려요. ${o.nm}을 노란 자리로 옮기세요` : '③ 서브 버튼을 누르세요! 공은 내 쪽 오른쪽 칸, 상대 쪽 대각선 칸에 차례로 튀어야 해요';
      if (g.tut === 2) return '④ 두 사람이 번갈아 쳐야 해요. 한 번 더 서브해서 세 번 이어 쳐 볼까요?' + (placed() ? '' : ` 먼저 ${p.nm}은 오른쪽, ${o.nm}은 왼쪽으로!`);
      if (g.tut === 3) return placed() ? '⑥ 잘했어요! 이제 상대가 서브를 넣어요' : `⑤ 이번엔 상대 서브예요. 받는 사람은 ${p.nm}! ${p.nm}은 초록 자리, ${o.nm}은 노란 자리로 옮기세요`;
      if (strict()) return g.hintOn || g.tm > 6 ? `힌트: ${p.nm}이 오른쪽에서 ${S.t ? '받아요' : '서브해요'}` + (S.t ? '. 자리를 잡고 준비 완료!' : '') : S.t ? '상대 서브예요. 누가 받을 차례일까요? 자리를 잡고 준비 완료!' : '우리 서브예요. 누가 넣을 차례일까요? 오른쪽에서 서브하세요';
      return placed() ? (S.t ? `${p.nm}이 받을 준비를 해요` : `${p.nm}이 서브해요. 버튼을 누르세요`) : `${role()} 사람은 ${p.nm}! ${p.nm}은 초록 자리, ${o.nm}은 노란 자리로`;
    }
    if (g.s === 'on') { const n = order[(g.n + 1) % 4], u = n.t ? order[(g.n + 2) % 4] : n; if (g.tut) return n.t ? `잘 쳤어요! 다음은 짝인 ${u.nm} 차례예요. 미리 자리를 잡아요` : `${u.nm} 차례예요! 초록 표시로 가서 공이 튀면 치세요`; return g.tip || `${n.t ? '다음은' : '지금은'} ${u.nm} 차례`; }
    return g.after || (g.tut ? '' : ' ')
  };
  const step = (p, dt) => {
    p.lock = Math.max(0, p.lock - dt); p.sw = Math.max(0, p.sw - dt); const o = other(p); let k = p.hit ? .5 : 1; p.x = cl(p.x + p.vx * dt * k, -1.7, 1.7); p.z = cl((p.z + p.vz * dt * k) * p.s, 1.5, 3) * p.s; const dx = p.x - o.x, dz = p.z - o.z, d = Math.hypot(dx, dz); if (d < .5 && p !== g.me && g.s === 'on') { // 자리를 바꿀 때는 서로 지나갈 수 있습니다
      const e = (.5 - d) * .5; p.x += (d > .01 ? dx / d : 1) * e; p.z = cl((p.z + (d > .01 ? dz / d : 0) * e) * p.s, 1.5, 3) * p.s }
    if (p.hit && (p.hit.t -= dt) <= 0) { const h = p.hit; p.hit = null; if (mine(p)) { ball.position.copy(h.at); if (p !== nextUp()) { point(p.t ? 0 : 1, '같은 사람이 이어 쳤어요!'); g.after = '복식은 두 사람이 번갈아 쳐야 해요'; return } shoot(p, h.k, h.ax, h.q); if (!p.t && h.q > .85) say('완벽해요!', 1) } }
  };
  const go = (p, x, z, v, dt) => { const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz), s = Math.min(v, d * 7); p.vx = damp(p.vx, d ? dx / d * s : 0, 13, dt); p.vz = damp(p.vz, d ? dz / d * s : 0, 13, dt) };
  const brain = dt => {
    const [S, r] = seq(); for (const p of B) { if (g.s === 'on') { const n = nextUp(), up = n === p; if (up && path && path.by.t === 0) { const q = target(p); go(p, q.x + .3, q.z - .25, D.v, dt); if (mine(p) && !p.hit && !g.ai) { const f = find(p, .13); if (f && f.u < .1 && g.bt > path.T * .3) { g.ai = 1; const bad = !g.tut && R() < D.miss + g.n * .012 + (path.k === 'a' ? .03 : 0); swing(p, R() < .72 ? 'a' : 'b', rr(.5, 1) * (R() < .5 ? -1 : 1), g.tut ? 1 : bad ? .1 : rr(.6, 1)) } } } else { const o = other(p), sd = (up ? 0 : o.x > 0 ? -1 : 1) * .85; go(p, sd, p.s * 2.35, D.v * .8, dt) } } else { const act = S === p || r === p; go(p, act ? -.6 : .6, p.s * 1.95, D.v, dt) } }
  };
  const anim = (p, dt) => {
    const v = Math.hypot(p.vx, p.vz), run = v > .6; p.ph += dt * (6 + v * 2.4); const w = POSE.run(p.ph, cl(v / 5, .3, .95)), rd = { y: .85, sp: [.26, -.12], nk: [-.16, .08], thL: [-.48, 0, .2], knL: [.7], anL: [-.18], thR: [-.42, 0, -.22], knR: [.7], anR: [-.2], shR: [-.55, 0, -.45], elR: [-1.05], shL: [-.7, 0, .35], elL: [-1.1] }; let q = run ? { ...rd, thL: [w.thL[0] - .1, 0, .12], thR: [w.thR[0] - .1, 0, -.12], knL: w.knL, knR: w.knR, anL: w.anL, anR: w.anR } : rd;
    if (g.s === 'dead' && !g.tut && g.c < 1.5) q = g.w === p.t ? { y: .92, sp: [-.1], nk: [-.15], shR: [-2.6, 0, -.15], elR: [-.5], shL: [-.5, 0, .3], elL: [-1.9] } : { y: .9, sp: [.25], nk: [.4], shR: [.1, 0, -.12], elR: [-.2], shL: [.1, 0, .12], elL: [-.2] };
    if (p.sw > 0) { const u = p.sT + .28 - p.sw, W0 = { ...q, hip: [0, -.6], sp: [.2, -.65], nk: [-.1, .9], shR: [.45, 0, -.95], elR: [-.65], shL: [-1, 0, .3], elL: [-.8] }, W1 = { ...q, hip: [0, .3], sp: [.25, .35], nk: [-.1, -.3], shR: [-1.05, 0, -.1], elR: [-.4], shL: [-.2, 0, .8], elL: [-1.2] }, W2 = { ...q, hip: [0, .55], sp: [.2, .75], nk: [-.1, -.7], shR: [-1.75, .3, .75], elR: [-1.3], shL: [.2, 0, .7], elL: [-1] }; q = clip([[-.05, q], [p.sT * .45, W0], [p.sT, W1], [p.sT + .12, W2], [p.sT + .28, rd]], u) }
    pose(p.h, q, 1 - Math.exp(-dt * (p.sw > 0 ? 45 : 16))); p.h.position.set(p.x, Y, p.z); p.h.rotation.y = p.s > 0 ? PI : 0; plant(p.h, Y, 1); if (p.hit) { const wv = sm(.14, 0, p.hit.t), s = V().setFromMatrixPosition(p.h.J.shR.matrixWorld), d = p.hit.at.clone().sub(s), L = d.length(); d.normalize(); reach(p.h, 'sh', 'R', s.clone().addScaledVector(d, Math.min(.52, Math.max(.2, L - p.rl))), V(p.x + p.s, Y + .3, p.z + p.s), wv) }
    if (p.tag) { p.tag.position.set(p.x, Y + 1.95 + (p === g.me ? Math.abs(Math.sin(g.clk * 5)) * .08 : 0), p.z); p.tag.scale.setScalar(p === g.me ? .34 : .22); p.tag.material.opacity = p === g.me ? 1 : .7 }
  };
  A[0].x = -.7; A[1].x = .7; newSet(); // 연습은 일부러 반대로 서서 시작합니다
  return {
    g, tick(dt0, I) {
      const dt = fx.step(dt0); g.clk += dt; g.c -= dt; btns(); const k = I.take('a') ? 'a' : I.take('b') ? 'b' : null; if (I.take('g') && g.s !== 'end') { g.me = other(g.me); ui.snd('tick') } if (I.take('c') && g.tut) { startMatch(); return }
      let ix = I.x, iz = I.y; const l = Math.hypot(ix, iz); if (l > 1) { ix /= l; iz /= l } const sp = C.v * 1.02;
      for (const p of A) {
        if (p === g.me && l > .1) { p.vx = damp(p.vx, ix * sp, 14, dt); p.vz = damp(p.vz, iz * sp, 14, dt); continue }
        if (g.s === 'on' && path) { const n = order[(g.n + 1) % 4], up = (n.t ? order[(g.n + 2) % 4] : n) === p; if (up && !n.t) { const q = target(p); go(p, q.x - .3, q.z + .25, sp * (g.tut ? .45 : D.help), dt) } else if (up) go(p, p.x * .5, 1.95, sp * .35, dt); else { const o = other(p); go(p, (o.x > p.x ? -1 : 1) * .95, 2.45, sp * .6, dt) } } else go(p, p.x, 1.95, sp * .6, dt)
      }
      brain(dt); for (const p of ALL) step(p, dt);
      if (g.s === 'set') {
        const [S, r] = seq(), ok = placed(); g.tm += dt; const hold = S.t && (!ok || strict() && !g.go); ball.position.set(S.x - S.s * .12, Y + 1.02 + Math.sin(g.clk * 4) * .03, S.z - S.s * .42);
        if (!strict() && l <= .1) { const p = need(), o = other(p); if (p.x > .3 && o.x >= -.12 && g.me === p) g.me = o; else if (o.x < -.3 && p.x <= .12 && g.me === o) g.me = p }
        if (g.go) { if ((g.go -= dt) <= 0) { g.go = 0; serveBall(S, r, rr(-.8, .8), g.tut ? 'top' : R() < .5 ? 'top' : 'back') } }
        else if (S.t) { if (strict()) { if (k) ok ? (g.go = .9, say('준비!', 1)) : warn('자리가 달라요.'); else if (g.tm > 14) warn('시간이 지났어요.') } else if (ok && g.tm > (g.tut ? 1.6 : 1.1)) g.go = .5; else if (!ok) g.tm = Math.min(g.tm, .6) }
        else if (k) { if (ok) serveBall(S, r, Math.abs(I.x) > .25 ? -I.x : rr(-.5, .5), k === 'a' ? 'top' : 'back'); else if (strict()) warn('자리가 달라요.'); else say('먼저 자리를 옮겨요!', 0) } else if (strict() && g.tm > 14) warn('시간이 지났어요.')
      } else if (g.s === 'on' && path) {
        if (k) swing(g.me, k, Math.abs(I.x) > .25 ? cl(I.x * 1.1, -1, 1) : rr(-.4, .4));
        if (g.s === 'on') { g.bt += dt; const z0 = ball.position.z; at(path, g.bt, P); if (!path.sv && z0 * P.z < 0 && P.y < Y + C.net - .01) { const t = path.by.t; path = { a: V(P.x, P.y, z0 > 0 ? .04 : -.04), b: V(P.x, TY + C.r, z0 > 0 ? .25 : -.25), T: .35, pk: 0, w: 0, by: path.by, dead: 1 }; g.bt = 0; ui.snd('net'); point(1 - t, t ? '상대 네트!' : '네트에 걸렸어요') } else { ball.position.copy(P); if (g.bt >= path.T) { const b = path.b, t = path.by.t; if (path.two) point(t, t ? '놓쳤어요' : '상대가 못 받았다!'); else if (!path.next && (Math.abs(b.z) > C.L + .04 || Math.abs(b.x) > C.W + .04)) point(1 - t, t ? '상대 아웃!' : '나갔어요!'); else bounce() } } }
        if (g.tut && g.s === 'on' && !g.adv) { const need = [0, 1, 3, 2][g.tut]; if (g.ok >= need) { g.adv = 1; g.s = 'dead'; g.c = 1.9; g.w = 0; ui.snd('good'); say(['', '번갈아 치기 성공!', '세 번 이어 치기 성공!', '서브 받기 성공!'][g.tut], 1) } }
      } else if (g.s === 'dead') { if (path) { g.bt += dt; at(path, Math.min(g.bt, path.T), P); if (g.bt < path.T) ball.position.copy(P) } if (g.c <= (g.after && !g.tut ? -1.2 : 0)) { g.after = ''; g.ok = 0; if (g.tut) { if (g.adv) { g.adv = 0; g.tut++; if (g.tut > 3) { startMatch(); return } if (g.tut === 3) { A[0].x = .7; A[1].x = -.7 } } newSet() } else if (over()) { g.s = 'end'; g.c = 1.2; say(g.sa > g.sb ? '승리!' : '아쉽게 졌어요', g.sa > g.sb); if (g.sa > g.sb && st.cheer) st.cheer() } else newSet() } } else if (g.s === 'end' && g.c <= 0) { tell(''); this.done = true }
      tell(this.done ? '' : guide()); for (const p of ALL) anim(p, dt);
      if (g.s === 'on') tr.push(ball.position); tr.m.visible = g.s === 'on'; const bx = ball.position, on = Math.abs(bx.x) < .77 && Math.abs(bx.z) < 1.38; sh.position.set(bx.x, on ? TY + .004 : Y + .022, bx.z); sh.scale.setScalar(C.r * 1.6 + cl(bx.y - Y, 0, 4) * .035 + .02);
      me.visible = g.s !== 'end'; me.position.set(g.me.x, Y + .09, g.me.z); me.material.color.set(TOP[0][g.me.k]); const show = g.s === 'set' && (!strict() || g.hintOn); spot[0].visible = spot[1].visible = show; spot[0].position.set(.6, Y + .085, 1.95); spot[1].position.set(-.6, Y + .085, 1.95);
      const [S] = seq(); box.visible = (g.tut === 1 || g.tut === 2) && g.s === 'set' && placed() || g.tut === 3 && g.s === 'set' && placed(); box.position.set(S.t ? .38 : -.38, TY + .006, (S.t ? 1 : -1) * .685);
      const up = g.s === 'on' && path && path.by.t === 1 ? nextUp() : null; land.visible = !!up && up.t === 0 && lv < 2; if (land.visible) { const q = target(up); land.position.set(q.x, Y + .095, q.z); land.scale.setScalar(.2 * (1 + cl(q.t) * .9)); land.material.color.set(q.t < .3 ? 0x4dff88 : 0xffc21a) }
      const w = wide(1.45), mx = (A[0].x + A[1].x) / 2; look(V(.2 + mx * .3, 3.15 * (.6 + .4 * w), 5.0 * w), V(mx * .2 + bx.x * .06, .74, -.35), dt0, 5, C.fov); fx.apply(); st.follow(0, 0, 0)
    },
    bot(I, sk = 1) { // 시험용 자동 조종
      I.x = I.y = 0; if (g.s === 'set') { const p = need(), o = other(p), w = p.x <= .3 ? p : o.x >= -.3 ? o : null; if (w) { if (g.me !== w) { I.hit('g'); return } I.x = w === p ? 1 : -1; return } if (R() < .06 && !g.go) I.hit(R() < .5 ? 'a' : 'b'); return }
      if (g.s !== 'on' || !path || path.by.t === 0) return; const p = nextUp(); if (g.me !== p) { I.hit('g'); return } const q = target(p); I.x = cl((q.x - .3 - p.x) * 4, -1, 1) * sk; I.y = cl((q.z + .25 - p.z) * 4, -1, 1) * sk; if (mine(p) && !p.hit && p.lock <= 0) { const f = find(p, .3); if (f && f.u < .13 + (1 - sk) * rr(-.1, .14)) { const key = R() < sk ? (path.spin === 'back' ? 'b' : 'a') : R() < .5 ? 'a' : 'b'; I.x = rr(-1, 1); I.hit(key) } }
    },
    score: () => cl(g.sa > g.sb ? 74 + (g.sa - g.sb) * 2.5 + Math.min(6, g.best * .5) : 14 + g.sa * 5, 5, 100), won: () => g.sa > g.sb, text: () => `복식 ${g.sa} : ${g.sb} ${g.sa > g.sb ? '승리' : '패배'}`
  }
}
