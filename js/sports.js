// 나라마다 어떤 경기 엔진을 쓰는지 정합니다. 새 종목은 여기에 한 줄 더하면 됩니다.
import { taekwondo, fencing } from './fight.js';
import { rally, sepak } from './net.js';
import { penalty, polo } from './shoot.js';
import { cycling, steeple } from './race.js';
import { surf, luge } from './ride.js';
import { discus, ribbon } from './field.js';
export { resetCam } from './fx.js';
export const SPORT = { kr: taekwondo, it: fencing, cn: rally, gb: rally, id: rally, my: sepak, br: penalty, hu: polo, fr: cycling, ke: steeple, au: surf, de: luge, gr: discus, ru: ribbon };
export const OWN = { au: 1, de: 1 }; // 경기 전용 장면을 따로 쓰는 나라
