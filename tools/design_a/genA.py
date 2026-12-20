# 新デザイン（データカウンター風、2026-10-30 オーナー決定）の機種ページを作る。
# 使い方（リポジトリのルートで）：python3 tools/design_a/genA.py tools/design_a/<key>.py
# データファイルは m = dict(...) 。B（2つ目の回数）・C（3つ目の回数、任意・総回転で割る）・X（4つ目以降の回数のリスト、Cと同じ扱い）・P（「〇回のうち〇回」の割合の組、任意。f＝見えるのは〇割の補正）・checks（示唆）・warn・extra_js は省略できる。
# 作り直すとその機種の index.html を上書きする（関連リンク <!--RELATED--> は今のページから引き継ぐ）。
import json, re, sys, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'
m = {}
exec(open(sys.argv[1], encoding='utf-8').read())
key = m['key']
old = open(R + key + '/index.html', encoding='utf-8').read()
related = re.search(r'<!--RELATED-->.*?<!--/RELATED-->', old, re.S).group(0)

A, B = m['A'], m.get('B')
SETS = m.get('sets', [1,2,3,4,5,6]); N = len(SETS)
BB = B or dict(id='_noB', label='', btn='', spec=[1]*N)
decA, decB = A.get('dec', 1), (B or {}).get('dec', 1)
C = m.get('C')  # 3つ目の回数（任意入力。総回転で割る）
CC = C or dict(id='_noC', label='', btn='', spec=[1]*N)
decC = (C or {}).get('dec', 1)
X = m.get('X', [])  # 4つ目以降の回数（任意入力。総回転で割る）。dict(id, label, btn, spec, q, dec)
P = m.get('P', [])  # 割合の項目：dict(id, title, n=dict(id,label,btn), k=dict(id,label,btn), spec=[%], f=観測できる割合, qn, qk, group)
def _pblock():
    if not P: return ''
    h = f'''<div class="data pdata">\n  <div class="data-h"><span class="dot">DATA 2</span><small>{m.get('pnote', '確実なものだけ数える')}</small></div>\n'''
    for j, q in enumerate(P):
        if q['n'].get('same'):  # もとの回数はほかの入力（例：AT初当り）をそのまま使う
            h += f'''  <div class="pcard">
    <p class="pt">{q['title']}</p>
    <p class="pr">{q['rule']}</p>
    <div class="cells" style="grid-template-columns:repeat(2,minmax(0,1fr));">
      <div><label>{q['n']['label']}</label><p class="pfrom" id="pFrom{j}" style="margin:0;padding:10px 12px;font-size:20px;color:var(--muted);">-</p></div>
      <div><label for="{q['k']['id']}">{q['k']['label']}</label><input type="number" id="{q['k']['id']}" inputmode="numeric" placeholder="-"></div>
    </div>
    <div class="taps" style="grid-template-columns:repeat(1,minmax(0,1fr));">
      <button type="button" data-add="{q['k']['id']}" data-n="1">{q['k']['btn']} +1</button>
    </div>
    <div class="rates dot"><span>{q['short']} <b id="liveP{j}">―</b><small id="livePNote{j}"></small></span></div>
  </div>
'''
            continue
        if q.get('cats'):  # 種類ごとに数える。1行＝名前・回数・+1。kind: 'n'＝合計に足す、'k'＝合計と「そのうち」に足す、'x'＝どちらにも足さない（4つ目に示唆のdata-nameがあれば、押すとそのボタンにもチェック）
            def _kind(c): return c[2] if isinstance(c[2], str) else ('k' if c[2] else 'n')
            rows = ''
            for c in q['cats']:
                kd = _kind(c)
                adds = c[0] + ((',' + q['n']['id']) if kd in ('n', 'k') else '') + ((',' + q['k']['id']) if kd == 'k' else '')
                chk = f' data-check="{c[3]}"' if len(c) > 3 and c[3] else ''
                rows += f'''<div class="pcrow"><label for="{c[0]}">{c[1]}</label><input type="number" id="{c[0]}" class="pcat{j}" data-kind="{kd}" inputmode="numeric" placeholder="-"><button type="button" data-add="{adds}" data-n="1"{chk}>+1</button></div>'''
            h += f'''  <div class="pcard">
    <p class="pt">{q['title']}</p>
    <p class="pr">{q['rule']}</p>
    <div class="pcats">{rows}</div>
    <div class="cells" style="grid-template-columns:repeat(2,minmax(0,1fr));">
      <div><label for="{q['n']['id']}">{q['n']['label']}</label><input type="number" id="{q['n']['id']}" inputmode="numeric" placeholder="-"></div>
      <div><label for="{q['k']['id']}">{q['k']['label']}</label><input type="number" id="{q['k']['id']}" inputmode="numeric" placeholder="-"></div>
    </div>
    <div class="rates dot"><span>{q['short']} <b id="liveP{j}">―</b><small id="livePNote{j}"></small></span></div>
''' + (f'''    <label class="ptog"><input type="checkbox" id="pTog{j}"> {q['toggle']}</label>
''' if q.get('toggle') else '') + f'''  </div>
'''
            continue
        h += f'''  <div class="pcard">
    <p class="pt">{q['title']}</p>
    <p class="pr">{q['rule']}</p>
    <div class="cells" style="grid-template-columns:repeat(2,minmax(0,1fr));">
      <div><label for="{q['n']['id']}">{q['n']['label']}</label><input type="number" id="{q['n']['id']}" inputmode="numeric" placeholder="-"></div>
      <div><label for="{q['k']['id']}">{q['k']['label']}</label><input type="number" id="{q['k']['id']}" inputmode="numeric" placeholder="-"></div>
    </div>
    <div class="taps" style="grid-template-columns:repeat(2,minmax(0,1fr));">
      <button type="button" data-add="{q['n']['id']}" data-n="1">{q['n']['btn']} +1</button>
      <button type="button" data-add="{q['k']['id']}" data-n="1">{q['k']['btn']} +1</button>
    </div>
    <div class="rates dot"><span>{q['short']} <b id="liveP{j}">―</b><small id="livePNote{j}"></small></span></div>
''' + (f'''    <label class="ptog"><input type="checkbox" id="pTog{j}"> {q['toggle']}</label>
''' if q.get('toggle') else '') + f'''  </div>
'''
    h += f'''  <p class="hint">{m.get('phint', '')}</p>\n</div>'''
    return h
pblock_html = _pblock()
if P:
    _ph = ''.join(f"<th>{q['short']}</th>" for q in P)
    _pr = ''.join(f'        <tr{" class=\"hi\"" if SETS[i]>=4 else ""}><td>{SETS[i]}</td>' + ''.join(f'<td>{q["spec"][i]:.1f}%</td>' for q in P) + '</tr>\n' for i in range(N))
    ptable_html = f'''  <table class="t" style="margin-top:14px;">
    <thead><tr><th>設定</th>{_ph}</tr></thead>
    <tbody>
{_pr}    </tbody>
  </table>
  <p class="note">{m.get('pratenote', '')}</p>
'''
    pedit_html = f'''    <table class="t" style="margin-top:10px;">
      <thead><tr><th>設定</th>{_ph}</tr></thead>
      <tbody id="pSpecBody"></tbody>
    </table>
'''
else:
    ptable_html = pedit_html = ''
BG = (B or {}).get('gid')  # 2つ目の回数を別のG数で割るとき（例：5枚役は総G、AT初当りは通常時G）
gq, glab, gshare, gcount = m.get('qg', 'g'), m.get('glab', '総回転'), m.get('gshare', '通常時'), m.get('gcount', '通常時G数')
_miss=[x for x in range(SETS[0],SETS[-1]+1) if x not in SETS]
setrange = f'設定{SETS[0]}〜{SETS[-1]}' + (('（設定' + '・'.join(map(str,_miss)) + 'なし）') if _miss else '')
hasChecks = bool(m.get('checks'))
def esc(s): return s
chk = ''
for grp, cols, items in m.get('checks', []):
    chk += f'        <p class="sub">{grp}</p>\n        <div class="tiles" style="grid-template-columns:repeat({cols},minmax(0,1fr));">\n'
    for lb, al, nm, tg in items:
        chk += f'          <label class="tile"><input type="checkbox" data-allow="{al}" data-name="{nm}"><span class="tn">{lb}</span><span class="tv">{tg}</span></label>\n'
    chk += '        </div>\n'
refs = ''.join(f'        <li>{x}</li>\n' for x in m.get('refs', []))
# screens: 終了画面などの早見表（画像つき）。dict(title, note, src=(url,label), copyimg, items=[(img, name, meaning, kind, check)])
# kind: k=濃厚（計算に使う） s=期待度アップ n=否定（推察） d=デフォルト。check はボタンの data-name（あればタップで連動）
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import screens as SCR
scr_html = SCR.block(m['screens'], m['short'], 'shuryo/' if m['screens'].get('page') else '', only_inline=True) if m.get('screens') else ''
know = ''.join(f'      <li>{x}</li>\n' for x in m['know'])
rows = ''.join(f'        <tr{" class=\"hi\"" if SETS[i]>=4 else ""}><td>{SETS[i]}</td><td>{A["spec"][i]:.{decA}f}</td>{f'<td>{B["spec"][i]:.{decB}f}</td>' if B else ''}{f'<td>{C["spec"][i]:.{decC}f}</td>' if C else ''}{''.join(f'<td>{x["spec"][i]:.{x.get("dec",1)}f}</td>' for x in X)}<td>{m["payout"][i]:.1f}</td></tr>\n' for i in range(N))
uchi = ''.join(f'    <h3>{h}</h3>\n    <ol class="steps">\n' + ''.join(f'      <li>{s}</li>\n' for s in st) + '    </ol>\n' for h, st in m['uchi'])
links = ''.join(f'    <a class="outlink ref-out" data-sec="uchikata{i or ""}" href="{u}" target="_blank" rel="noopener">{t} ↗</a>\n' for i, (u, t) in enumerate(m['links']))
guide = ''.join(f'    <h3>{h}</h3>\n    <p>{p}</p>\n' for h, p in m['guide'])
share = json.dumps({"key": key, "name": m['full'], "tags": m['tags'], "boxes": [{"id": "main", "btn": "calcBtn", "wrap": "pieWrap", "legend": "legend", "after": "evOutput", "label": "判別", "title": "判別結果をシェア", "xLabel": "𝕏でシェア", "fields": [
    {"id": "totalG", "q": gq, "label": gshare, "unit": "G"},
    {"id": A['id'], "q": m['qa'], "label": A['label'], "unit": "回", "rateOf": "totalG"}] + ([{"id": BG, "q": B['gq'], "label": B['gshare'], "unit": "G"}] if BG else []) + ([{"id": B['id'], "q": m['qb'], "label": B['label'], "unit": "回", "rateOf": BG or "totalG"}] if B else []) + ([{"id": C['id'], "q": m['qc'], "label": C['label'], "unit": "回", "rateOf": "totalG"}] if C else []) + [{"id": x['id'], "q": x['q'], "label": x['label'], "unit": "回", "rateOf": "totalG"} for x in X] + [f for q in P for f in (([] if q['n'].get('same') else [{"id": q['n']['id'], "q": q['qn'], "label": q['n']['label'], "unit": "回"}]) + [{"id": q['k']['id'], "q": q['qk'], "label": q['k']['label'], "unit": "回"}])]}], **({"hints": "#floorGroup input[type=checkbox]"} if hasChecks else {})}, ensure_ascii=False)
ccfg = {"key": key, "name": m['cname'], "g": {"id": "totalG", "label": gcount}, "counts": [{"id": A['id'], "label": A['label']}] + ([{"id": B['id'], "label": B['label'], "optional": True, **({"rateG": BG} if BG else {})}] if B else []) + ([{"id": C['id'], "label": C['label'], "optional": True}] if C else []) + [{"id": x['id'], "label": x['label'], "optional": True} for x in X] + [c for q in P for c in (([] if q['n'].get('same') else [{"id": q['n']['id'], "label": q['n']['label'], "optional": True, "group": q['group'], "rate": False, "defaultOff": True}]) + [{"id": q['k']['id'], "label": q['k'].get('clabel', q['k']['label']), "optional": True, "group": q['group'], "rate": False, "defaultOff": True}])], "hiFrom": 4, "judge": "calcBtn", "wrap": "pieWrap", "legend": "legend", "note": m['cnote']}
if hasChecks: ccfg["checks"] = {"selector": "#floorGroup input[type=checkbox]", "title": m['checktitle'], "short": "示唆", "optional": True}
if BG: ccfg["g2"] = [{"id": BG, "label": B['gcount'], "item": B['id']}]
XG = m.get('XG')  # X の一部を別のG数で割るとき：dict(id, label, gcount, gshare, gmsg)。X 側は g=XG['id']
if XG: ccfg.setdefault("g2", []).extend({"id": XG['id'], "label": XG['gcount'], "item": x['id']} for x in X if x.get('g'))
if m.get('screens') and m['screens'].get('page'):  # 小役カウンターの下に画面系ページへのリンク
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import screens as _S
    ccfg["links"] = [{"href": "shuryo/", "label": '画面系の早見表（' + _S.names(m['screens']) + '）'}]
counter = json.dumps(ccfg, ensure_ascii=False)
bgcell = f'''<div><label for="{BG}">{B['glabel']}</label><input type="number" id="{BG}" inputmode="numeric" placeholder="-"></div>''' if BG else ''
bgtap = f'''<button type="button" data-add="{B.get('gadd', BG + ',totalG') if BG else ''}" data-n="100">{B['gbtn']}</button>''' if BG else ''
bcell = f'''<div><label for="{B['id']}">{B['label']}</label><input type="number" id="{B['id']}" inputmode="numeric" placeholder="-"></div>''' if B else ''
btap = f'''<button type="button" data-add="{B['id']}" data-n="1">{B['btn']} +1</button>''' if B else ''
brate = f'''<span>{B['btn']} <b id="liveB">―</b><small id="liveBNote"></small></span>''' if B else ''
ccell = f'''<div><label for="{C['id']}">{C['label']}</label><input type="number" id="{C['id']}" inputmode="numeric" placeholder="-"></div>''' if C else ''
ctap = f'''<button type="button" data-add="{C['id']}" data-n="1">{C['btn']} +1</button>''' if C else ''
crate = f'''<span>{C['btn']} <b id="liveC">―</b><small id="liveCNote"></small></span>''' if C else ''
_xo = ' class="xgopt"' if (XG and XG.get('toggle')) else ''
_xgcell = f'''<div{_xo}><label for="{XG['id']}">{XG['label']}</label><input type="number" id="{XG['id']}" inputmode="numeric" placeholder="-"></div>''' if XG else ''
_xg_at = next((i for i, x in enumerate(X) if x.get('g')), None)
ccell += ''.join((_xgcell if i == _xg_at else '') + f'''<div{_xo if x.get('g') else ''}><label for="{x['id']}">{x['label']}</label><input type="number" id="{x['id']}" inputmode="numeric" placeholder="-"></div>''' for i, x in enumerate(X))
ctap += ''.join(f'''<button type="button"{_xo if x.get('g') else ''} data-add="{x['id']}" data-n="1">{x['btn']} +1</button>''' for x in X)
if XG: ctap += f'''<button type="button"{_xo} data-add="{XG['id']}" data-n="100">{XG.get('gbtn', XG['gshare'] + ' +100G')}</button>'''
crate += ''.join(f'''<span{_xo if x.get('g') else ''}>{x['btn']} <b id="liveX{j}">―</b><small id="liveX{j}Note"></small></span>''' for j, x in enumerate(X))
cellcols = 2 if (BG or C or X) else (3 if B else 2)
xgtog_html = f'''<label class="ptog"><input type="checkbox" id="xgTog"> {XG['toggle']}</label>
  ''' if (XG and XG.get('toggle')) else ''
tapcols = 3 if (BG or C or X) else (4 if B else 3)
# 要点（AI・検索向けに設定差と濃厚示唆を文章で。データから自動で作る）
import re as _re
def _plain(t): return _re.sub(r'<[^>]+>', '', t).replace('　', '')
def _fmt(v, d): return f'{v:.{d}f}'
def _span(x, d):
    a, b = x['spec'][0], x['spec'][-1]
    r = max(a, b) / min(a, b)
    return f"{_plain(x['label'])}は設定{SETS[0]}の1/{_fmt(a, d)}から設定{SETS[-1]}の1/{_fmt(b, d)}（約{r:.2f}倍）"
_parts = [_span(A, decA)] + ([_span(B, decB)] if B else []) + ([_span(C, decC)] if C else []) + [_span(x, x.get('dec', 1)) for x in X]
def _tag(tg):
    t = _plain(tg)
    if t.endswith('↑'): return '設定' + t[:-1] + '以上濃厚'
    if '?' in t: return t
    if '否定' in t: return t if t.startswith('設定') else '設定' + t
    if t == '偶数': return '偶数設定濃厚'
    if t.isdigit(): return '設定' + t + '濃厚'
    return t + '濃厚'
_hint = '／'.join(_plain(g) + '：' + '、'.join(_plain(lb) + '＝' + _tag(tg) for lb, al, nm, tg in items) for g, cols, items in m.get('checks', []))
_nos = '・'.join(str(x) for x in range(1, 7) if x not in SETS)
facts_txt = f"{m['full']}（{m['maker']}）の設定差：" + '、'.join(_parts) + f"。機械割は{m['payout'][0]:.1f}%（設定{SETS[0]}）〜{m['payout'][-1]:.1f}%（設定{SETS[-1]}）。" + (f"濃厚の示唆は{_hint}。" if _hint else '設定示唆はまだ公表されていません。') + (f"設定{_nos}はありません。" if _nos else '')
facts_html = '<section class="facts" aria-label="設定差の要点"><p>' + facts_txt + '</p></section>'
newtag_html = f'''    <span class="new" style="font-weight:800;">{m['newtag']}</span>\n''' if m.get('newtag') else ''
img_html = f'''<img src="{m['img'][0]}" width="140" height="{round(140*397/260)}" alt="{m['img'][2]}">''' if m.get('img') else ''
warn_html = f'''<p class="warn">{m['warn']}</p>''' if m.get('warn') else ''
scr_lead = f'''<a class="scrjump" href="#screens">{SCR.names(m['screens'])}の早見表（画像つき）を見る ↓</a>''' if m.get('screens') else ''
scr_nav = f'''<a href="#screens">{m['screens'].get('nav', '画面')}</a>''' if m.get('screens') else ''
if hasChecks:
    hints_html = scr_html + f'''    <div class="sh"><h2>見えたら押す</h2><small>「〇以上濃厚」だけ計算に使う</small></div>
    <div id="floorGroup">
{chk}    </div>
    <p class="floor" id="floorNow">絞り込み：なし</p>
    <ul class="refs">
{refs}    </ul>
    <a class="outlink ref-out" data-sec="settei" href="{m['hintlink'][0]}" target="_blank" rel="noopener">{m['hintlink'][1]} ↗</a>'''
else:
    hints_html = f'''    <div class="sh"><h2>示唆</h2><small>まだ未公表</small></div>
    <div id="floorGroup"></div>
    <p class="floor" id="floorNow" style="font-size:13px;color:var(--text);">{m['nohint']}</p>''' + (('\n    <ul class="refs">\n' + refs + '    </ul>') if m.get('refs') else '')
th_b = f"<th>{B['label']}</th>" if B else ''
if C: th_b += f"<th>{C['label']}</th>"
th_b += ''.join(f"<th>{x['label']}</th>" for x in X)

html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{m['title']} | 設定示唆くん</title>
<meta name="description" content="{m['desc']}">
<link rel="canonical" href="https://pachipachi-png.com/{key}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="設定示唆くん">
<meta property="og:title" content="{m['ogt']}">
<meta property="og:description" content="{m['ogd']}">
<meta property="og:url" content="https://pachipachi-png.com/{key}/">
<meta property="og:image" content="https://pachipachi-png.com/ogp.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DotGothic16&family=M+PLUS+1p:wght@500;700;800&display=swap" rel="stylesheet">
<style>
  /* 案A：データカウンター風（2026-10-30 試作） */
  :root{{
    --bg:#0c0c0d; --panel:#17171a; --panel-2:#1f1f22; --line:#2c2c30; --text:#ebe8e1; --muted:#a9a59c;
    --amber:#ffb21e; --amber-dim:#3a2a0c; --led-bg:#120d05;
    /* counter.js・share.js が使う名前 */
    --gold:#ffb21e; --gold-dim:#6b4c10; --teal:#ffb21e; --red:#ff7a6b;
  }}
  *{{box-sizing:border-box;}}
  html,body{{margin:0;padding:0;}}
  body{{background:var(--bg);color:var(--text);font-family:'M PLUS 1p',sans-serif;line-height:1.7;padding-bottom:72px;}}
  .dot{{font-variant-numeric:tabular-nums;font-weight:700;}}
  .led{{font-family:'DotGothic16',monospace;font-weight:400;}}
  .wrap{{max-width:520px;margin:0 auto;}}
  a{{color:var(--amber);}}
  .bar-top{{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line);font-size:12px;}}
  .bar-top a{{text-decoration:none;font-weight:800;font-size:14px;letter-spacing:.04em;}}
  .bar-top span{{color:var(--muted);}}
  .hero{{display:flex;gap:14px;padding:18px 16px 14px;align-items:flex-end;}}
  .hero img{{width:140px;height:auto;flex-shrink:0;background:#fff;border-radius:4px;}}
  .hero .new{{align-self:flex-start;background:var(--amber);color:var(--bg);font-size:12px;padding:1px 6px;}}
  .hero h1{{margin:6px 0 4px;font-size:22px;line-height:1.3;font-weight:800;}}
  .hero p{{margin:0;font-size:12px;color:var(--muted);line-height:1.6;}}
  .lead{{margin:0 16px;padding:12px 14px;background:#1b1a17;border-top:3px solid var(--amber);font-size:13.5px;}}
  .lead b.h{{display:block;color:var(--amber);font-size:15.5px;font-weight:800;margin-bottom:2px;}}
  .lead p{{margin:0;}}
  .pcats{{margin:4px 0 10px;}}
  .pcrow{{display:grid;grid-template-columns:minmax(0,1fr) 72px 64px;gap:8px;align-items:center;margin:0 0 6px;}}
  .pcrow label{{margin:0;font-size:13px;line-height:1.35;}}
  .pcrow input{{width:100%;background:var(--led-bg);border:1px solid var(--amber-dim);color:var(--amber);font-family:'DotGothic16',monospace;font-size:20px;text-align:right;padding:6px 8px;border-radius:3px;}}
  .pcrow input::placeholder{{color:#5a4316;}}
  .pcrow button{{height:40px;background:#26262a;color:var(--text);border:1px solid #3a3a3e;border-radius:4px;font-family:inherit;font-weight:700;font-size:13px;cursor:pointer;}}
  .pcrow button:active{{background:#34343a;}}
  .pcrow label{{color:var(--text);}}
  body:not(.xgon) .xgopt{{display:none!important;}}
  .ptog{{display:flex;gap:8px;align-items:center;margin:8px 2px 0;font-size:13px;color:var(--muted);}}
  .ptog input{{width:18px;height:18px;margin:0;}}
  .facts{{margin:0 0 10px;padding:0;font-size:12px;line-height:1.7;color:var(--muted);}}
  .facts p{{margin:0;}}
  .scrjump{{display:block;margin-top:10px;padding:9px 10px;border:1px solid var(--amber);border-radius:4px;color:var(--amber);font-weight:700;font-size:13.5px;text-decoration:none;text-align:center;}}
  .lead .warn{{margin-top:8px;padding-top:8px;border-top:1px dashed #3a3730;font-size:12px;color:var(--muted);}}
  .jump{{display:flex;gap:0;margin:14px 16px 0;border:1px solid var(--line);}}
  .jump a{{flex:1;text-align:center;padding:8px 0;font-size:12px;color:var(--muted);text-decoration:none;border-left:1px solid var(--line);}}
  .jump a:first-child{{border-left:none;}}
  .data{{margin:16px 16px 0;background:#050505;border:2px solid #2f2f31;border-radius:6px;padding:14px 12px 12px;}}
  .data-h{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px;}}
  .data-h .dot{{font-family:'DotGothic16',monospace;font-weight:400;font-size:13px;color:var(--muted);letter-spacing:.1em;}}
  .data-h small{{font-size:11px;color:var(--muted);}}
  .cells{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;}}
  .cells{{align-items:end;}}
  .cells label{{display:block;font-size:11px;color:var(--muted);margin-bottom:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
  .cells input{{width:100%;background:var(--led-bg);border:1px solid var(--amber-dim);color:var(--amber);font-family:'DotGothic16',monospace;font-size:26px;text-align:right;padding:6px;border-radius:3px;}}
  .cells input::placeholder{{color:#5a4316;}}
  input:focus,button:focus-visible,.tile:focus-within{{outline:2px solid var(--amber);outline-offset:1px;}}
  .taps{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:8px;}}
  .taps button{{height:48px;background:#26262a;color:var(--text);border:1px solid #3a3a3e;border-radius:4px;font-family:inherit;font-weight:700;font-size:13px;cursor:pointer;}}
  .taps button:active{{background:#34343a;}}
  .taps button.undo{{color:var(--muted);font-weight:500;}}
  .rates{{display:flex;justify-content:space-between;gap:8px;margin-top:10px;font-size:13.5px;color:var(--muted);flex-wrap:wrap;}}
  .rates b{{color:var(--amber);font-weight:800;}}
  .mini{{position:fixed;left:14px;bottom:16px;z-index:899;display:flex;align-items:center;gap:8px;width:auto;margin:0;padding:8px 14px 8px 10px;background:#141414;border:2px solid var(--amber);border-radius:999px;color:var(--text);font-family:inherit;cursor:pointer;text-align:left;box-shadow:0 6px 20px #0008;max-width:calc(100% - 200px);}}
  .mini.away{{opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .2s,transform .2s;}}
  .mini{{transition:opacity .2s,transform .2s;}}
  .mini[hidden]{{display:none;}}
  .mini-bars{{display:flex;align-items:flex-end;gap:2px;height:26px;flex:none;}}
  .mini-bars span{{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:2px;}}
  .mini-bars i{{display:block;width:6px;background:#5c5a55;min-height:2px;}}
  .mini-bars .hi i{{background:var(--amber);}}
  .mini-bars em{{display:none;}}
  .mini-t{{font-size:10.5px;color:var(--muted);line-height:1.2;white-space:nowrap;}}
  .mini-t b{{display:block;font-size:15px;color:var(--amber);font-weight:800;font-variant-numeric:tabular-nums;}}
  #result{{margin:16px 16px 0 !important;padding:12px 12px 14px;border:2px solid var(--amber);border-radius:6px;background:#0b0b0b;}}
  #result .sh{{border-bottom-color:#3a2c10;}}
  .rates small{{font-size:11px;margin-left:4px;}}
  .hint{{font-size:12px;color:var(--muted);line-height:1.6;margin:6px 0 0;}}
  .data .hint{{margin:8px 0 0;font-size:11.5px;color:var(--muted);line-height:1.6;}}
  .pdata{{margin-top:10px;}} .pcard{{border:1px solid #2f2f31;border-radius:4px;padding:10px;margin-top:10px;}} .pcard:first-of-type{{margin-top:0;}} .pcard .pt{{margin:0;font-size:14px;font-weight:800;color:var(--text);}} .pcard .pr{{margin:2px 0 8px;font-size:11.5px;color:var(--muted);line-height:1.6;}} .pdata .cells input{{font-size:22px;}} .pdata .taps button{{height:44px;}}
  .judge{{display:block;width:calc(100% - 32px);margin:12px 16px 0;height:54px;background:var(--amber);color:var(--bg);border:none;border-radius:4px;font-family:inherit;font-weight:800;font-size:17px;letter-spacing:.08em;cursor:pointer;}}
  .judge:active{{transform:translateY(1px);}}
  section{{margin:24px 16px 0;}}
  .sh{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:6px;margin:0 0 10px;}}
  .sh h2{{margin:0;font-size:15.5px;font-weight:800;}}
  .sh small{{font-size:12px;color:var(--muted);}}
  #pieWrap{{margin-top:2px;}}
  .legend-row{{display:flex;align-items:center;gap:8px;font-variant-numeric:tabular-nums;font-size:13px;margin-bottom:6px;}}
  .legend-row .sl{{width:44px;color:var(--muted);}}
  .legend-row.hi .sl{{color:var(--amber);}}
  .legend-row .track{{flex:1;height:14px;background:#1b1b1d;}}
  .legend-row .swatch{{display:block;height:14px;background:#5c5a55;}}
  .legend-row.hi .swatch{{background:var(--amber);}}
  .legend-row .pct{{width:50px;text-align:right;}}
  .legend-row.cut{{opacity:.35;}}
  .summary{{font-size:13.5px;line-height:1.7;}}
  .summary .big{{font-variant-numeric:tabular-nums;font-weight:800;color:var(--amber);font-size:21px;}}
  .summary .meta{{display:block;font-size:12px;color:var(--muted);margin-top:4px;}}
  .ev{{margin-top:12px;padding:12px;border:1px solid var(--line);display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap;}}
  .ev .n{{font-variant-numeric:tabular-nums;font-weight:800;font-size:22px;}}
  .ev .n.pos{{color:var(--amber);}} .ev .n.neg{{color:#ff7a6b;}}
  .ev small{{font-size:11.5px;color:var(--muted);}}
  .tip{{margin-top:12px;font-size:12.5px;color:var(--muted);}}
  .tip a{{font-weight:700;}}
  .sub{{margin:12px 0 6px;font-size:12px;color:var(--muted);}}
  .tiles{{display:grid;gap:6px;}}
  .tile{{position:relative;min-height:56px;background:#1b1a17;border:1px solid #3a3a3e;border-radius:4px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;cursor:pointer;text-align:center;padding:4px 2px;}}
  .tile input{{position:absolute;opacity:0;width:1px;height:1px;}}
  .tile .tn{{font-size:12px;font-weight:700;line-height:1.3;}}
  .tile .tv{{font-variant-numeric:tabular-nums;font-size:12px;color:var(--muted);}}
  .tile:has(input:checked){{background:var(--amber);border-color:var(--amber);color:var(--bg);}}
  .tile:has(input:checked) .tv{{color:var(--bg);}}
  .floor{{margin:10px 0 0;font-size:12.5px;color:var(--muted);}}
  .floor b{{color:var(--amber);font-weight:700;}}
{SCR.CSS}  .refs{{margin:12px 0 0;padding-left:18px;font-size:12px;color:var(--muted);}}
  .refs li{{margin-bottom:4px;}}
  .outlink{{display:inline-block;margin-top:10px;font-size:12.5px;text-decoration:none;}}
  .memo{{margin:24px 16px 0;padding:14px;border:1px dashed #3a3a3e;font-size:13px;}}
  .memo .dot{{display:block;font-weight:700;color:var(--amber);font-size:12px;margin-bottom:4px;}}
  .memo p{{margin:0;}}
  .list{{margin:0;padding-left:18px;font-size:13px;}}
  .list li{{margin-bottom:6px;}} .list b{{color:var(--amber);font-weight:700;}}
  table.t{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:13.5px;}}
  table.t th{{color:var(--muted);font-weight:400;text-align:right;padding:6px 0;}}
  table.t th:first-child,table.t td:first-child{{text-align:left;}}
  table.t td{{text-align:right;padding:6px 0;border-top:1px solid #222224;}}
  table.t tr.hi td{{color:var(--amber);}}
  .note{{margin:8px 0 0;font-size:11.5px;color:var(--muted);}}
  .steps{{margin:4px 0 0;padding-left:20px;font-size:13px;}} .steps li{{margin-bottom:5px;}}
  h3{{font-size:13.5px;margin:14px 0 4px;}}
  .guide p{{font-size:13.5px;line-height:1.85;margin:4px 0 10px;}}
  details summary{{cursor:pointer;font-size:13px;color:var(--muted);list-style:none;}}
  details summary::-webkit-details-marker{{display:none;}}
  details summary::before{{content:'＋ ';}} details[open] summary::before{{content:'－ ';}}
  #specBody input{{width:100%;background:var(--panel-2);border:1px solid var(--line);color:var(--text);font-family:inherit;font-variant-numeric:tabular-nums;font-size:13px;text-align:right;padding:4px;}}
  .row2{{display:grid;grid-template-columns:1fr 1fr;gap:10px;}}
  .row2 label{{display:block;font-size:11.5px;color:var(--muted);margin-bottom:4px;}}
  .row2 input{{width:100%;background:var(--panel-2);border:1px solid var(--line);color:var(--text);padding:8px;font-family:inherit;font-size:14px;border-radius:3px;}}
  .card{{background:transparent;}}
  .btn-primary{{background:var(--amber);color:var(--bg);border:none;border-radius:4px;padding:10px 12px;font-weight:800;text-decoration:none;display:inline-block;text-align:center;font-family:inherit;}}
  .btn-ghost{{background:transparent;border:1px solid var(--line);color:var(--text);border-radius:4px;padding:10px 12px;font-family:inherit;}}
  .rel{{margin:28px 16px 0;}}
  .rel h2{{font-size:15px;margin:0 0 10px;}}
  .rel li a{{border-radius:3px !important;}}
  .ad-slot{{display:none;}}
  footer{{margin-top:28px;padding:16px;border-top:1px solid var(--line);font-size:11.5px;color:#8d8980;}}
  footer a{{color:#8d8980;margin-right:12px;}}
</style>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-ZFM94DE8Y3"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-ZFM94DE8Y3');
</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9150472731628445" crossorigin="anonymous"></script>
</head>
<body>
<div class="wrap">
<nav class="bar-top"><a href="../">設定示唆くん</a><span><a href="../list/" style="font-size:12px;font-weight:500;color:var(--muted);">機種一覧</a></span></nav>

<header class="hero">
  {img_html}
  <div>
{newtag_html}    <h1>{m['h1']}</h1>
    <p>{m['specline']}</p>
  </div>
</header>

<div class="lead">
  <b class="h">{m['lead_h']}</b>
  <p>{m['lead']}</p>
  {warn_html}{scr_lead}
</div>

<nav class="jump" aria-label="ページ内の目次"><a href="#mainCard">判別</a>{scr_nav}<a href="#hints">示唆</a><a href="#gousei">設定差</a><a href="#uchikata">打ち方</a><a href="#guide">解説</a></nav>

<div id="mainCard">
<div style="margin:0 16px;"><button type="button" data-sc-open></button></div>
<div class="data">
  <div class="data-h"><span class="dot">DATA</span><small>{m.get('datanote', '通常時だけ数える')}</small></div>
  <div class="cells" style="grid-template-columns:repeat({cellcols},minmax(0,1fr));">
    <div><label for="totalG">{glab}</label><input type="number" id="totalG" inputmode="numeric" placeholder="0"></div>
    <div><label for="{A['id']}">{A['label']}</label><input type="number" id="{A['id']}" inputmode="numeric" placeholder="0"></div>
    {bgcell}
    {bcell}
    {ccell}
  </div>
  <div class="taps" style="grid-template-columns:repeat({tapcols},minmax(0,1fr));">
    <button type="button" data-add="totalG" data-n="100">+100G</button>
    <button type="button" data-add="{A['id']}" data-n="1">{A['btn']} +1</button>
    {bgtap}
    {btap}
    {ctap}
    <button type="button" class="undo" id="undoBtn">1つ戻す</button>
  </div>
  <div class="rates dot">
    <span>{A['btn']} <b id="liveA">―</b><small id="liveANote"></small></span>
    {brate}
    {crate}
  </div>
  {xgtog_html}<p class="hint">{m['inhint']}</p>
</div>
{pblock_html}
<button class="judge" id="calcBtn" style="display:none;">判別する</button>

<button type="button" class="mini" id="miniRes" hidden><span class="mini-bars" id="miniBars"></span><span class="mini-t" id="miniTxt"></span></button>
<section id="result">
  <div class="sh"><h2>結果</h2><small>入れた分でその場で計算</small></div>
  <div id="pieWrap" style="display:none;"><div id="legend"></div></div>
  <div id="topSetting" class="summary"><p style="margin:0;font-size:12.5px;color:var(--muted);">数えたものを入れると、{setrange}の可能性がここに出ます。入れた分だけ、その場で計算し直します。</p></div>
  <div class="ev" id="evOutput" style="display:none;"></div>
  <div class="tip" id="tipPromptCalc" style="display:none;">勝ったら10円でもいいので <a href="https://ofuse.me/cec8e32a" target="_blank" rel="noopener">投げ銭</a> ください。</div>
</section>
</div>

<section id="optionalCard">
  <div id="hints">
{hints_html}
  </div>
  <details style="margin-top:16px;">
    <summary>期待差枚の計算条件</summary>
    <div class="row2" style="margin-top:8px;">
      <div><label for="closingTime">閉店時刻</label><input type="time" id="closingTime" value="22:45"></div>
      <div><label for="spinsPerHour">1時間の回転数</label><input type="number" id="spinsPerHour" value="700"></div>
    </div>
    <button class="btn-ghost" id="recalcBtn" type="button" style="width:100%;margin-top:10px;">この条件で再計算</button>
  </details>
</section>

<div class="memo"><span class="dot">運営メモ {m['memo'][0]}</span><p>{m['memo'][1]}</p></div>

<section id="know">
  <div class="sh"><h2>先に知っておくこと</h2></div>
  <ul class="list">
{know}  </ul>
</section>

<section id="gousei">
  <div class="sh"><h2>設定差・機械割</h2></div>
  {facts_html}
  <table class="t">
    <thead><tr><th>設定</th><th>{A['label']}</th>{th_b}<th>機械割</th></tr></thead>
    <tbody>
{rows}    </tbody>
  </table>
  <p class="note">確率は「1/〇〇」の分母。{m['ratenote']}</p>
{ptable_html}</section>

<section id="uchikata">
  <div class="sh"><h2>打ち方</h2></div>
{uchi}  <p class="note">{m['uchinote']}</p>
{links}</section>

<section id="guide" class="guide">
  <div class="sh"><h2>{m['short']}の設定判別の考え方と数えるコツ</h2></div>
{guide}</section>

<section id="specCard">
  <details>
    <summary>計算に使う設定差を見る・編集する</summary>
    <table class="t" style="margin-top:8px;">
      <thead><tr><th>設定</th><th>{A['label']}</th>{th_b}<th>機械割%</th></tr></thead>
      <tbody id="specBody"></tbody>
    </table>
{pedit_html}    <p class="note">{m['dates']}</p>
  </details>
</section>

{related}

<div class="ad-slot">広告スペース</div>

<footer>
  数値は各解析サイトの公開値（時点は設定差の表の下に記載）。結果は確率の目安で、設定を保証するものではありません。遊技は自己責任・適正な範囲で。18歳未満の方はパチンコ・パチスロを遊技できません。<br>
  <a href="../">機種一覧</a><a href="../privacy.html">プライバシーポリシー</a><a href="../about.html">運営者情報</a><a href="../contact.html">お問い合わせ</a>
</footer>
</div>

<script>
const SETS = {json.dumps(SETS)}, N = SETS.length, HI = SETS.map(s => s >= 4);
const DEC_A = {decA}, DEC_B = {decB}, DEC_C = {decC}, B_G = {json.dumps(BG)};
const HAS_B = {'true' if B else 'false'}, HAS_C = {'true' if C else 'false'}, HAS_CHECKS = {'true' if hasChecks else 'false'};
const XDEF = {json.dumps([dict(id=x['id'], spec=x['spec'], dec=x.get('dec', 1), label=x['label'], g=x.get('g')) for x in X], ensure_ascii=False)};
const XG = {json.dumps(XG or None, ensure_ascii=False)};
const PDEF = {json.dumps([dict(n=q['n'].get('same') or q['n']['id'], k=q['k']['id'], nfrom=bool(q['n'].get('same')), spec=q['spec'], f=q.get('f', 1), label=q['short'], tog=bool(q.get('toggle'))) for q in P], ensure_ascii=False)};
const SPEC = {{ a: {json.dumps(A['spec'])}, b: {json.dumps(BB['spec'])}, c: {json.dumps(CC['spec'])}, payout: {json.dumps(m['payout'])} }};
const BET = 3, LABEL_A = {json.dumps(A['label'], ensure_ascii=False)}, LABEL_B = {json.dumps(BB['label'], ensure_ascii=False)}, LABEL_C = {json.dumps(CC['label'], ensure_ascii=False)};
const $ = id => document.getElementById(id);
const specBody = $('specBody');
for(let s=0; s<N; s++){{
  const tr = document.createElement('tr');
  tr.innerHTML = `<td>${{SETS[s]}}</td><td><input type="number" step="0.1" class="aInput" value="${{SPEC.a[s].toFixed(DEC_A)}}"></td>${{HAS_B ? `<td><input type="number" step="0.1" class="bInput" value="${{SPEC.b[s].toFixed(DEC_B)}}"></td>` : ''}}${{HAS_C ? `<td><input type="number" step="0.1" class="cInput" value="${{SPEC.c[s].toFixed(DEC_C)}}"></td>` : ''}}${{XDEF.map((x, j) => `<td><input type="number" step="0.1" class="xInput${{j}}" value="${{x.spec[s].toFixed(x.dec)}}"></td>`).join('')}}<td><input type="number" step="0.1" class="payoutInput" value="${{SPEC.payout[s].toFixed(1)}}"></td>`;
  specBody.appendChild(tr);
}}
const pBody = $('pSpecBody');
if(pBody) for(let s=0; s<N; s++){{
  const tr = document.createElement('tr');
  tr.innerHTML = `<td>${{SETS[s]}}</td>` + PDEF.map((q, j) => `<td><input type="number" step="0.1" class="pInput${{j}}" value="${{q.spec[s].toFixed(1)}}"></td>`).join('');
  pBody.appendChild(tr);
}}
const readCol = cls => [...document.querySelectorAll('.' + cls)].map(el => parseFloat(el.value) || 1);
const totalG = $('totalG'), aCount = $({json.dumps(A['id'])}), bCount = $({json.dumps(BB['id'])}) || {{ value: '', addEventListener(){{}}, dispatchEvent(){{}} }};
const cCount = $({json.dumps(CC['id'])}) || {{ value: '', addEventListener(){{}}, dispatchEvent(){{}} }};
const num = el => Math.max(parseFloat(el.value) || 0, 0);
const bG = B_G ? $(B_G) : totalG;
const xEls = XDEF.map(x => $(x.id));
const xgEl = XG ? $(XG.id) : null;
const xgTog = $('xgTog');
if(xgTog){{
  const xgSync = () => document.body.classList.toggle('xgon', xgTog.checked);
  const xgHas = () => (xgEl && xgEl.value.trim() !== '') || XDEF.some((x, j) => x.g && xEls[j].value.trim() !== '');
  xgTog.addEventListener('change', xgSync);
  // 共有URL・前回の入力で値が入っていたら、最初から開いておく
  const xgAuto = () => {{ if(!xgTog.checked && xgHas()){{ xgTog.checked = true; xgSync(); }} }};
  [xgEl, ...xEls].filter(Boolean).forEach(el => el.addEventListener('input', xgAuto));
  setTimeout(xgAuto, 0); setTimeout(xgAuto, 600);
}}
const pEls = PDEF.map(q => [$(q.n), $(q.k)]);
function livePct(){{
  PDEF.forEach((q, j) => {{
    const n = num(pEls[j][0]), k = num(pEls[j][1]);
    if(q.nfrom){{ const f = $('pFrom' + j); if(f) f.textContent = n > 0 ? n : '-'; }}
    if(n > 0){{
      const r = k / n * 100, arr = readCol('pInput' + j).map(v => v * q.f);
      $('liveP' + j).textContent = `${{k}}/${{n}}（${{r.toFixed(0)}}%）`;
      let best = 0; arr.forEach((v, i) => {{ if(Math.abs(v - r) < Math.abs(arr[best] - r)) best = i; }});
      $('livePNote' + j).textContent = r <= Math.min(...arr) ? `設定${{SETS[0]}}以下` : (r >= Math.max(...arr) ? `設定${{SETS[N-1]}}以上` : `設定${{SETS[best]}}付近`);
    }} else {{ $('liveP' + j).textContent = '―'; $('livePNote' + j).textContent = ''; }}
  }});
}}
pEls.flat().forEach(el => el.addEventListener('input', livePct));
// 種類ごとの欄を手で直した時は、合計と「そのうち」を種類の合計に合わせる
PDEF.forEach((q, j) => {{ const cs = [...document.querySelectorAll('.pcat' + j)]; if(!cs.length) return;
  cs.forEach(el => el.addEventListener('change', () => {{ let n = 0, k = 0; cs.forEach(c => {{ const v = num(c), kd = c.dataset.kind; if(kd === 'n' || kd === 'k') n += v; if(kd === 'k') k += v; }}); pEls[j][0].value = n || ''; pEls[j][1].value = k || ''; pEls[j][1].dispatchEvent(new Event('input', {{ bubbles: true }})); }}));
}});
setTimeout(livePct, 0);
function nearLabel(r, arr){{
  if(r >= Math.max(...arr)) return `設定${{SETS[0]}}より重い`;
  if(r <= Math.min(...arr)) return `設定${{SETS[N-1]}}より軽い`;
  let best = 0; arr.forEach((v, i) => {{ if(Math.abs(v - r) < Math.abs(arr[best] - r)) best = i; }});
  return `設定${{SETS[best]}}付近`;
}}
const rate = (g, k) => k > 0 ? `1/${{(g/k).toFixed(1)}}` : '―';
function live(el, cls, b, n, gEl){{
  const g = num(gEl || totalG), k = num(el);
  if(g > 0 && k > 0){{ $(b).textContent = rate(g, k); $(n).textContent = nearLabel(g/k, readCol(cls)); }}
  else {{ $(b).textContent = '―'; $(n).textContent = ''; }}
}}
function updateLive(){{ live(aCount, 'aInput', 'liveA', 'liveANote'); if(HAS_B) live(bCount, 'bInput', 'liveB', 'liveBNote', bG); if(HAS_C) live(cCount, 'cInput', 'liveC', 'liveCNote'); xEls.forEach((el, j) => live(el, 'xInput' + j, 'liveX' + j, 'liveX' + j + 'Note', XDEF[j].g ? xgEl : null)); }}
[totalG, aCount, bCount, cCount, bG, ...xEls, xgEl].filter(Boolean).forEach(el => el.addEventListener('input', updateLive));
specBody.addEventListener('input', updateLive);
if(pBody) pBody.addEventListener('input', livePct);

// タップで足す（データカウンターのように）
const undo = [];
document.querySelectorAll('[data-add]').forEach(b => b.addEventListener('click', () => {{
  const step = b.dataset.add.split(',').map(id => {{ const el = $(id), before = el.value; el.value = num(el) + Number(b.dataset.n); return [el, before]; }});
  undo.push(step); if(undo.length > 50) undo.shift();
  step.forEach(([el]) => el.dispatchEvent(new Event('input', {{ bubbles: true }})));
  if(b.dataset.check){{ const c = [...document.querySelectorAll('#floorGroup input[type=checkbox]')].find(x => x.dataset.name === b.dataset.check); if(c && !c.checked) c.click(); }}
}}));
$('undoBtn').addEventListener('click', () => {{
  const u = undo.pop(); if(!u) return;
  u.forEach(([el, v]) => {{ el.value = v; el.dispatchEvent(new Event('input', {{ bubbles: true }})); }});
}});

// 示唆
const floorChecks = [...document.querySelectorAll('#floorGroup input[type=checkbox]')];
const scrCards = [...document.querySelectorAll('.scr[data-check]')];
const scrInput = c => floorChecks.find(x => x.dataset.name === c.dataset.check);
function syncScr(){{ scrCards.forEach(c => {{ const i = scrInput(c); c.classList.toggle('on', !!(i && i.checked)); }}); }}
scrCards.forEach(c => {{
  const go = () => {{ const i = scrInput(c); if(i){{ i.click(); syncScr(); }} }};
  c.addEventListener('click', go);
  c.addEventListener('keydown', e => {{ if(e.key === 'Enter' || e.key === ' '){{ e.preventDefault(); go(); }} }});
}});
floorChecks.forEach(x => x.addEventListener('change', syncScr));
setTimeout(syncScr, 0); setTimeout(syncScr, 600);
function currentAllow(){{
  const on = floorChecks.filter(c => c.checked);
  let allow = new Set(SETS);
  on.forEach(c => {{ const a = new Set(c.dataset.allow.split(',').map(Number)); allow = new Set([...allow].filter(s => a.has(s))); }});
  return {{ allow, names: on.map(c => c.dataset.name) }};
}}
const allowLabel = allow => [...allow].join('・');
function updateFloorText(){{
  const {{ allow, names }} = currentAllow(), el = $('floorNow');
  if(!names.length) el.innerHTML = '絞り込み：なし';
  else if(!allow.size) el.innerHTML = '<span style="color:var(--red);">押した示唆が矛盾しています。見間違いがないか確認してください。</span>';
  else el.innerHTML = `絞り込み：設定<b>${{allowLabel(allow)}}</b>で計算（${{names.join('・')}}）`;
}}
floorChecks.forEach(c => c.addEventListener('change', updateFloorText));

// 計算
const binomLL = (k, n, p) => k*Math.log(p) + Math.max(n - k, 0)*Math.log(Math.max(1 - p, 1e-12));
function miniMsg(t){{ $('miniRes').hidden = true; }}
$('miniRes').addEventListener('click', () => {{ $('result').scrollIntoView({{ behavior: 'smooth', block: 'start' }}); if (typeof gtag === 'function') gtag('event', 'result_jump', {{ machine: {json.dumps(key)} }}); }});
// 結果の数字（設定4以上〜）が画面に見えている間は、下の「結果を見る」を隠す
if ('IntersectionObserver' in window) new IntersectionObserver(es => es.forEach(e => $('miniRes').classList.toggle('away', e.isIntersecting)), {{ threshold: 0.5 }}).observe($('topSetting'));
function showMsg(t){{ miniMsg(t); $('topSetting').innerHTML = `<p style="margin:0;font-size:13px;color:var(--muted);">${{t}}</p>`; $('pieWrap').style.display = 'none'; $('evOutput').style.display = 'none'; $('tipPromptCalc').style.display = 'none'; }}
const INIT_TOP = $('topSetting').innerHTML;
let judgeTimer = null, judgeLast = 0;
$('calcBtn').addEventListener('click', () => {{
  const useA = aCount.value.trim() !== '';
  const g = num(totalG), a = useA ? num(aCount) : 0, useB = HAS_B && bCount.value.trim() !== '', b = useB ? num(bCount) : 0, gb = useB ? num(bG) : 0, useC = HAS_C && cCount.value.trim() !== '', c = useC ? num(cCount) : 0;
  // 「そのうち」だけ先に押した時は、もとの回数も同じ数まで自動で上げる（成功したなら、その回も起きているため）
  PDEF.forEach((q, j) => {{ const n = num(pEls[j][0]), k = num(pEls[j][1]); if(k > n && !q.nfrom && document.activeElement !== pEls[j][0]){{ pEls[j][0].value = String(k); }} }});
  const pUse = PDEF.map((q, j) => {{ const k = num(pEls[j][1]), n = Math.max(num(pEls[j][0]), k); const t = $('pTog' + j); return {{ n, k, use: (n > 0 || k > 0) && (!q.tog || (t && t.checked)) }}; }});
  const xgOn = !(XG && XG.toggle) || document.body.classList.contains('xgon');
  const xUse = xEls.map((el, j) => ({{ k: num(el), use: el.value.trim() !== '' && (!XDEF[j].g || xgOn), gg: XDEF[j].g ? num(xgEl) : null }}));
  const {{ allow, names }} = currentAllow();
  const needG = useA || useC || xUse.some(x => x.use && x.gg === null) || (useB && !B_G);
  if(!needG && !useB && !pUse.some(x => x.use) && !names.length){{ miniMsg(''); $('topSetting').innerHTML = INIT_TOP; $('pieWrap').style.display = 'none'; $('evOutput').style.display = 'none'; $('tipPromptCalc').style.display = 'none'; return; }}
  if(needG && g <= 0){{ showMsg({json.dumps(m.get('gmsg', '総回転（通常時）を入れてください。'), ensure_ascii=False)}); return; }}
  if(useB && gb <= 0){{ showMsg({json.dumps((B or {}).get('gmsg', ''), ensure_ascii=False)}); return; }}
  if(XG && xUse.some(x => x.use && x.gg !== null && x.gg <= 0)){{ showMsg(XG.gmsg || 'ゲーム数を入れてください。'); return; }}
  if(pUse.some(x => x.use && x.k > x.n)){{ showMsg('「そのうち」の回数が、もとの回数より多くなっています。'); return; }}
  if(a > g || b > gb || c > g || xUse.some(x => x.k > (x.gg === null ? g : x.gg))){{ showMsg('回数がゲーム数を超えています。'); return; }}
  if(!allow.size){{ showMsg('押した示唆が矛盾しています。見間違いがないか確認してください。'); return; }}
  const pv = PDEF.map((q, j) => readCol('pInput' + j).map(v => Math.min(Math.max(v * q.f / 100, 1e-6), 1 - 1e-6)));
  const xv = XDEF.map((x, j) => readCol('xInput' + j)), av = readCol('aInput'), bv = readCol('bInput'), cv = readCol('cInput'), payout = readCol('payoutInput');
  const ll = SETS.map((s, i) => !allow.has(s) ? -Infinity : (useA ? binomLL(a, g, 1/av[i]) : 0) + (useB ? binomLL(b, gb, 1/bv[i]) : 0) + (useC ? binomLL(c, g, 1/cv[i]) : 0) + xUse.reduce((acc, x, j) => acc + (x.use ? binomLL(x.k, x.gg === null ? g : x.gg, 1/xv[j][i]) : 0), 0) + pUse.reduce((acc, x, j) => acc + (x.use ? binomLL(x.k, x.n, pv[j][i]) : 0), 0));
  const mx = Math.max(...ll), w = ll.map(v => v === -Infinity ? 0 : Math.exp(v - mx)), sum = w.reduce((x, y) => x + y, 0), post = w.map(x => x / sum);
  const exp = post.reduce((acc, p, i) => acc + p*SETS[i], 0);
  clearTimeout(judgeTimer);
  judgeTimer = setTimeout(() => {{ if(Date.now() - judgeLast < 60000) return; judgeLast = Date.now(); if (typeof gtag === 'function') gtag('event', 'judge_run', {{ machine: {json.dumps(key)}, has_a: useA, has_b: useB{', has_c: useC' if C else ''}, hints: names.length }}); }}, 3000);
  const top = Math.max(...post), best = post.indexOf(top), hi = post.reduce((x, p, i) => x + (HI[i] ? p : 0), 0);
  $('legend').innerHTML = post.map((p, i) => `<div class="legend-row${{HI[i] ? ' hi' : ''}}${{allow.has(SETS[i]) ? '' : ' cut'}}"><span class="sl">設定${{SETS[i]}}</span><span class="track"><span class="swatch" style="width:${{top > 0 ? (p/top*100).toFixed(1) : 0}}%;"></span></span><span class="pct">${{(p*100).toFixed(1)}}%</span></div>`).join('');
  $('pieWrap').style.display = 'block';
  $('miniBars').innerHTML = post.map((p, i) => `<span class="${{HI[i] ? 'hi' : ''}}"><i style="height:${{top > 0 ? Math.max(p/top*26, 2).toFixed(1) : 2}}px"></i><em>${{SETS[i]}}</em></span>`).join('');
  $('miniTxt').innerHTML = `<b>4以上 ${{(hi*100).toFixed(0)}}%</b>結果を見る ▼`; $('miniRes').hidden = false;
  const parts = [];
  if(g > 0) parts.push(`${{B_G ? {json.dumps(gshare, ensure_ascii=False)} : '通常時'}}${{g}}G`);
  if(useA) parts.push(`${{LABEL_A}} ${{a}}回（${{rate(g, a)}}）`);
  if(useB && B_G) parts.push(`${{{json.dumps((B or {}).get('gshare',''), ensure_ascii=False)}}}${{gb}}G`);
  if(useB) parts.push(`${{LABEL_B}} ${{b}}回（${{rate(gb, b)}}）`);
  if(useC) parts.push(`${{LABEL_C}} ${{c}}回`);
  if(XG && xUse.some(x => x.use && x.gg !== null)) parts.push(`${{XG.gshare}}${{num(xgEl)}}G`);
  xUse.forEach((x, j) => {{ if(x.use) parts.push(`${{XDEF[j].label}} ${{x.k}}回`); }});
  pUse.forEach((x, j) => {{ if(x.use) parts.push(`${{PDEF[j].label}} ${{x.k}}/${{x.n}}`); }});
  if(names.length) parts.push(`示唆：${{names.join('・')}}`);
  let say;
  const minAllow = Math.min(...allow);
  if(names.length && allow.size === 1) say = `示唆で設定${{[...allow][0]}}に絞れました。`;
  else if(names.length && minAllow >= 4) say = `示唆で設定${{minAllow}}以上に絞れています。あとは回数で上の設定を見ます。`;
  else if(hi >= 0.8) say = '高設定（4以上）の可能性がかなり高い。';
  else if(hi >= 0.6) say = '高設定寄り。ただしまだ決めきれない。';
  else if(hi <= 0.3) say = HAS_CHECKS ? '低設定寄り。示唆が出ないなら深追いは禁物。' : '低設定寄り。数字が戻らないなら深追いは禁物。';
  else say = HAS_CHECKS ? 'まだ何とも言えない範囲。示唆が1つ出れば大きく変わります。' : 'まだ何とも言えない範囲。回すほど差がはっきりします。';
  $('topSetting').innerHTML = `<div>設定4以上 <span class="big">${{(hi*100).toFixed(0)}}%</span>　期待設定 <span class="big">${{exp.toFixed(1)}}</span></div>{m.get('extra_js','')}<div style="margin-top:4px;">${{say}}</div><span class="meta">${{parts.join(' ／ ')}}</span>`;
  const sph = parseFloat($('spinsPerHour').value) || 0;
  const [hh, mm] = $('closingTime').value.split(':').map(Number);
  const closing = new Date(); closing.setHours(hh, mm, 0, 0);
  let hours = Math.max((closing - new Date()) / 3600000, 0);
  if(hours > 15) hours = 0; // 閉店後〜朝（翌日の閉店まで数えない）
  const remainG = sph * hours;
  const net = payout.map(p => BET * (p/100 - 1) * remainG);
  const ev = Math.round(post.reduce((x, p, i) => x + p*net[i], 0)) || 0;
  const sign = v => v > 0 ? '+' : (v < 0 ? '' : '±');
  $('evOutput').style.display = 'flex';
  $('evOutput').innerHTML = `<span><small>閉店まで（約${{Math.round(remainG).toLocaleString()}}G）の期待差枚</small></span><span class="n ${{ev >= 0 ? 'pos' : 'neg'}}">${{sign(ev)}}${{ev.toLocaleString()}}枚</span>`;
  $('tipPromptCalc').style.display = 'block';
}});
document.querySelectorAll('a.ref-out').forEach(a => a.addEventListener('click', () => {{
  if (typeof gtag === 'function') gtag('event', 'outbound_ref', {{ machine: {json.dumps(key)}, section: a.dataset.sec }});
}}));
// 入力やチェックを変えたら、その場で計算し直す（判別ボタンは counter.js・share.js 用に隠して残す）
(function(){{
  const btn = $('calcBtn'); let timer = null;
  function silent(){{ const g = window.gtag; window.gtag = function(a, b){{ if(a === 'event' && b === 'judge_run') return; if(typeof g === 'function') return g.apply(this, arguments); }}; try {{ btn.click(); }} finally {{ window.gtag = g; }} }}
  function auto(){{ clearTimeout(timer); timer = setTimeout(silent, 300); }}
  ['optionalCard', 'specCard', 'mainCard'].forEach(id => {{ const el = $(id); el.addEventListener('input', auto); el.addEventListener('change', auto); }});
  $('recalcBtn').addEventListener('click', () => {{ btn.click(); $('result').scrollIntoView({{ behavior: 'smooth', block: 'start' }}); }});
}})();
</script>
<script src="../share.js"></script>
<script>
SettiShare.init({share});
</script>
<script src="../counter.js"></script>
<script>
SettiCounter.init({counter});
</script>
</body>
</html>
'''
out = sys.argv[2] if len(sys.argv) > 2 else R + key + '/index.html'
open(out, 'w', encoding='utf-8').write(html)
print('written', out, len(html))
