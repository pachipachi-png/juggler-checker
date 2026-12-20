// トップ（index.html）と全機種一覧（list/index.html）の機種リストを静的HTMLとして書き込む（検索エンジン・JS無し向け）。
// 使い方：リポジトリのルートで  node tools/build_lists.js [YYYY-MM-DD]
// machines.js を変えたら必ず実行する。日付を省くと今日（日本時間）で「新台」を判定する。
const fs = require('fs'), vm = require('vm'), path = require('path');
const R = path.join(__dirname, '..');
const ctx = { console }; ctx.globalThis = ctx; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(R, 'machines.js'), 'utf8') + '\n;this.MACHINES=MACHINES;this.SERIES=SERIES;this.MAKER_GROUP=MAKER_GROUP;', ctx);
vm.runInContext(fs.readFileSync(path.join(R, 'lists.js'), 'utf8'), ctx);
const day = process.argv[2] || new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
const today = new Date(day + 'T12:00:00+09:00');
const put = (s, tag, html) => {
  const re = new RegExp('<!--' + tag + '-->[\\s\\S]*?<!--/' + tag + '-->');
  if (!re.test(s)) throw new Error('marker not found: ' + tag);
  return s.replace(re, () => '<!--' + tag + '-->' + html + '<!--/' + tag + '-->');
};
const t = ctx.SSList.renderTop(today), l = ctx.SSList.renderList();
let top = fs.readFileSync(path.join(R, 'index.html'), 'utf8');
top = put(top, 'NEW', '\n' + t.newHtml + '\n');
top = put(top, 'EASY', '\n' + t.easyHtml + '\n');
top = put(top, 'HOT', '\n' + t.hotHtml + '\n');
top = put(top, 'ALL', `全機種一覧を見る（${t.total}機種・メーカー別）`);
fs.writeFileSync(path.join(R, 'index.html'), top);
let ls = fs.readFileSync(path.join(R, 'list/index.html'), 'utf8');
ls = put(ls, 'COUNT', `設定判別できる${l.total}機種`);
ls = put(ls, 'JUMP', l.jump);
ls = put(ls, 'EASE', '\n' + l.byEase + '\n');
ls = put(ls, 'LIST', '\n' + l.body + '\n');
fs.writeFileSync(path.join(R, 'list/index.html'), ls);
// スマホに古い machines.js / lists.js が残って新しい機種が出ないことがあるので、中身のハッシュを ?v= に付ける（2026-12-17）
const crypto = require('crypto');
const hv = f => crypto.createHash('md5').update(fs.readFileSync(path.join(R, f))).digest('hex').slice(0, 8);
const vm_ = hv('machines.js'), vl_ = hv('lists.js');
for (const f of ['index.html', 'list/index.html']) {
  let h = fs.readFileSync(path.join(R, f), 'utf8');
  h = h.replace(/(src="(?:\.\.\/)?machines\.js)(\?v=[0-9a-f]+)?"/, '$1?v=' + vm_ + '"').replace(/(src="(?:\.\.\/)?lists\.js)(\?v=[0-9a-f]+)?"/, '$1?v=' + vl_ + '"');
  fs.writeFileSync(path.join(R, f), h);
}
console.log('基準日', day, '新台', t.newCount, '全', t.total);
// 各機種ページ下の「ほかの機種の設定判別」リンクも作り直す
require('./build_related.js');
// 解説セクションの「続きを読む」折りたたみも付け直す（新しく解説を足したページ用）
require('./build_guide_fold.js');

// コラム「設定6濃厚の演出 一覧」も作り直す
try { require('child_process').execSync('python3 tools/build_s6.py', { cwd: R, stdio: 'inherit' }); } catch (e) { console.log('settei6 作成失敗', e.message); }

// AI向けのサイト案内（/llms.txt）も作り直す
try { require('child_process').execSync('python3 tools/build_llms.py', { cwd: R, stdio: 'inherit' }); } catch (e) { console.log('llms.txt 作成失敗', e.message); }
