# コラム「設定6濃厚の演出 一覧」（/column/settei6/）を、各機種のデータファイル（tools/design_a/<key>.py）の
# checks（2サイト以上で一致した「〇以上濃厚」の判別ボタン）から自動で作る。
# 使い方: python3 tools/build_s6.py（リポジトリのルートで。build_lists.js からも呼ばれる）
import os, re, json, glob, datetime, subprocess, html as H

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
js = subprocess.check_output(['node', '-e', "const fs=require('fs');const vm=require('vm');const c={};vm.createContext(c);vm.runInContext(fs.readFileSync('machines.js','utf8')+';this.M=MACHINES;',c);console.log(JSON.stringify(c.M))"])
MS = {x['path'].strip('/'): x for x in json.loads(js) if x.get('status') == 'ready'}

def clean(t):
    t = re.sub(r'<br\s*/?>', '', t)
    t = re.sub(r'<[^>]+>', '', t)
    return t.strip()

def grpname(g):
    g = re.sub(r'（[^）]*）$', '', clean(g))
    return g.strip()

def bucket(allow):
    try:
        s = sorted(int(x) for x in allow.split(',') if x.strip())
    except ValueError:
        return None
    if s == [6]: return '6'
    if s == [5, 6]: return '5'
    if s == [4, 5, 6]: return '4'
    return None

rows = []
for f in sorted(glob.glob('tools/design_a/*.py')):
    key = os.path.basename(f)[:-3]
    if key not in MS or not os.path.exists(f'{key}/index.html'):
        continue
    g = {}
    try:
        exec(open(f, encoding='utf-8').read(), g)
    except Exception:
        continue
    m = g.get('m')
    if not isinstance(m, dict):
        continue
    b = {'6': [], '5': [], '4': []}
    for grp, cols, items in m.get('checks', []):
        gn = grpname(grp)
        for it in items:
            lb, al = it[0], it[1]
            k = bucket(al)
            if not k:
                continue
            lab = clean(lb)
            txt = lab if (gn and gn in lab) else (f'{gn}：{lab}' if gn else lab)
            if txt not in b[k]:
                b[k].append(txt)
    if not any(b.values()):
        continue
    x = MS[key]
    rows.append(dict(key=key, name=x['name'], hot=x.get('hot', 999), b=b,
                     gal=os.path.exists(f'{key}/shuryo/index.html')))
rows.sort(key=lambda r: r['hot'])

N = len(rows)
n6 = sum(1 for r in rows if r['b']['6'])
alltxt = [t for r in rows for t in r['b']['6']]
def cnt(*ws): return sum(1 for r in rows if any(any(w in t for w in ws) for t in r['b']['6']))
kinds = [('終了画面', cnt('終了画面', '終了', 'エンディング')), ('トロフィー', cnt('トロフィー', 'クジラッキー')),
         ('獲得枚数表示', cnt('枚')), ('ボイス', cnt('ボイス')), ('キャラ紹介', cnt('キャラ紹介', '紹介'))]
kinds = [k for k in kinds if k[1]]
kinds.sort(key=lambda k: -k[1])
today = datetime.date.today()
tstr = f'{today.year}年{today.month}月{today.day}日'
URL = 'https://pachipachi-png.com/column/settei6/'
title = f'設定6濃厚の演出 一覧｜全{N}機種の終了画面・トロフィー・ボイス'
desc = f'スマスロ・パチスロ{N}機種の「設定6濃厚」「設定5以上濃厚」「設定4以上濃厚」になる終了画面・トロフィー・獲得枚数表示・ボイスを機種ごとに一覧にしました。2つ以上の解析サイトで一致したものだけを載せています。'

def li(items): return ''.join(f'<li>{H.escape(t)}</li>' for t in items)
sec = ''
for r in rows:
    b = r['b']
    body = ''
    for k, lab in (('6', '設定6濃厚'), ('5', '設定5以上濃厚'), ('4', '設定4以上濃厚')):
        if b[k]:
            body += f'<div class="bk k{k}"><span class="tg">{lab}</span><ul>{li(b[k])}</ul></div>'
    links = f'<a href="../../{r["key"]}/">設定判別ツール</a>'
    if r['gal']:
        links += f'<a href="../../{r["key"]}/shuryo/">画面の画像一覧</a>'
    sec += f'<section class="mc" id="{r["key"]}"><h3>{H.escape(r["name"])}</h3>{body}<p class="ml">{links}</p></section>\n'

kindtxt = '、'.join(f'{k}（{n}機種）' for k, n in kinds[:4])
art = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
    "inLanguage": "ja", "datePublished": "2026-12-16", "dateModified": today.isoformat(), "mainEntityOfPage": URL,
    "author": {"@type": "Organization", "name": "設定示唆くん"},
    "publisher": {"@type": "Organization", "name": "設定示唆くん", "url": "https://pachipachi-png.com/"}}, ensure_ascii=False)
toc = ''.join(f'<a href="#{r["key"]}">{H.escape(re.sub(r"^(スマスロ|Lパチスロ|L|スロット)\s*", "", r["name"]))}</a>' for r in rows)

page = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} | 設定示唆くん</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{URL}">
<meta property="og:title" content="{title} | 設定示唆くん">
<meta property="og:description" content="出たら設定6濃厚の画面・演出を、{N}機種まとめて。">
<meta property="og:image" content="https://pachipachi-png.com/ogp.png">
<meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&display=swap" rel="stylesheet">
<style>
:root{{--bg:#0d0d0f;--panel:#17171b;--line:#2c2c33;--amber:#ffb21e;--text:#ecebe6;--muted:#8d8c94;}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font-family:'Noto Sans JP',sans-serif;line-height:1.8;padding:28px 16px 60px}}
.wrap{{max-width:600px;margin:0 auto}}
.crumb{{font-size:12px;color:var(--muted)}} .crumb a{{color:var(--muted)}}
h1{{font-size:23px;line-height:1.45;margin:10px 0 4px;font-weight:900}}
.upd{{font-size:12px;color:var(--muted);margin-bottom:18px}}
.lead{{border:1px solid var(--amber);background:#1d1606;padding:14px 16px;margin-bottom:22px}}
.lead b{{color:var(--amber);font-size:17px;display:block;margin-bottom:4px}}
.lead p{{margin:0;font-size:14px}}
h2{{font-size:17px;margin:30px 0 10px;padding-left:10px;border-left:4px solid var(--amber)}}
p{{font-size:14.5px;margin:0 0 12px}}
.toc{{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px}}
.toc a{{font-size:12px;color:var(--text);border:1px solid var(--line);padding:2px 8px;text-decoration:none}}
.mc{{background:var(--panel);border:1px solid var(--line);padding:12px 14px;margin:0 0 12px}}
.mc h3{{font-size:15.5px;margin:0 0 8px}}
.bk{{display:flex;gap:10px;margin:0 0 6px;font-size:13.5px}}
.bk .tg{{flex:0 0 7.2em;font-size:12px;font-weight:700;color:var(--muted);padding-top:1px}}
.bk.k6 .tg{{color:var(--amber)}}
.bk ul{{margin:0;padding-left:1.1em}} .bk li{{margin-bottom:2px}}
.ml{{margin:8px 0 0;font-size:12.5px}} .ml a{{margin-right:14px}}
.note{{font-size:12.5px;color:var(--muted)}}
a{{color:var(--amber)}}
footer{{margin-top:40px;border-top:1px solid var(--line);padding-top:14px;font-size:12px;color:var(--muted)}}
footer a{{color:var(--muted);margin-right:12px}}
</style>
<script type="application/ld+json">{art}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9150472731628445" crossorigin="anonymous"></script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-ZFM94DE8Y3"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-ZFM94DE8Y3');</script>
</head>
<body>
<div class="wrap">
<div class="crumb"><a href="../../">設定示唆くん</a> › コラム</div>
<h1>設定6濃厚の演出 一覧<br>全{N}機種の終了画面・トロフィー・ボイス</h1>
<div class="upd">{tstr}更新　設定示唆くん運営</div>

<div class="lead"><b>{n6}機種に「出たら設定6濃厚」の演出がある。</b><p>掲載している{N}機種の判別ページから、「設定6濃厚」「設定5以上濃厚」「設定4以上濃厚」になる画面・演出を集めました。多いのは{kindtxt}です。2つ以上の解析サイトで一致したものだけを載せています。</p></div>

<h2>この一覧の見方</h2>
<p>「濃厚」は、解析サイトで「その設定以上でしか出ない」とされている演出です。各機種の判別ツールでボタンを押すと、その設定より下の確率が0%になります。期待度が上がるだけの「示唆」（高設定示唆・偶数示唆など）はここには入れていません。それらは各機種の画面の画像一覧に載せています。</p>
<p class="note">店舗のカスタム設定で出現率が変わる機種があります（トロフィーなど）。出なくても低設定とは限りません。解析が更新されたら、判別ページと一緒にこの一覧も自動で更新されます。</p>

<h2>機種一覧（よく見られている順）</h2>
<div class="toc">{toc}</div>
{sec}
<h2>出たらどうするか</h2>
<p>設定6濃厚の演出は、出現率が低いものがほとんどです。見えたら判別ツールのボタンを押しておくと、回数のデータと合わせて設定4・5・6のどれに近いかも見えてきます。設定5以上・4以上濃厚の演出も同じで、低設定を切れるのが大きな意味です。数え方と計算のしかたは<a href="../../howto.html">判別の仕組み</a>に、何G回せば見えてくるかは<a href="../how-many-games/">設定判別は何G回せばいいのか</a>にまとめています。</p>

<footer><a href="../../list/">機種一覧</a><a href="../../privacy.html">プライバシーポリシー</a><a href="../../about.html">運営者情報</a><a href="../../contact.html">お問い合わせ</a><br>示唆は各解析サイトの公開値です。18歳未満の方は遊技できません。</footer>
</div>
</body>
</html>
'''
os.makedirs('column/settei6', exist_ok=True)
open('column/settei6/index.html', 'w', encoding='utf-8').write(page)
print('column/settei6', N, 'machines,', n6, 'with 6-hints;', kinds)
