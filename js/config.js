// 우리 반 함께하기 연결 설정
// 파이어베이스 콘솔 → 프로젝트 설정 → 내 앱(웹)에서 받은 값을 아래 따옴표 안에 붙여 넣으세요.
// 넣는 방법은 README.md의 "우리 반 30명 함께하기 준비"에 순서대로 적혀 있습니다.
// 이 값들은 웹 앱의 주소표 같은 것이라 공개되어도 됩니다. 보호는 database.rules.json의 규칙이 맡습니다.
export const FIREBASE = {
  apiKey: 'AIzaSyAheKVOYgiTRaVWF-GrxVAnGeIQ3P8Jy-8',
  authDomain: 'jigumarble.firebaseapp.com',
  databaseURL: 'https://jigumarble-default-rtdb.asia-southeast1.firebasedatabase.app',
  projectId: 'jigumarble',
  appId: '1:253123983543:web:c5d95f16fc3af180027532'
};
export const MAX_PLAYERS = 40; // 한 반에 들어올 수 있는 최대 인원
