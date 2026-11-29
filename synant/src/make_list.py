# -*- coding: utf-8 -*-
"""통합 data.json → 인쇄용 유의어·반의어 목록 (HTML → PDF)

    python3 make_list.py          # ../유의어반의어_통합목록.html + .pdf

A4 세로, 검은 선 표. 한글은 G마켓 산스, 영어는 Pretendard. 꼬리말 오른쪽 아래 위든 로고.
"""
import json, os, subprocess, html

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, '..')
D = json.load(open(os.path.join(H, 'data.json'), encoding='utf-8'))
FONTS = os.path.join(H, '..', 'fonts')
e = html.escape

def table(rows, tag, col):
    trs = []
    for i, o in enumerate(rows, 1):
        wm, am = o['ms'][tag]                       # 그 세트 목록의 뜻 그대로
        both = ' <span class="both">(Lesson 2와 같음)</span>' if tag == 'M' and len(o['src']) > 1 else ''
        trs.append(f'<tr><td class="n">{i}</td><td class="en">{e(o["w"])}</td><td class="ko">{e(wm)}</td>'
                   f'<td class="en">{e(o["a"])}</td><td class="ko">{e(am)}{both}</td></tr>')
    return (f'<table><colgroup><col class="c-n"><col class="c-en"><col class="c-ko"><col class="c-en"><col class="c-ko"></colgroup>'
            f'<thead><tr><th></th><th>단어</th><th>뜻</th><th>{col}</th><th>뜻</th></tr></thead>'
            f'<tbody>{"".join(trs)}</tbody></table>')

def section(kind, title, col, roman):
    T = D[kind]
    parts = []
    for tag in ('L', 'M'):
        # 두 세트 공통 짝(divide→unite)은 학교 목록대로 양쪽에 다 싣고, 6월 모의고사 쪽에 '(Lesson 2와 같음)'
        rows = [o for o in T if tag in o['src']]
        parts.append(f'<h3>{D["srcName"][tag]} <small>{len(rows)}개</small></h3>' + table(rows, tag, col))
    dup = [o for o in T if len(o['src']) > 1]
    note = f' · {", ".join(o["w"] + "→" + o["a"] for o in dup)}는 두 세트 공통' if dup else ''
    return (f'<section><h2>{roman}. {title} <small>Lesson 2 + 6월 모의고사{note}</small></h2>'
            + ''.join(parts) + '</section>')

css = f'''
@font-face{{font-family:'GKo';src:url('file://{FONTS}/GmarketSansLight.woff');font-weight:300;unicode-range:U+1100-11FF,U+3130-318F,U+AC00-D7A3}}
@font-face{{font-family:'GKo';src:url('file://{FONTS}/GmarketSansMedium.woff');font-weight:500;unicode-range:U+1100-11FF,U+3130-318F,U+AC00-D7A3}}
@font-face{{font-family:'GKo';src:url('file://{FONTS}/GmarketSansBold.woff');font-weight:700;unicode-range:U+1100-11FF,U+3130-318F,U+AC00-D7A3}}
@page{{size:A4;margin:14mm 13mm 16mm}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:'GKo','Pretendard Variable',Pretendard,sans-serif;color:#111;font-size:9.6pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.head{{border-bottom:1.6pt solid #111;padding-bottom:3mm;margin-bottom:5mm;display:flex;align-items:flex-end;justify-content:space-between}}
.head h1{{font-family:'GKo';font-weight:700;font-size:19pt;margin:0;letter-spacing:-.3pt}}
.head .sub{{color:#666;font-size:9pt;margin-top:1.5mm}}
.head .sub span+span{{border-left:.6pt solid #bbb;margin-left:2.2mm;padding-left:2.2mm}}
.head .name{{font-size:9.5pt;white-space:nowrap}}
.head .name u{{display:inline-block;width:30mm;border-bottom:.6pt solid #111;margin-left:1.5mm}}
h2{{font-weight:700;font-size:13pt;margin:0 0 2.5mm}}
h2 small{{font-weight:300;font-size:9pt;color:#666;margin-left:2mm}}
h3{{font-weight:500;font-size:10.5pt;margin:4mm 0 1.6mm}}
h3 small{{font-weight:300;color:#666;font-size:8.8pt;margin-left:1mm}}
section+section{{break-before:page}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}
thead{{display:table-header-group}}
tr{{break-inside:avoid}}
th{{font-weight:500;font-size:8.8pt;text-align:left;border-top:1pt solid #111;border-bottom:.8pt solid #111;padding:1.4mm 2mm}}
td{{border-bottom:.4pt solid #bbb;padding:1.25mm 2mm;vertical-align:top;line-height:1.35}}
td.n{{color:#555;font-size:8.6pt;text-align:right;padding-right:2.5mm}}
td.en{{font-family:'Pretendard Variable',Pretendard,sans-serif;font-weight:600;font-size:10pt}}
td.ko{{font-weight:300}}
.both{{color:#777;font-size:8pt}}
col.c-n{{width:8mm}} col.c-en{{width:37mm}}
'''

doc = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8">
<title>2학기 유의어·반의어 통합 목록</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>{css}</style></head><body>
<div class="head"><div><h1>2학기 유의어·반의어 통합</h1>
<div class="sub"><span>송우고 1학년</span><span>Lesson 2 + 6월 모의고사</span><span>Witheun.</span></div></div>
<div class="name">이름<u></u></div></div>
{section('syn', '유의어', '유의어', 'Ⅰ')}
{section('ant', '반의어', '반의어', 'Ⅱ')}
</body></html>'''

hp = os.path.join(OUT, '유의어반의어_통합목록.html')
pp = os.path.join(OUT, '유의어반의어_통합목록.pdf')
open(hp, 'w', encoding='utf-8').write(doc)
chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
subprocess.run([chrome, '--headless=new', '--disable-gpu', '--allow-file-access-from-files',
                '--no-pdf-header-footer', '--virtual-time-budget=8000',
                f'--print-to-pdf={pp}', 'file://' + hp], check=True, capture_output=True)
subprocess.run(['python3', os.path.expanduser('~/.claude/scripts/witheun-logo/stamp_logo.py'), pp], check=True)
print('목록:', hp); print('PDF :', pp)
