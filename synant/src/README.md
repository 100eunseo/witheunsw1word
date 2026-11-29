# synant_quiz_interactive.html 소스 (2학기 유의어·반의어 통합)

송우고 1학년 2학기 수행평가 두 번(Lesson 2, 6월 모의고사)의 유의어·반의어를 합친 앱과 인쇄용 목록.
단어·답은 두 원본 앱의 data.json(학교 PDF와 대조 검수 완료)에서 그대로 가져온다. 여기서 단어를 고치지 말 것.

| 파일 | 내용 |
|---|---|
| `make_data.py` | `../../src/data.json` + `../../mock1-4/src/data.json` → `data.json` (유의어 91 / 반의어 85) |
| `make_template.py` | 6월 모의고사 template.html → 유의어·반의어 전용 template.html 변환 기록 |
| `build.py` | template.html + data.json → `../synant_quiz_interactive.html` |
| `verify.py` | 통합본 ↔ 두 원본 data.json 대조 (빠짐·끼어듦·뜻·출처) + HTML에 최신 데이터가 들었는지 |
| `make_list.py` | 인쇄용 목록 `../유의어반의어_통합목록.html` + `.pdf` (위든 로고 자동) |
| `crosscheck.py` | 두 세트 사이 뜻 겹침 후보 출력 (LINK를 손볼 때 참고) |

## 빌드 + 검수

```bash
cd synant/src && python3 make_data.py && python3 build.py && python3 verify.py && python3 make_list.py
```

## 합치면서 생긴 규칙

- 묶음 이름에 출처를 붙인다(`L:SPEED`, `M:G03`). 세트 사이에서 뜻이 겹치는 묶음은 `make_data.py`의 `LINK`로 잇는다.
  예: trust→distrust와 believe→doubt, increase→decrease와 advancement→decline, fair→unfair와 equal→unequal.
  이어 두지 않으면 한 문제에 정답이 둘인 보기가 나온다.
- `divide→unite`는 두 세트에 똑같이 있어 앱에선 한 문항이고, 목록 PDF엔 학교 목록대로 양쪽에 다 싣는다(뜻도 세트별 원래 뜻).
- `specific`은 Lesson 2(→precise)와 6월 모의고사(→particular)에 따로 있다. 같은 묶음으로 묶어 서로 보기로 안 나오고,
  기록 키는 `specific (구체적인)` / `specific (특정한)`으로 구분한다.
- 어려운 선지(범위 밖 오답)는 6월 모의고사 EXT 목록을 쓰되, 문항마다 묶음·뜻이 겹치지 않는 것만 미리 골라 둔다(`x`).
- 같은 답이 두 번 있는 경우(common, progress) 오답 후보에서 먼저 중복을 없앤다. Lesson 2 앱엔 이 처리가 없어
  어려운 선지 모드에서 common·progress가 답인 문항의 보기가 4개로 줄 때가 있다.
