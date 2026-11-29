# -*- coding: utf-8 -*-
"""송우고1 2학기 유의어·반의어 통합 데이터

Lesson 2 앱(../../src/data.json)과 6월 모의고사 앱(../../mock1-4/src/data.json)의
유의어·반의어를 그대로 가져와 합친다. 두 앱은 빌드 후 원본 PDF와 대조 검수를 마쳤으므로
단어·답은 여기서 손대지 않는다 (verify.py가 두 data.json과 다시 대조한다).

합칠 때 하는 일
 1) 묶음 이름 앞에 출처를 붙인다 (L:SPEED, M:G03) — 두 세트의 이름이 우연히 겹치지 않게.
 2) 두 세트에 똑같이 있는 짝(divide→unite)은 하나로 합치고 출처를 둘 다 적는다.
 3) 세트 사이에서 뜻이 겹치는 묶음은 LINK로 이어 '정답이 둘'인 보기를 막는다.
 4) 어려운 선지(범위 밖 오답)는 6월 모의고사 EXT 목록을 쓰되, 문항마다 쓸 수 있는 것만 미리 고른다.
"""
import json, os, re

H = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(H, '../../src/data.json'), encoding='utf-8'))
M = json.load(open(os.path.join(H, '../../mock1-4/src/data.json'), encoding='utf-8'))

SRC_NAME = {'L': 'Lesson 2', 'M': '6월 모의고사'}

# ── 세트 사이 의미 묶음 연결 ─────────────────────────────────
LINK = [
    # 유의어
    ('M:G27', 'L:PRECISE'), ('M:G27', 'L:SPECIAL'),   # specific → precise / particular
    ('L:GROW', 'M:G03'),      # boost→enhance · enhance→improve · advancement→decline · increase→decrease
    ('L:SPEED', 'M:G11'),     # rapidly→quickly ~ immediately→instantly, gradually ~ eventually
    ('L:EFFORT', 'M:G04'),    # effort→endeavor ~ trial→attempt
    ('L:VARIED', 'M:G01'),    # various→diverse ~ variety→diversity
    ('L:POSS', 'M:G26'),      # possibility · be likely to ~ likely to · potentially · chances are
    ('L:INDEP', 'M:G10'),     # autonomous(자율적인) ~ spontaneous(자발적인)
    ('L:CHAOS', 'M:G03'),     # fall apart→collapse ~ drop→decrease
    ('L:FAIRHON', 'M:G16'),   # fair→unfair ~ equal→unequal
    # 반의어
    ('L:TRUST', 'M:G25'),     # trust→distrust ~ believe→doubt
    ('L:FOCUS', 'M:G15'),     # prioritize→neglect ~ pay attention to→ignore
    ('L:DIVIDE', 'M:G05'),    # divide→unite (양쪽 세트)
    ('L:AMOUNT', 'M:G02'),    # at least
    # 범위 밖 오답(EXT, 6월 모의고사 목록)과 Lesson 2 묶음
    ('M:X_TRUST', 'L:TRUST'), ('M:X_LIMIT', 'L:LIMIT'), ('M:X_KEEP', 'L:KEEP'),
    ('M:X_PERSIST', 'L:PERSIST'), ('M:X_BLOCK', 'L:FOCUS'), ('M:X_BLOCK', 'M:G13'),
    ('M:X_HONEST', 'L:FAIRHON'), ('M:X_SPEED', 'L:SPEED'), ('M:X_HUNGER', 'L:HUNGER'),
    ('M:X_OFTEN', 'L:SPECIAL'), ('M:X_OLD', 'L:TIME'), ('M:X_OLD', 'L:MODERN'),
    ('M:X_WEAK', 'M:G03'), ('M:X_DOUBT', 'M:G25'), ('M:X_CARRY', 'L:CARRY'),
]

parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[rb] = ra
for a, b in LINK: union(a, b)

def groups(tag, g):
    return sorted({find(tag + ':' + x) for x in g})

def toks(m):
    return {t.strip() for t in re.split(r'[,;/]', m) if t.strip()}

def merge(kind):
    out, seen = [], {}
    for tag, D in (('L', L), ('M', M)):
        for x in D[kind]:
            pair = (x['w'].lower(), x['a'].lower())
            if pair in seen:                       # 두 세트에 똑같은 짝
                o = seen[pair]
                o['ms'][tag] = [x['wm'], x['am']]
                o['src'].append(tag)
                if x['am'] not in o['am']: o['am'] += ', ' + x['am']
                if x['wm'] not in o['wm']: o['wm'] += ', ' + x['wm']
                o['g'] = sorted(set(o['g']) | set(groups(tag, x['g'])))
                continue
            o = {'w': x['w'], 'wm': x['wm'], 'a': x['a'], 'am': x['am'],
                 'g': groups(tag, x['g']), 'src': [tag], 'ms': {}}
            o['ms'][tag] = [x['wm'], x['am']]   # 목록 PDF는 세트별 원래 뜻 그대로
            seen[pair] = o
            out.append(o)
    # 같은 표제어가 두 번(specific) → 기록 키를 뜻으로 구분
    cnt = {}
    for o in out: cnt[o['w'].lower()] = cnt.get(o['w'].lower(), 0) + 1
    for o in out:
        o['k'] = f"{o['w']} ({o['wm']})" if cnt[o['w'].lower()] > 1 else o['w']
    return out

SYN, ANT = merge('syn'), merge('ant')

# 같은 표제어는 같은 묶음끼리 묶어 둔다 (specific의 두 답이 서로 보기로 나오지 않게)
for T in (SYN, ANT):
    byw = {}
    for o in T: byw.setdefault(o['w'].lower(), []).append(o)
    for lst in byw.values():
        if len(lst) > 1:
            gs = set().union(*[set(o['g']) for o in lst])
            for o in lst: o['g'] = sorted(gs)

# ── 어려운 선지용 범위 밖 단어 ──────────────────────────────
ALLW = {s.lower() for T in (SYN, ANT) for o in T for s in (o['w'], o['a'])}
ALLW |= {w['w'].lower() for D in (L, M) for w in D['words']}
EXT = [{'w': e['w'], 'm': e['m'], 'p': e['p'], 'g': groups('M', e['g'])}
       for e in M['ext'] if e['w'].lower() not in ALLW]
for T in (SYN, ANT):
    for o in T:
        mine, mt = set(o['g']), toks(o['wm']) | toks(o['am'])
        o['x'] = [j for j, e in enumerate(EXT) if not (set(e['g']) & mine) and not (toks(e['m']) & mt)]

# ── 보기가 충분한지 점검 (정답 1 + 오답 4) ────────────────────
for name, T in (('유의어', SYN), ('반의어', ANT)):
    for o in T:
        pool = {y['a'] for y in T if not (set(y['g']) & set(o['g']))} - {o['a']}
        assert len(pool) >= 4, f'{name} {o["w"]}: 오답 후보 {len(pool)}개뿐'
        assert len(o['x']) >= 2, f'{name} {o["w"]}: 범위 밖 오답 {len(o["x"])}개뿐'

data = {
    'lesson': {
        'id': 'sw1synant',
        'title': '2학기 유의어·반의어 통합',
        'sub': '송우고 1학년 · Lesson 2 + 6월 모의고사',
        'school': '송우고등학교',
    },
    'srcName': SRC_NAME,
    'words': [], 'blanks': [], 'passage': {'titleEn': '', 'titleKo': '', 'paras': []},
    'ext': EXT, 'syn': SYN, 'ant': ANT,
}
with open(os.path.join(H, 'data.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))

dup = [o for T in (SYN, ANT) for o in T if len(o['src']) > 1]
print(f"data.json: 유의어 {len(SYN)} (L {sum('L' in o['src'] for o in SYN)} / M {sum('M' in o['src'] for o in SYN)})"
      f" · 반의어 {len(ANT)} (L {sum('L' in o['src'] for o in ANT)} / M {sum('M' in o['src'] for o in ANT)})"
      f" · 범위 밖 {len(EXT)}")
print('  두 세트 공통:', ', '.join(f"{o['w']}→{o['a']}" for o in dup))
