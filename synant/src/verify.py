# -*- coding: utf-8 -*-
"""통합 data.json ↔ 두 원본 앱 data.json 대조 (두 원본은 학교 PDF와 대조 검수 완료본)
 - 원본의 유의어·반의어 짝이 하나도 빠지거나 바뀌지 않았는지
 - 통합본에 원본에 없는 짝이 끼어들지 않았는지
 - 배포 HTML에 최신 data.json이 들어갔는지"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
ld = lambda p: json.load(open(os.path.join(H, p), encoding='utf-8'))
L, M, C = ld('../../src/data.json'), ld('../../mock1-4/src/data.json'), ld('data.json')
bad = 0
for k, name in (('syn', '유의어'), ('ant', '반의어')):
    orig = {}
    for tag, D in (('L', L), ('M', M)):
        for x in D[k]: orig.setdefault((x['w'], x['a']), set()).add(tag)
    got = {(o['w'], o['a']): set(o['src']) for o in C[k]}
    for pair, tags in orig.items():
        if pair not in got: print(f'✗ {name} 빠짐: {pair}'); bad += 1
        elif got[pair] != tags: print(f'✗ {name} 출처 다름: {pair} {got[pair]} vs {tags}'); bad += 1
    for pair in got:
        if pair not in orig: print(f'✗ {name} 원본에 없음: {pair}'); bad += 1
    # 뜻도 원본 뜻을 그대로 포함하는지
    for tag, D in (('L', L), ('M', M)):
        for x in D[k]:
            o = next(o for o in C[k] if (o['w'], o['a']) == (x['w'], x['a']))
            if x['wm'] not in o['wm'] or x['am'] not in o['am'] or o['ms'].get(tag) != [x['wm'], x['am']]:
                print(f'✗ {name} 뜻 다름: {x["w"]}'); bad += 1
    print(f'{name}: 원본 L {len(L[k])} + M {len(M[k])} → 통합 {len(C[k])} (공통 {len(L[k]) + len(M[k]) - len(C[k])})')
html = open(os.path.join(H, '../synant_quiz_interactive.html'), encoding='utf-8').read()
if open(os.path.join(H, 'data.json'), encoding='utf-8').read() not in html:
    print('✗ HTML에 최신 data.json이 없음 — build.py를 다시 돌릴 것'); bad += 1
print('검수 통과' if not bad else f'문제 {bad}건'); sys.exit(1 if bad else 0)
