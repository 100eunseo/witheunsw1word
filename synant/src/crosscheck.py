# 두 세트 사이 뜻 겹침 후보 출력 (검토용)
import json, re, os
H = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(H, '../../src/data.json')))
B = json.load(open(os.path.join(H, '../../mock1-4/src/data.json')))
def toks(m): return {t.strip() for t in re.split(r'[,;/]', m) if t.strip()}
def bg(s):
    s = re.sub(r'[^가-힣]', '', s); return {s[i:i+2] for i in range(len(s)-1)}
for k in ['syn', 'ant']:
    print('=====', k)
    for x in A[k]:
        for y in B[k]:
            ex = {x['w'].lower(), x['a'].lower()} & {y['w'].lower(), y['a'].lower()}
            tw = (toks(x['wm']) | toks(x['am'])) & (toks(y['wm']) | toks(y['am']))
            b1 = len(bg(x['wm']) & bg(y['wm'])) + len(bg(x['am']) & bg(y['am']))
            if ex or tw or b1 >= 2:
                print(f"{x['w']}→{x['a']} ({x['wm']}/{x['am']})  ~  {y['w']}→{y['a']} ({y['wm']}/{y['am']})  {ex or ''} {tw or ''} b{b1}")
