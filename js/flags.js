// 국기: 진짜 하나 + 살짝 바꾼 가짜 셋, 국기 그리기 채점
import { SVG } from './flagsvg.js';
const parts = s => { const m = s.match(/^<svg([^>]*)>([\s\S]*)<\/svg>$/), v = m[1].match(/viewBox="([^"]+)"/)[1].split(/[ ,]+/).map(Number); return { v, b: m[2] } };
const wrap = (v, body) => `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="${v.join(' ')}" width="${Math.round(v[2] / v[3] * 400)}" height="400">${body}</svg>`;
const url = s => 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s);
const P = {}; for (const c in SVG) P[c] = parts(SVG[c]);
const real = c => wrap(P[c].v, P[c].b);
const mirror = c => { const { v, b } = P[c]; return wrap(v, `<g transform="translate(${2 * v[0] + v[2]} 0) scale(-1 1)">${b}</g>`) };
const flip = c => { const { v, b } = P[c]; return wrap(v, `<g transform="translate(0 ${2 * v[1] + v[3]}) scale(1 -1)">${b}</g>`) };
const turn = c => { const { v, b } = P[c]; return wrap(v, `<g transform="rotate(180 ${v[0] + v[2] / 2} ${v[1] + v[3] / 2})">${b}</g>`) };
// 색 바꾸기: {원래색: 새색}
const swap = (c, m) => wrap(P[c].v, P[c].b.replace(new RegExp(Object.keys(m).join('|'), 'g'), x => m[x]));
const bars = (cs, vert, v = [0, 0, 3, 2]) => wrap(v, cs.map((k, i) => vert ? `<rect x="${v[2] * i / cs.length}" width="${v[2] / cs.length}" height="${v[3]}" fill="${k}"/>` : `<rect y="${v[3] * i / cs.length}" width="${v[2]}" height="${v[3] / cs.length}" fill="${k}"/>`).join(''));
const krTae = '<g transform="rotate(-56.31)"><circle fill="#cd2e3a" r="12"/><path fill="#0047a0" d="M0-12A6 6 0 000 0a6 6 0 010 12 12 12 0 010-24z"/></g>';
const FAKE = {
  kr: () => [wrap(P.kr.v, `<g transform="scale(-1 1)">${P.kr.b}</g><circle r="12.6" fill="#fff"/>${krTae}`), swap('kr', { '#cd2e3a': '#0047a0', '#0047a0': '#cd2e3a' }), turn('kr')],
  cn: () => [mirror('cn'), wrap(P.cn.v, P.cn.b.replace(/<use[^>]*translate\(12,7\)[^>]*>/, '')), flip('cn')],
  my: () => [swap('my', { '#cc0001': '#010066', '#010066': '#cc0001' }), swap('my', { '#cc0001': '#fff', '#fff': '#cc0001' }), mirror('my')],
  id: () => [flip('id'), bars(['#CE1126', '#fff'], true), bars(['#CE1126', '#fff', '#CE1126'])],
  au: () => [mirror('au'), wrap(P.au.v, P.au.b.replace('<g fill="#fff">', '<g fill="#e4002b">')), wrap(P.au.v, P.au.b.replace(/<use xlink:href="#d"[^>]*>/, ''))],
  gr: () => [mirror('gr'), swap('gr', { '#0D5EAF': '#fff', '#FFF': '#0D5EAF' }), wrap(P.gr.v, '<rect fill="#0D5EAF" width="27" height="18"/><path stroke="#fff" stroke-width="1.38" d="M10 2.08H27M10 4.85H27M10 7.6H27M0 10.4H27M0 13.15H27M0 15.9H27"/><rect width="10.4" height="9.7" fill="#0D5EAF"/><path stroke="#fff" stroke-width="2" d="M5.2 0V9.7M0 4.850H10.4"/>')],
  it: () => [mirror('it'), bars(['#009246', '#fff', '#ff883e'], true), bars(['#009246', '#fff', '#ce2b37'])],
  hu: () => [flip('hu'), bars(['#fff', '#436F4D', '#CD2A3E'], false, P.hu.v), bars(['#CD2A3E', '#fff', '#436F4D'], true, P.hu.v)],
  de: () => [flip('de'), bars(['#D00', '#000', '#FFCE00'], false, P.de.v), bars(['#000', '#FFCE00', '#D00'], true, P.de.v)],
  gb: () => [mirror('gb'), wrap(P.gb.v, P.gb.b.replace('clip-path="url(#b)" stroke="#C8102E"', 'stroke="#C8102E"').replace('stroke-width="4"', 'stroke-width="2.4"')), swap('gb', { '#012169': '#C8102E', '#C8102E': '#012169' })],
  fr: () => [mirror('fr'), bars(['#fff', '#002395', '#ED2939'], true), bars(['#002395', '#fff', '#ED2939'])],
  ru: () => [flip('ru'), bars(['#0039a6', '#fff', '#d52b1e']), bars(['#fff', '#d52b1e', '#0039a6'])],
  br: () => [mirror('br'), swap('br', { '#009b3a': '#fedf00', '#fedf00': '#009b3a', '#009B3A': '#fedf00', '#FEDF00': '#009b3a' }), turn('br')],
  ke: () => [flip('ke'), swap('ke', { '#b00': '#060', '#060': '#b00' }), wrap(P.ke.v, P.ke.b.replace('<rect x="-120" y="-80" width="240" height="48"/>', '<rect x="-120" y="-80" width="240" height="48" fill="#b00"/>').replace('<path fill="#b00"', '<path fill="#000"'))]
};
export const flagURL = c => url(real(c));
export const fakes = c => FAKE[c]().map(url);
export const ratio = c => P[c].v[2] / P[c].v[3];
export const load = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u });

/* ── 그리기 ── keep: 미리 그려 주는 부분(비율), bg: 종이 색, pal: 물감
   line: 있으면 네모와 붓 대신 직선 도구만 쓴다. w 굵기, gap 하얀 선 굵기(높이 비율), snap 이 각도에 가까우면 딱 맞춘다(도) */
const W = '#ffffff';
export const DRAW = {
  kr: { keep: [['c', .5, .5, .1701]], pal: ['#cd2e3a', '#0047a0', '#000000'], line: { w: 2 / 48, gap: 1 / 48, snap: [56.31, -56.31] }, say: '손가락을 대고 끌면 곧은 선이 그어져요. 네 귀퉁이의 괘를 그려요. 끊어진 곳은 짧게 두 번 긋거나 하얀 선으로 끊어요.' },
  cn: { pal: ['#de2910', '#ffde00', '#0047a0'], say: '바탕을 칠하고 별 다섯 개를 그려요.' },
  my: { keep: [['r', 0, 0, .5, .5714]], pal: ['#cc0001', '#010066', '#ffcc00'], say: '줄무늬를 그려요. 무슨 색부터 시작했나요?' },
  id: { pal: ['#ce1126', '#0047a0', '#ffde00'], say: '두 색의 순서를 떠올려 보세요.' },
  au: { keep: [['r', 0, 0, .5, .5]], bg: '#012169', pal: ['#012169', '#e4002b', '#ffcc00'], say: '별을 알맞은 자리에 그려요. 모두 여섯 개예요.' },
  gr: { keep: [['r', 0, 0, .3704, .5556]], pal: ['#0d5eaf', '#ce1126', '#ffde00'], say: '줄무늬를 이어 그려요.' },
  it: { pal: ['#009246', '#ce2b37', '#ff883e', '#0047a0'], say: '세 색의 순서를 떠올려 보세요.' },
  hu: { pal: ['#436f4d', '#cd2a3e', '#0047a0'], say: '가로일까요, 세로일까요?' },
  de: { pal: ['#000000', '#dd0000', '#ffce00'], say: '세 색의 순서를 떠올려 보세요.' },
  gb: { keep: [['r', 0, 0, .5, 1]], pal: ['#012169', '#c8102e', '#ffce00'], say: '왼쪽 절반을 보고 오른쪽을 완성해요.' },
  fr: { pal: ['#002395', '#ed2939', '#009246'], say: '세 색의 순서를 떠올려 보세요.' },
  ru: { pal: ['#0039a6', '#d52b1e', '#ffce00'], say: '세 색의 순서를 떠올려 보세요.' },
  br: { keep: [['c', .5, .5, .1767]], pal: ['#009b3a', '#fedf00', '#002776'], say: '바탕과 가운데 도형을 그려요.' },
  ke: { keep: [['r', .4, 0, .2, 1]], pal: ['#000000', '#bb0000', '#006600'], say: '가운데 방패를 보고 양쪽 줄무늬를 완성해요.' }
};
function shape(x, k, w, h) { x.beginPath(); if (k[0] === 'c') x.arc(k[1] * w, k[2] * h, k[3] * w, 0, 7); else x.rect(k[1] * w, k[2] * h, k[3] * w, k[4] * h) }
export function stencil(ctx, c, img, w, h) { for (const k of DRAW[c].keep || []) { ctx.save(); shape(ctx, k, w, h); ctx.clip(); ctx.drawImage(img, 0, 0, w, h); ctx.restore() } }
const GW = 120, rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
export function grade(c, img, canvas) {
  const GH = Math.round(GW / ratio(c)), d = DRAW[c], pal = [W, ...d.pal].map(rgb), n = GW * GH;
  // 두 그림을 같은 크기로 맞춘 뒤 점을 뽑아 읽는다. 부드럽게 줄이면 검은 선 가장자리의 회색이 파랑으로 읽힌다
  const cls = src => { const big = document.createElement('canvas'); big.width = canvas.width; big.height = canvas.height; big.getContext('2d').drawImage(src, 0, 0, big.width, big.height); const k = document.createElement('canvas'); k.width = GW; k.height = GH; const x = k.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = false; x.drawImage(big, 0, 0, GW, GH); const a = x.getImageData(0, 0, GW, GH).data, o = new Uint8Array(n); for (let i = 0; i < n; i++) { let b = 1e9; pal.forEach((p, j) => { const e = (a[i * 4] - p[0]) ** 2 + (a[i * 4 + 1] - p[1]) ** 2 + (a[i * 4 + 2] - p[2]) ** 2; if (e < b) { b = e; o[i] = j } }) } return o };
  const k = document.createElement('canvas'); k.width = GW; k.height = GH; const kx = k.getContext('2d', { willReadFrequently: true }); kx.fillStyle = '#000'; for (const s of d.keep || []) { shape(kx, s, GW, GH); kx.fill() } const mk = kx.getImageData(0, 0, GW, GH).data;
  const A = cls(img), B = cls(canvas), r = 3, bg = d.bg ? 1 + d.pal.indexOf(d.bg) : -1;
  const near = (M, j) => { const o = new Uint8Array(n); for (let y = 0; y < GH; y++)for (let x = 0; x < GW; x++)if (M[y * GW + x] === j) for (let v = -r; v <= r; v++)for (let u = -r; u <= r; u++) { const X = x + u, Y = y + v; if (X >= 0 && Y >= 0 && X < GW && Y < GH) o[Y * GW + X] = 1 } return o };
  let sum = 0, ws = 0;
  for (let j = 0; j < pal.length; j++) {
    let a = 0, b = 0, ha = 0, hb = 0; const na = near(A, j), nb = near(B, j);
    for (let i = 0; i < n; i++) { if (mk[i * 4 + 3] > 99) continue; if (A[i] === j) { a++; ha += nb[i] } if (B[i] === j) { b++; hb += na[i] } }
    if (a < n * .004) { if (b - a > n * .03) { const w = Math.sqrt(b / n) * .5; ws += w } continue }
    const re = ha / a, pr = b ? hb / b : 0, f = re + pr ? 2 * re * pr / (re + pr) : 0, w = Math.sqrt(a / n) * (j === bg ? .12 : j === 0 && d.keep && a > n * .5 ? .15 : 1); sum += f * w; ws += w
  }
  return Math.round(100 * Math.max(0, Math.min(1, (sum / ws - .35) / .6)));
}
