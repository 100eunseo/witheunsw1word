# -*- coding: utf-8 -*-
"""6월 모의고사 앱 template.html → 유의어·반의어 전용 template.html
(한 번만 돌린 변환 기록. 이후 수정은 synant/src/template.html을 직접 고친다)"""
import os, re
H = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(H, '../../mock1-4/src/template.html'), encoding='utf-8').read()
def rep(old, new, n=1):
    global t
    c = t.count(old)
    assert c == n, f'{c}회 발견 (기대 {n}): {old[:60]}'
    t = t.replace(old, new)
def rsub(pat, new):
    global t
    t2, c = re.subn(pat, new, t, flags=re.S)
    assert c == 1, f'{c}회: {pat[:60]}'
    t = t2

rep('6월 모의고사 단어 시험 by 100eunseo', '유의어·반의어 통합 by 100eunseo')
rep('6월 모의고사 단어 시험 · by 100eunseo', '2학기 유의어·반의어 통합 · by 100eunseo')
rep('witheun.mock2606.', 'witheun.sw1synant.', 3)
# 탭: 본문 제거
rep('''      <button class="tab" id="tab-psg" onclick="showTab('psg')">본문</button>\n''', '')
rep("['drill','test','psg'].forEach", "['drill','test'].forEach")
rsub(r'<!-- ══════════ 본문 탭 ══════════ -->.*?</section>\n', '')
rep('renderPassage();\n', '')
# 드릴
rep('<h1>단어 드릴</h1>', '<h1>유의어·반의어 드릴</h1>')
rep('<p>목록에 있는 단어를 전부 한 바퀴 · 틀린 건 맞힐 때까지 다시 나옵니다</p>',
    '<p>Lesson 2 + 6월 모의고사 유의어·반의어를 전부 한 바퀴 · 틀린 건 맞힐 때까지 다시 나옵니다</p>')
rep('      <label class="chip on"><input type="checkbox" data-dt="1" checked onchange="drillType()">단어 뜻</label>\n', '')
rep('      <label class="chip on"><input type="checkbox" data-dt="4" checked onchange="drillType()">본문 빈칸</label>\n', '')
# 실전 빠른 시작
rep('<b>전체 시험지 · <em>80</em>문항</b>', '<b>전체 시험지 · <em>40</em>문항</b>')
rep('<span>단어 뜻 <em>20</em> · 유의어 <em>20</em> · 반의어 <em>20</em> · 본문 빈칸 <em>20</em></span>',
    '<span>유의어 <em>20</em> · 반의어 <em>20</em></span>')
rep('<b>빠른 12문항</b><span>유형별 3개씩</span>', '<b>빠른 10문항</b><span>유형별 5개씩</span>')
rsub(r'<div class="qrow4">.*?</div>\n', '''<div class="qrow">
          <button class="qbtn" onclick="quickStart(2)"><b>유의어만</b><span>20문항</span></button>
          <button class="qbtn" onclick="quickStart(3)"><b>반의어만</b><span>20문항</span></button>
        </div>
''')
# 직접 설정: 단어 뜻·본문 빈칸 칸은 숨은 값 0으로
rsub(r'          <div class="cnt">\n            <div class="cnt-l">단어 뜻</div>.*?</div>\n          </div>\n',
     '          <input id="n1" type="hidden" value="0">\n')
rsub(r'          <div class="cnt">\n            <div class="cnt-l">본문 빈칸</div>.*?</div>\n          </div>\n',
     '          <input id="n4" type="hidden" value="0">\n')
rep("if(mode === 'full'){ set(20,20,20,20);", "if(mode === 'full'){ set(0,20,20,0);")
rep("if(mode === 'fast'){ set(3,3,3,3);", "if(mode === 'fast'){ set(0,5,5,0);")
rep("$('n1').value=5; $('n2').value=5; $('n3').value=5; $('n4').value=5;",
    "$('n1').value=0; $('n2').value=10; $('n3').value=10; $('n4').value=0;")
# 기록 키: 같은 표제어(specific)가 둘이라 k 사용
rep("return pickW(src, n, x => x.w, typeNo).map(it => {", "return pickW(src, n, x => x.k, typeNo).map(it => {")
rep("return {type:typeNo, word:it.w, hint:it.wm, ansM:it.am, choices:c.choices, ans:c.ans, pick:null, key:it.w};",
    "return {type:typeNo, word:it.w, hint:it.wm, ansM:it.am, src:it.src, choices:c.choices, ans:c.ans, pick:null, key:it.k};")
rep("return {type:t, word:x.w, hint:x.wm, ansM:x.am, choices:c.choices, ans:c.ans, pick:null, key:x.w};",
    "return {type:t, word:x.w, hint:x.wm, ansM:x.am, src:x.src, choices:c.choices, ans:c.ans, pick:null, key:x.k};")
rep(": src.findIndex(v => v.w === word);", ": src.findIndex(v => (v.k || v.w) === word);")
rep("return +t === 4 ? x.ans : x.w; }", "return +t === 4 ? x.ans : (x.k || x.w); }")
# 어려운 선지: 문항마다 미리 고른 범위 밖 단어(x)만
rep("if(isHard()) pool = pool.slice(0,2).concat(shuffle(D.ext.filter(e => !clash(e.g, it.g)).map(e => e.w)).slice(0,2));",
    "if(isHard()) pool = pool.slice(0,2).concat(shuffle((it.x || []).map(j => D.ext[j]).filter(e => !clash(e.g, it.g)).map(e => e.w)).slice(0,2));")
# 같은 답(common·progress)이 두 번 있어 어려운 선지에서 보기가 4개로 줄던 문제: 먼저 중복 제거
rep("let pool = shuffle(src.filter(x => !clash(x.g, it.g)).map(x => x.a));",
    "let pool = shuffle([...new Set(src.filter(x => !clash(x.g, it.g)).map(x => x.a))]);")
# 채점 뒤 출처 표시
rep("const am = q.ansM ? ` <span style=\"opacity:.75\">${esc(q.ansM)}</span>` : '';",
    "const am = (q.ansM ? ` <span style=\"opacity:.75\">${esc(q.ansM)}</span>` : '') + srcTag(q);", 2)
rep("/* ══════════ 문항 생성 ══════════ */",
    "/* 출처 꼬리표 (Lesson 2 / 6월 모의고사) */\nfunction srcTag(q){ return q.src ? ` <span class=\"src-tag\">· ${q.src.map(s => esc(D.srcName[s])).join(' · ')}</span>` : ''; }\n\n/* ══════════ 문항 생성 ══════════ */")
rep("</style>\n<style>", "</style>\n<style>\n.src-tag{margin-left:4px;font-size:12px;font-weight:500;opacity:.55}")
open(os.path.join(H, 'template.html'), 'w', encoding='utf-8').write(t)
print('template.html 생성')
