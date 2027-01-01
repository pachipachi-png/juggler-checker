# AI向けのサイト案内 /llms.txt を machines.js と各ページから作る。
# 使い方: python3 tools/build_llms.py（リポジトリのルートで）
import re, os, subprocess, json
js = subprocess.check_output(['node', '-e', "const fs=require('fs');const vm=require('vm');const c={};vm.createContext(c);vm.runInContext(fs.readFileSync('machines.js','utf8')+';this.M=MACHINES;',c);console.log(JSON.stringify(c.M))"])
M = [x for x in json.loads(js) if x.get('status') == 'ready']
B = 'https://pachipachi-png.com/'
def title(path):
    f = path + 'index.html'
    if not os.path.exists(f): return ''
    t = re.search(r'<title>([^<]*)', open(f, encoding='utf-8').read())
    return t.group(1).replace(' | 設定示唆くん', '').strip() if t else ''
out = ['# 設定示唆くん', '',
       '> パチスロの設定判別ツール集（日本語）。機種ごとに、回転数と初当り・小役などの回数を入れると設定1〜6の確率をベイズ計算で出し、終了画面・トロフィーなどの「〇以上濃厚」の示唆で絞り込めます。数値と示唆は複数の解析サイトで一致したものだけを使っています。無料・登録不要。', '',
       '各機種のページには、設定差の表・機械割・判別のしやすさ（3000Gで高設定を見抜ける割合のシミュレーション）・打ち方・天井が載っています。「/shuryo/」のページは、終了画面・アイキャッチなどの示唆を画像と文字で一覧にしたものです。', '',
       '## 機種別の設定判別ツール', '']
gal = []
for x in M:
    p = x['path']
    e = x.get('ease') or {}
    note = f"（判別のしやすさ：{ {'easy':'しやすい','normal':'普通','hard':'しにくい'}.get(e.get('lv'),'') }／効く項目：{e.get('key','')}）" if e else ''
    out.append(f"- [{x['name']}]({B}{p}): {x.get('sub','')}{note}")
    if os.path.exists(p + 'shuryo/index.html'):
        gal.append(f"- [{title(p + 'shuryo/') or x['name']}]({B}{p}shuryo/)")
out += ['', '## 終了画面・アイキャッチなどの示唆一覧（画像つき）', ''] + gal
out += ['', '## サイトについて', '',
        f'- [判別の仕組み]({B}howto.html): 計算方法と注意点',
        f'- [設定6濃厚の演出 一覧（全機種）]({B}column/settei6/): 機種ごとの「設定6濃厚」「5以上濃厚」「4以上濃厚」の終了画面・トロフィー・ボイス',
        f'- [バジリスク4はどこで何をする？]({B}column/basilisk4-flow/): スマスロ バジリスク4の通常時・破幻ライン・CZ・BT（胎動の刻・争忍の刻・報酬ジャッジ）・BT後32Gのやることまとめ',
        f'- [解析待ちの今こそ破幻チャレンジ未発動を少し甘く狙う理由]({B}column/basilisk4-hagen/): バジリスク4の実戦記。破幻チャレンジの恩恵（公表値）と破幻ライン短縮の予想',
        f'- [機種一覧]({B}list/)',
        f'- [運営者情報]({B}about.html)',
        f'- [全機種の設定差の要点（テキスト）]({B}llms-full.txt)', '',
        '注意：示唆の出方は店舗のカスタムで変わることがあります。「確定」ではなく「濃厚」と表記しています。18歳未満の方は遊技できません。', '']
open('llms.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('llms.txt', len(M), 'machines,', len(gal), 'galleries')

# llms-full.txt：各機種ページの「設定差の要点」（ページ内の .facts）をまとめたもの
full = ['# 設定示唆くん：機種別の設定差の要点', '', '> 各機種ページの「設定差・機械割」欄の要点を文章でまとめたものです。数値は解析サイトの公表値（2サイト以上で一致したもの）。詳しい表・出典・時点は各ページにあります。', '']
nf = 0
for x in M:
    f = x['path'] + 'index.html'
    if not os.path.exists(f): continue
    t = re.search(r'<section class="facts"[^>]*><p>(.*?)</p></section>', open(f, encoding='utf-8').read())
    if not t: continue
    full += [f"## {x['name']}", '', f"{B}{x['path']}", '', re.sub(r'<[^>]+>', '', t.group(1)).replace('&amp;', '&'), '']
    nf += 1
full += ['注意：示唆の出方は店舗のカスタムで変わることがあります。「確定」ではなく「濃厚」と表記しています。18歳未満の方は遊技できません。', '']
open('llms-full.txt', 'w', encoding='utf-8').write('\n'.join(full))
print('llms-full.txt', nf, 'machines')
