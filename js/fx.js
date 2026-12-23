// 손맛: 멈칫(타격 순간 정지), 느린 화면, 화면 흔들림, 시점
import { T, cam, cl } from './world.js';
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = Math.random, rr = (a, b) => a + R() * (b - a), PI = Math.PI;
export const fx = { st: 0, sl: 0, ra: 1, sk: 0, reset() { this.st = this.sl = this.sk = 0 }, stop(t) { this.st = Math.max(this.st, t) }, slow(t, r = .25) { this.sl = t; this.ra = r }, shake(a) { this.sk = Math.min(.5, this.sk + a) }, step(dt) { this.sk *= Math.exp(-dt * 8); if (this.st > 0) { this.st -= dt; return dt * .02 } if (this.sl > 0) { this.sl -= dt; return dt * this.ra } return dt }, apply() { if (this.sk > .002) { cam.position.x += (R() - .5) * this.sk; cam.position.y += (R() - .5) * this.sk; cam.rotation.z += (R() - .5) * this.sk * .12 } } };
export const eye = { p: null, l: null, f: 50 }; export const resetCam = () => { eye.p = eye.l = null; eye.f = 50; fx.reset() };
export const look = (p, l, dt, k = 4, fov) => { const e = 1 - Math.exp(-dt * k); if (eye.p) { eye.p.lerp(p, e); eye.l.lerp(l, e) } else { eye.p = p.clone(); eye.l = l.clone() } if (fov !== undefined) eye.f += (fov - eye.f) * e; if (Math.abs(cam.fov - eye.f) > .01) { cam.fov = eye.f; cam.updateProjectionMatrix() } cam.up.set(0, 1, 0); cam.position.copy(eye.p); cam.lookAt(eye.l) };
export const wide = (a = 1.5) => cam.aspect < 1 ? a : cam.aspect < 1.4 ? 1.12 : 1;
export const M = (g, m, sh = true) => { const o = new T.Mesh(g, m); o.castShadow = sh; o.receiveShadow = sh; return o };
export const place = (h, x, y, z, ry) => { h.position.set(x, y, z); h.rotation.y = ry; return h };
export const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-dt * k));
