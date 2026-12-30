# 매일 자동 업로드 런북 (Claude 예약 작업이 읽고 그대로 따름)

채널 두 개에 **하루씩 번갈아** 쇼츠 1편을 올린다. 한국어판(케빈의 투자검증소) 다음 날 영어판(Kevin's Data Lab).
같은 회차를 두 언어로 만든다: 한국어 날에 새 회차를 제작(ko·en 둘 다), 다음 날 영어판을 다시 렌더해 업로드.

## 고정 값
- 케빈 목소리: ElevenLabs voice_id `0QGmQUBGurt0EWcHn3FO`, model `eleven_v4`, generations_count 1, flow_id `FMfOrLYZxtxHxwjPSkLJ`
- Windsor.ai(유튜브) 계정: 한국어 `228033`(케빈의 투자검증소), 영어 `228071`(Kevin's Data Lab). 무료 플랜 = 하루 업로드 1개(미국 서부 자정, 한국 17:00에 초기화)
- 공개 시각: 한국어 당일 20:00 KST, 영어 당일 23:00 KST. 업로드는 `privacy_status: private` + `publish_at`(예약) → 사용자가 공개 전에 취소할 수 있게
- 카테고리 27(교육), made_for_kids false
- 영상 호스팅: 이 저장소의 `media` 브랜치(고아 브랜치, 매번 강제 푸시)에 mp4 1개만 → `https://raw.githubusercontent.com/parkyucheol-del/kevin-data-lab/media/<파일명>.mp4` 를 Windsor `video_url`로. 업로드 성공 후 빈 커밋으로 덮어써 지운다(브랜치 삭제 push는 프록시가 막음): `git checkout --orphan clr && git rm -rq --cached . ; git commit --allow-empty -m cleared && git push -f origin clr:media && git checkout -f main && git branch -D clr`
- 비밀값(키·토큰·계좌)은 절대 저장소에 쓰지 않는다

## 순서
0. 준비: `git config user.name "Kevin's Data Lab bot"; git config user.email kevinsdatalab@gmail.com`. 필요한 도구: python3, cairocffi(`pip install --break-system-packages cairocffi`), ffmpeg, 글꼴 Noto Sans CJK KR(`fc-list | grep 'Noto Sans CJK KR'`). 실험 노트 엔진(`kdl_note.py`)의 글꼴은 `assets/fonts`에 들어 있어 따로 설치하지 않는다. push는 `git -c push.negotiate=true push`.
1. `state.json` 읽기. `next_lang`과 `next_ep`가 오늘 할 일.
2. **ko 날이고 `episodes/epNN/ko.json`이 없으면 제작**:
   a. `topics.md`에서 체크 안 된 첫 주제를 고른다.
      체크 안 된 주제가 5개 이하로 남았으면 먼저 아래 "주제 보충"을 한다.
      단, 시기가 맞는 주제(계절·연말연초·FOMC·반감기·실적 시즌 등)는 그 시기에 맞춰 나오도록 목록에서 앞으로 당겨 고른다(옮긴 순서는 topics.md에도 반영). 시기가 지난 계절 주제는 다음 해로 미룬다.
   b. **먼저 `research/`를 본다** (규칙: `research/README.md`). 주제에 `research/<slug>`가 붙어 있거나 같은 주제의 `result.md`가 있으면 그 숫자·판정 후보·단점을 바탕으로 만든다.
      - `calc.py`를 돌려 최신 기간까지 다시 계산해 본다. 숫자가 거의 같으면 최신 값을 쓰고, 크게 다르거나(핵심 숫자 10% 이상) 판정이 바뀌면 영상에는 다시 계산한 값을 쓰고 보고에 "연구소 결과와 차이: …"를 적는다.
      - `데이터:`가 Coin Metrics면 거래소 공개 시세로 같은 방법을 다시 계산해 그 값을 쓴다. 다시 계산이 안 되면 그 주제는 건너뛰고 보고에 이유를 적는다.
      - `data.md` 맨 위에 `연구소: research/<slug>`를 적고, 보고에 "연구소 데이터 사용"이라고 붙인다.
      연구 결과가 없는 주제는 아래대로 직접 계산한다.
      데이터는 코드로 직접 계산한다(FRED, Ken French, Shiller, 거래소 공개 시세 API 등). **Coin Metrics community 데이터는 CC BY-NC(비상업 전용)라 쓰지 않는다** — 채널이 수익화를 목표로 하므로. Coin Metrics가 서면으로 허가하기 전까지 코인 가격·지표는 거래소 공개 시세(예: Coinbase·Kraken 일봉) 등 출처가 분명한 데이터로 계산하고, data.md와 disclaimer에 출처를 적는다. 계산 코드·결과·출처를 `episodes/epNN/data.md`에 남긴다. 기억으로 숫자를 쓰지 않는다.
   c. `episodes/ep05/en.json`을 본보기로 spec을 쓴다(장면 타입: hook, headline, dots, bars, progress, stamp, conclusion — `engine/kdl.py` 맨 위 설명). 6~8장면, 70~95초. 마지막 장면 다음 엔딩은 자동.
      **화면 스타일은 '실험 노트'**(2026-12-28 사용자 결정): spec 맨 위에 `"style": "note"`를 넣는다. 장면 타입·필드는 같고, 장면마다 손글씨 표시 `marks`를 쓴다(형식: `engine/kdl_note.py` 맨 위 설명, 본보기: `episodes/ep05/ko.json`).
      - marks는 핵심 장면(훅·증거·반전·판정)에 장면당 1~3개. 목소리가 그 순간 말하는 숫자·단어 하나를 가리킨다. 시각은 `at` 대신 `"at_word": "<그 장면 vo 속 단어>"`로 적어 목소리에 맞춘다(예: 육십구 퍼센트를 말할 때 69%에 동그라미).
      - 원본 목소리 10초가 넘는 장면은 화면이 멈춰 있지 않게, 뒤쪽 절반에 marks를 하나 이상 둔다(조회 상위 쇼츠는 몇 초마다 화면이 바뀐다).
      - 손글씨 메모(note)는 한국어 12자, 영어 4단어 안팎. 매 회차 새로 쓴다(지난 회차 문구 재사용 금지 — 회차마다 화면이 달라야 '템플릿 영상'으로 보이지 않는다). 메모에 새 숫자·주장 금지: data.md와 대본에 있는 것만.
      - ko·en spec에 각각 그 언어로 쓴다.
   d. 대본 규칙: **첫 장면은 반드시 `hook` 타입, 전체는 기승전결 구조(아래 "훅과 구조" 절 필수).** 한 장면 = 한 메시지. 숫자는 대본(vo)에서 한글로 읽기 쉽게("이백일", "삼십사 퍼센트"). 판정은 통과/실패/조건부 중 하나, 단점·한계를 반드시 한 장면 이상. 종목 추천·목표가·확신 표현 금지, "규칙상 매수/매도 신호"까지만. conclusion의 disclaimer에 "투자 권유가 아닙니다…"와 데이터 출처·기간.
   e. 각 장면 `vo`를 케빈 목소리로 생성 → `creative_get_generations`의 `preview_url`을 curl로 받아 `episodes/epNN/vo_ko/<id>.mp3`, `vo_en/<id>.mp3`. 엔딩(end)은 `assets/end_ko.mp3`·`end_en.mp3` 자동 사용.
   f. `python3 engine/kdl_note.py stills ...json`으로 장면 사진을 만들어 **직접 열어서 확인**(글자 넘침·겹침·숫자 오타, marks가 가리키는 위치·메모가 다른 글자와 겹치지 않는지). 고칠 게 있으면 spec 수정 후 다시.
2-1. **spec은 있는데 목소리가 없으면**(다른 도구·사람이 미리 쓴 `ko.json`/`en.json`, `vo_ko/`·`vo_en/` 없음): 새로 쓰지 말고 점검 후 이어서 만든다. ① spec의 숫자를 `research/<slug>/result.md`(또는 data.md)와 대조해 없는 숫자·틀린 숫자·확신 표현을 고친다 ② 위 d의 대본 규칙(판정 기준, 단점 장면, disclaimer, meta의 인스타 줄)과 "훅과 구조" 절을 지켰는지 확인(첫 장면이 `hook`이 아니면 추가) ③ e(ko·en 둘 다 목소리 생성)와 f(장면 사진 확인)를 한다. 고친 점은 보고에 한 줄로 적는다.
3. 오늘 언어로 렌더: spec에 `"style": "note"`가 있으면 `python3 engine/kdl_note.py render episodes/epNN/<lang>.json`, 없으면(EP5 이전 회차) `python3 engine/kdl.py render …` → `episodes/epNN/<lang>.mp4`(커밋하지 않음, .gitignore). 길이 60~100초, 세로 1080×1920인지 ffprobe로 확인.
4. mp4를 `media` 브랜치에 올림:
   `git checkout --orphan media && git rm -rf --cached . -q && git add -f episodes/epNN/<lang>.mp4 && git commit -m media && git push -f origin media`
   (끝나면 `git checkout -f main`)
5. Windsor `youtube_upload_video`: account, video_url(raw 주소), title, description, tags, category_id 27, made_for_kids false, privacy_status private, publish_at. 제목·설명·태그는 spec의 `meta`에서(없으면 만들어서 spec에 넣고 커밋). 제목 100자 이내. 제목은 그 주제의 검색어(topics.md의 `검색어:`, 없으면 사람들이 칠 법한 말)를 맨 앞에 두고 질문형으로 끝낸다(예: "비트코인 반감기 이후 1년, 매번 올랐을까? …"). 설명의 해시태그 줄 바로 위에 인스타 줄을 넣는다: 한국어 `📸 인스타그램: instagram.com/kevin_lab_kr`, 영어 `📸 Instagram: instagram.com/kevins_data_lab`.
6. 성공하면 media 브랜치를 빈 커밋으로 덮어쓴다(위 고정 값 참고). `uploads.md`에 한 줄(날짜, 회차, 언어, video_id, 공개 예정 시각) 추가. `state.json` 갱신(ko 다음은 en 같은 회차, en 다음은 ko 다음 회차), ko 제작했으면 `topics.md` 체크. main에 커밋·푸시(mp4 제외).
7. 사용자에게 한국어로 짧게 보고: 회차·주제·판정, 영상 링크(youtube.com/shorts/<id>), 공개 예정 시각, "공개 전에 내리려면 '케빈 EPxx 취소'라고 말해 주세요(유튜브 스튜디오에서 비공개 유지도 가능)".

## 훅과 구조 (2026-12-26 사용자 지시: "첫 3초를 항상 가장 강조하고 가장 흥미롭게", 짜임새 있게)
**첫 3초(훅)가 영상에서 가장 중요하다. 대본을 쓸 때 훅부터 정하고, 가장 공을 들인다.**
- 첫 장면은 `{"id":"hook","type":"hook","top":..,"big":..,"big_color":..,"sub":..,"ask":..,"ask_at":1.6,"vo":..}`. 첫 프레임부터 글자가 다 보이고 목소리도 바로 시작한다. 원본 목소리 4초 이내(한국어 25자 안팎, 영어 12단어 안팎).
- 내용은 그 회차에서 **가장 놀라운 결과 하나**: 믿음과 반대되는 숫자, 손실, 뜻밖의 승패. 주제 소개·인사·"검증해 봤습니다"·"100년 데이터"로 시작하지 않는다(그건 둘째 장면).
- 후보를 3개 이상 써 보고 "모르는 사람이 이 한 줄만 보고 멈출까?"로 고른다. `ask`에는 끝까지 볼 이유(풀리지 않은 궁금증)를 넣는다.
- 예: "공포에 샀더니, 13% 더 빠졌다" / "'안전한' 투자법, 3번 중 2번 졌다".
- 훅의 숫자·주장은 data.md에 있는 것만. 영상에서 답하지 않는 낚시, 과장, 결론과 어긋나는 훅은 금지.

**전체 흐름(기승전결)**
1. 훅(0~3초): 가장 놀라운 결과
2. 기: 사람들이 믿는 말 + 무엇을 검증했는지 짧게, 뒤에 나올 반전을 예고(원본 목소리 13초 이내)
3. 승: 증거 1~3장면. 뒤로 갈수록 세게, 앞 장면의 궁금증을 다음 장면이 받게 "그런데", "그럼 ~는?"으로 잇는다
4. 전: 예상을 뒤집는 반전 1장면(조건이 바뀌면? 고점이면? 요즘은?). 한계 장면은 반전 바로 뒤
5. 결: 판정 도장 → 훅에서 던진 질문에 답하는 한 문장
   - **실패 판정이어도 결론에 "그럼 데이터상 더 나았던 쪽은?"을 한 문장으로 꼭 넣는다**(2026-12-31 사용자 합의: "다 실패면 뭘 보고 사라는 거야" 방지). 예: "최고가여도 아무 날 산 것과 손해 비율은 비슷했습니다", "한 번에 산 쪽이 3번 중 2번 이겼습니다". 추천·비중·확신 표현이 아니라 "데이터상/규칙상"까지만. 화면 글자에도 넣는다.
- 같은 말을 되풀이하는 장면은 뺀다. 억지 반전은 만들지 않는다(데이터에 없으면 한계·예외를 '전'으로 쓴다).
- 장면 사진 확인 때 훅 첫 프레임을 따로 열어 본다: 1초 안에 읽히는지, 글자가 잘리지 않는지.
- 소리 없이 보는 시청자가 많다: 장면마다 목소리의 핵심 숫자·결론이 화면 글자로도 있어야 한다(목소리에만 있는 숫자 금지). 훅은 소리 없이 글자만 봐도 무엇이 놀라운지 알 수 있게 쓴다.

## 롱폼 (매주 수요일, 2026-12-27 사용자 합의)
한국어·영어를 **같은 주제로 한 번에** 만들어, 사용자가 **수요일 하루에 둘 다 직접 업로드**한다. 시간이 안 맞는 주는 목요일로 미룬다(사용자가 결정). 롱폼은 자동 업로드하지 않는다. 별도 예약 작업 "케빈 롱폼 제작"이 월요일 밤에 만들어 전달한다.
- 권장 공개: 한국어 수 21:00, 영어 수 23:30 KST(쇼츠 20:00·23:00 뒤).
1. `state.json`의 `next_lp`(예: "LP02")와 아래 "롱폼 주제"의 첫 `[ ]` 줄이 이번 할 일. 그 LP의 파일이 이미 다 있으면 새로 만들지 않고 렌더·전달만 한다.
2. 주제: 최근 쇼츠·research 결과 3~4개를 하나의 큰 질문으로 묶는다. 목록이 비면 새로 정해 추가한다. 숫자는 `research/<slug>/calc.py`를 다시 돌려 최신으로. **Coin Metrics로만 낸 결과(minus90-coins 등)는 쓰지 않는다.**
3. `long/lpNN/ko.json`·`en.json`: `long/lp01`을 본보기로, 4~6분, 가로 1920×1080. **화면은 쇼츠와 같은 '실험 노트' 스타일**(2026-12-28 사용자 결정, LP02부터): spec 맨 위에 `"style": "note"`, 장면마다 쇼츠와 같은 규칙으로 `marks`(형식: `engine/kdl_note_long.py` 맨 위 설명; 막대 강조 `hl_words`가 있으면 그 막대 값에 빨간 동그라미가 자동으로 그려진다). "훅과 구조" 절을 똑같이 지킨다: 첫 장면 `hook`은 가장 놀라운 결과로 시작(원본 목소리 첫 문장 4초 이내), 각 부는 앞 부의 궁금증을 이어받고, 뒤쪽에 가장 큰 반전, 마지막 `board`에서 훅에 답한다. "판정 기준"과 한계 장면, `thumb`도 필수.
4. 목소리: 고정 값의 케빈 목소리, 장면당 1번. 만들기 전에 ElevenLabs 남은 크레딧을 확인하고 모자라면 멈추고 알린다. 이미 있는 vo는 다시 만들지 않는다.
5. spec에 `"style": "note"`가 있으면 `python3 engine/kdl_note_long.py stills|render|thumb long/lpNN/<lang>.json`, 없으면(LP01) `engine/kdl_long.py`. 장면 사진과 썸네일을 직접 열어 확인(첫 프레임, 넘침, 숫자, marks 위치). 단어 시각이 없으면 막대 강조(`hl_words`)는 생략한다. 목소리를 만든 뒤 `creative_get_flow_run_status`의 `media[].words`를 `words_<lang>.json`으로 저장하고 `python3 engine/sync_marks.py <spec> <words>`를 돌리면 marks가 실제 단어 시각에 맞는다. 훅의 `cap_at`·`chip_at`(5초 기준 시계)로 첫 3초 안에 질문이 보이게 한다.
6. `upload_ko.md`·`upload_en.md`(lp01 형식: 제목·설명·챕터 시각·태그·설정·관련 동영상으로 연결할 쇼츠). 챕터 시각은 렌더 로그의 장면 길이로 계산한다.
7. 전달: 영상 2개, 썸네일 2개, 업로드 메모 2개를 SendUserFile로 보내고 보관함에도 넣는다. mp4 빼고 커밋·푸시(먼저 `git pull --rebase`), 주제 `[x]`, `next_lp` 증가. `next_lang`·`next_ep`·`ig_last_*`는 건드리지 않는다.
8. 사용자가 올렸다고 알려 주면 `uploads.md`에 `LPxx` 줄을 추가한다.
- 2027-01-20 무렵(4편 뒤) 롱폼 조회와 쇼츠→롱폼 유입을 보고 계속할지, 영어를 격주로 줄일지 사용자와 정한다.

### 롱폼 주제
- [x] LP01 연말연시 속설 총정리
- [x] LP02 비트코인, 도대체 언제 사야 할까? 사람들이 믿는 4가지 방법 검증 — 200일선(btc-200d-rule), 나눠 사기(dca-vs-lump), 공포에 사기(btc-fear-greed), 반감기(btc-halving). 모두 Coinbase 공개 시세
- [x] LP03 비트코인 급락에 금리 인상 공포까지, 지금 같은 장에서 데이터가 말하는 것 (2026-12-30 사용자 지정·추가 제작) — 급락일 뒤 1·7·30일, 하락장 낙폭·기간(btc-bear-cycles), 금리 인상 시작 후 1년(FRED), 10개월선(sp500-10m-rule)
- [ ] LP04 데이터로 살아남은 규칙들 — "다 실패면 뭘 보라는 거야?"에 답하는 편(2026-12-31 사용자 합의). 지금까지 통과한 것: 비트코인 200일선(btc-200d-rule), S&P 10개월선(sp500-10m-rule), 반감기 후 1년(btc-halving, 표본 3번 한계 필수). 그 사이 쇼츠에서 통과가 더 나오면 추가. 각 규칙의 대가(오르는 해에 뒤처짐, 잦은 신호, 표본 부족)와 "규칙상 지금 상태"를 같이 보여 주고, 실패한 말들에서 뒤집어 얻은 결론(데이터상 더 나았던 쪽)도 한 장면으로 정리. 추천·비중 제시 금지
- [ ] LP05 주식, 최고가·고평가인데 지금 사도 될까? — 최고가 매수, 하락 기다리기, 10개월선, CAPE(cape-10y). `long/lp05`에 계산·대본 초안 있음(목소리 없음, `data.md` 먼저 읽기)

## 데이터 출처 메모 (2026-12-20 이 환경에서 실제로 확인)
- 받아짐: Ken French 일별 시장 수익률 `https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip` (Mkt-RF+RF = 미국 전체 주식시장 일별 수익률, 1926~, 몇 달 늦게 갱신) · Shiller S&P500 월별 `https://datahub.io/core/s-and-p-500/r/data.csv` (1871~) · FRED 금리·거시 시리즈(예: DGS10) · Coinbase `api.exchange.coinbase.com/products/BTC-USD/candles` · Kraken `api.kraken.com/0/public/OHLC`
- 막힘: FRED의 주가지수 시리즈(SP500·NASDAQCOM·DJIA·WILL5000IND, 403) · Stooq · Yahoo Finance(429). 막힌 곳을 다른 방법으로 우회하지 말고 위 출처로 대체한다.
- 일별 S&P가 필요한 주제(산타 랠리 등)는 Ken French 일별 시장 수익률로 계산하고 화면·설명에 "미국 주식시장 전체(Ken French 데이터)"라고 적는다. 마지막 달 데이터가 없으면 그 해는 빼고 기간을 명시한다.

## 판정 기준(research/README.md와 같음) (2026-12-21 사용자 합의)
- 판정은 **사람들이 그 말을 쓰는 그대로의 주장**("이거 믿고 지금 해도 돼?")에 대해 내린다. 100년 평균이 아니라 '지금 그 말대로 하면 이득인가'.
- 기본은 **통과 / 실패** 둘 중 하나. **조건부는 데이터가 진짜 반반일 때만**(목표 10편에 1편 이하). 애매하면 질문(제목)을 더 구체적으로 바꿔서 통과·실패가 갈리게 한다(예: "산타 랠리 있나?" → "산타 랠리, 요즘도 통할까?").
- 옛날엔 맞았는데 요즘 틀린 경우 = 실패 + "옛날엔 있었다" 반전 장면.
- 질문을 바꾸거나 기간을 나눠도 **전체 기간 결과는 화면에 같이 보여 준다**(예: 산타 랠리 "100년 78%" 장면). 결과를 보고 유리한 질문·기간만 고르지 않는다.
- 판정이 "이 비중·이 자산을 사라"로 들릴 수 있는 회차(자산 섞기 등)는 통과 대신 조건부로 두고 비중 추천을 하지 않는다.
- **균형 규칙**(2026-12-31 사용자 합의): 주제를 고를 때 `uploads.md`·`topics.md`로 최근 쇼츠 판정을 본다. **3편 연속 실패면** 다음 회차는 `research/`의 판정 후보나 예비 계산상 통과 가능성이 있는 주제를 목록에서 앞으로 당긴다. 판정은 언제나 데이터대로만 낸다(통과를 만들려고 질문·기간을 고르지 않는다). 롱폼도 판정표에 통과가 하나 이상 있게 주제를 묶는 것을 우선한다.

## 인스타그램 릴스 (별도 예약 작업 "케빈 인스타 릴스 자동 게시", 매일 20:05·23:05 KST)
유튜브 쇼츠가 공개되는 날, 같은 영상을 같은 언어의 인스타그램 계정에 릴스로 올린다. 인스타는 예약이 안 되고 올리는 즉시 공개된다(사용자 승인: 2026-12-21, "유튜브와 같이 올리기").
- 계정: 한국어 kevin_lab_kr = Windsor instagram `17841441766193203` (20:05 실행), 영어 kevins_data_lab = `17841480889936065` (23:05 실행).
1. 실행 시각으로 언어를 정한다(20시대 = ko, 23시대 = en). `uploads.md`에 **오늘 날짜(KST)·그 언어의 쇼츠(회차 `EPxx`)** 줄이 없으면(롱폼 `LPxx` 줄은 대상 아님) 아무것도 하지 않고 끝낸다(알림도 보내지 않음).
2. 그 줄에 `취소`가 적혀 있거나 사용자가 그 회차를 취소했으면 올리지 않는다.
3. `state.json`의 `ig_last_<lang>`(예: `ig_last_ko`)이 오늘 회차(`EPxx`)면 이미 올린 것 → 끝낸다. 언어별 하루 1번만 시도(예외: 아래 5의 체험 릴스 거절 시 일반 릴스 1번).
4. 유튜브와 같은 엔진으로 다시 렌더: spec에 `"style": "note"`가 있으면 `python3 engine/kdl_note.py render episodes/epNN/<lang>.json`, 없으면 `engine/kdl.py`(vo 파일은 저장소에 있음, 새로 만들지 않음) → media 브랜치에 올려 raw 주소를 만든다(RUNBOOK 순서 4와 같은 방법).
5. Windsor `instagram_create_video_post`: account = 그 언어 계정, video_url = raw 주소, caption = spec `meta.description`에서 인스타 줄(📸…)을 빼고 해시태그 줄 위에 "🎬 유튜브: youtube.com/shorts/<video_id>\n🎥 긴 영상(롱폼)은 유튜브 '케빈의 투자검증소'(@Kevin_lab_kr)에서"(영어 "🎬 YouTube: …\n🎥 Long-form deep dives on YouTube: @kevinsdatalab") 추가, 2200자 이내, 해시태그 유지. share_to_feed true, is_ai_generated true(목소리·그래픽 AI 생성).
   - **커버** (2026-12-23 사용자 합의): 첫 장면이 `hook`이면 `thumb_offset: 2500`(2.5초, 훅 글자가 다 나온 상태; 2026-12-26 변경). `hook`이 없는 옛 회차는 `thumb_offset: 6000`(6초). 올리기 전에 `ffmpeg -ss <초> -i <mp4> -frames:v 1`로 그 프레임을 직접 열어 첫 장면 제목·큰 숫자가 다 나온 상태인지 확인(숫자가 올라가는 중이거나 다음 장면으로 넘어가 있으면 첫 장면 끝 1초 전으로 바꿈).
   - **체험용 릴스**(앱 이름: 파일럿 릴스) (2026-12-23 사용자 합의, 두 계정 모두): **팔로워 200명 이상일 때만**. 올리기 전에 Windsor get_data(instagram, 그 계정, fields followers_count)로 확인해 200 미만이면 trial_params 없이 일반 릴스로 올린다(앱 화면에 '파일럿 릴스: 팔로워 200명에 도달하면 사용 가능'으로 확인됨). 200 이상이면 `trial_params: {"graduation_strategy": "SS_PERFORMANCE"}` — 팔로워가 아닌 사람에게 먼저 보여 주고 반응이 좋으면 팔로워에게 자동 공유. 팔로워 0인 새 계정이라 일반 릴스 노출이 0이었음(kevin_lab_kr 3편 모두 조회 0, 계정 상태·도달 제한은 정상).
   - 체험용 릴스가 **게시 전에 거절되면**(계정 조건 미달·체험 릴스 한도 등 오류) 그때만 trial_params를 빼고 일반 릴스로 1번 더 올리고, 보고에 "체험 릴스 거절: <이유>, 일반 릴스로 올림"을 적는다. 게시가 됐는지 불확실한 오류면 다시 올리지 말고 Windsor get_data(instagram, media_id·date)로 먼저 확인.
6. 성공하면 media 브랜치 비우기, `state.json`에 `ig_last_<lang>: "EPxx"`, `uploads.md`의 그 줄 끝에 ` · IG 릴스 <media id>`(체험용이면 ` · IG 체험릴스 <media id>`) 추가, 커밋·푸시. 사용자에게 짧게 알림(회차, 언어, 릴스 올림).
7. 실패하면 우회하지 말고 이유를 알린다.

## 영상 보관함 갱신 (업로드 성공한 날마다, 필수)
사용자가 완성 파일을 받는 곳은 비공개 Artifact "케빈 영상 보관함" `https://claude.ai/artifact/DcJZrPwnASLcciPKpUcvZ6` 이다. 페이지 원본은 저장소 `vault/index.html`, 목록은 `vault/list.json`(최신 회차가 맨 앞).
1. Artifact `action: "read"`, `url` 위 주소로 먼저 읽는다(다른 대화에서 만든 Artifact라 읽어야 갱신 가능).
2. `vault/list.json`에 오늘 회차를 넣는다. 같은 회차(id `EPxx`)가 있으면 그 항목의 `items`에 오늘 언어 파일을 추가하고 `d`를 갱신, 없으면 맨 앞에 새 항목 `{"id":"EPxx","t":"EPxx · <주제> (쇼츠)","dir":"EPxx_<주제 짧게>","d":"<언어>: <공개 예정 시각> · youtube.com/shorts/<id>","items":[...]}`. 파일 이름은 `EPxx_<lang>.mp4`, `EPxx_upload_<lang>.md`(spec meta의 제목·설명·태그와 영상 링크).
3. 주의: 순서 4의 media 브랜치 작업(`git checkout -f main`)이 작업 폴더의 mp4를 지운다. 그래서 순서 4 **전에** `episodes/epNN/<lang>.mp4`를 저장소 밖(스크래치 폴더)에 복사해 두고 그 복사본을 쓴다.
4. Artifact 게시: `file_path` = `vault/index.html`, `url` = 위 주소, `files` = `{"f/list.json": "vault/list.json", "f/EPxx_<lang>.mp4": <mp4 경로>, "f/EPxx_upload_<lang>.md": {"from": <md 경로>, "contentType": "text/plain"}}`. `capabilities`는 넘기지 않는다(기존 downloads 유지). 기존 파일은 그대로 남는다.
5. `vault/list.json`(mp4 제외)을 커밋. 사용자 보고에 "보관함에 추가했어요" 한 줄.
- 보관함 용량은 버전당 256MB·파일 511개. 회차가 쌓여 200MB를 넘기면 오래된 회차 mp4를 `null`로 빼기 전에 사용자에게 먼저 물어본다.
- 실패해도 업로드 자체는 성공으로 두고, 보고에 "보관함 추가 실패: <이유>"를 적는다.

## 조회수 기록 (매일 업로드 전, 2026-12-27 사용자 합의)
- Windsor get_data(connector youtube, 계정 228033·228071, fields account_name, video_title, video_view_count, video_like_count, video_comment_count, date_from 2026-12-18, date_to 오늘)로 영상별 누적 숫자를 받는다.
- `stats.md`의 표를 통째로 다시 쓴다(오늘 날짜 기준 스냅샷): `| 회차 | 언어 | 형식(쇼츠/롱폼) | 제목 | 조회 | 좋아요 | 댓글 | 공개 후 일수 |`. 제목으로 uploads.md 회차와 맞춘다. 맨 아래에 `기록: YYYY-MM-DD` 한 줄.
- 일요일 실행에는 추가로 average_view_percentage(평균 시청 비율)와 subscribers_gained를 같은 표에 넣고, 댓글이 있으면 comment_text를 받아 질문 형태 댓글을 `research/ideas.md`에 `(시청자 질문)` 표시로 옮긴다(작성자 이름은 적지 않는다).
- 해석 규칙: 공개 후 3일 이상 지난 같은 언어·형식끼리만 비교한다. 상위 주제와 비슷한 축(코인 폭락, 장기 데이터 반박 등)을 주제 보충·연구 순서에서 앞으로 올린다. 숫자가 적은 채널(영어, 롱폼)은 아직 결론 내지 않는다.
- Windsor가 막히면 건너뛰고 보고에 한 줄. 이것 때문에 업로드를 멈추지 않는다.

## 주제 스카우트 (매주 일요일 실행에, 2026-12-27 사용자 합의)
목적: 조회수 따라가기만으로는 못 찾는 "크게 터질 주제"를 바깥에서 찾는다. WebSearch 8~12회.
- 찾는 곳: ① 유명인·전문가가 공개적으로 한 투자 주장(버핏, 세일러, 캐시 우드, 달리오, 국내 유명 유튜버·증권사 리서치 등) ② 해외 투자 유튜버·커뮤니티(레딧 r/investing·r/Bitcoin·r/wallstreetbets, 국내 커뮤니티)에서 이번 주 많이 퍼진 주장 ③ 연구 기관·논문(SSRN 인기 논문, AQR, Alpha Architect, Research Affiliates)의 새 결과 ④ 이번 주 뉴스 사건 → "과거 비슷한 때 어땠나"로 바꿀 수 있는 것 ⑤ stats.md 상위 영상과 비슷한 주제.
- 거르는 기준: 주제 보충 ①~⑥과 같다. 추가로 유명인 주장은 원문 출처(링크·날짜)로 실제 발언인지 확인한 것만, "이 사람 틀렸다" 조롱이 아니라 "이 주장, 데이터로 보면?" 형식으로. 공개 데이터로 직접 계산할 수 없으면 넣지 않는다.
- 결과는 `research/ideas.md` 맨 아래 "## 스카우트 YYYY-MM-DD" 아래 3~5줄: `- 질문 — 출처(누가·어디서·날짜, 링크) — 왜 클릭할까(한 줄) — 데이터 가능 여부`. 가장 유력한 1개에 `★` 표시.
- 보고에 "이번 주 스카우트: ★ <제목>" 한 줄. 연구소 방이 ★부터 연구한다.

## 사용자 PC 보관 (가능할 때만)
- 이 실행에 사용자 컴퓨터 폴더 도구(mcp__remote-devices__ 파일 도구 또는 device_bash)가 있고 `C:\AI\Kevin_lab` 폴더가 연결돼 있으면, 업로드가 끝난 뒤 그 아래 `EPxx_<주제 짧게>\` 폴더(롱폼은 `LPxx_<주제>\`)를 만들어 완성 영상(<lang>.mp4), 썸네일·장면 사진, spec의 meta(제목·설명·태그)를 담은 `upload_<lang>.md`를 넣는다. 같은 회차 폴더가 있으면 그 안에 언어별로 추가한다.
- 도구가 없거나 컴퓨터가 꺼져 있으면 건너뛰고, 보고에 "PC 저장은 건너뜀(컴퓨터 연결 없음)" 한 줄만 붙인다. 이것 때문에 업로드를 멈추지 않는다.
- PC 폴더의 파일을 지우거나 덮어쓰지 않는다(새 파일만 추가).

## 실패 시
- 업로드 한도·연결 끊김·목소리 생성 실패 등으로 막히면 억지로 우회하지 말고, 만든 데까지 커밋하고 무엇이 막혔는지 사용자에게 알린다. 같은 업로드를 두 번 시도하지 않는다(중복 영상 방지: 먼저 Windsor get_data로 오늘 올라간 영상 제목 확인).

## 주제 보충 (남은 주제 5개 이하일 때, ko 제작 날에)
- **`research/ideas.md`의 후보를 먼저** 옮기고(옮긴 줄은 `[옮김 날짜]` 표시), 모자라면 새로 만든다.
- 새 주제 10개를 `topics.md` 맨 아래 "## 보충" 아래에 추가하고 커밋한다. 형식: `- [ ] 질문 — 검증 방법 (데이터 출처, 기간)`.
- 고르는 기준: ① "많이들 믿는 투자 상식/규칙"을 질문형으로 ② 공개 데이터(FRED, Ken French, Shiller, alternative.me, 거래소 공개 시세 등 — Coin Metrics community는 비상업 라이선스라 제외)로 코드로 직접 계산 가능 — 추가 전에 그 데이터가 실제로 받아지는지 한 번 확인 ③ 이미 다룬 주제·목록에 있는 주제와 겹치지 않기 ④ 코인과 주식·거시를 섞어서 한쪽으로 몰리지 않게 ⑤ 특정 종목 추천처럼 읽히는 주제, 정치·선거 편들기로 읽히는 주제는 제외.
- ⑥ **검색 수요 먼저** (2026-12-21 사용자 합의): 후보마다 사람들이 실제로 검색창에 치는 말(예: "비트코인 반감기 이후", "적립식 vs 거치식", "S&P500 지금 사도 될까")로 바꿔 보고, WebSearch로 그 말이 기사·커뮤니티·질문 글에 실제로 많이 나오는지 한 번 확인한다. 검색되는 말이 분명한 주제를 먼저 넣고, 계절·뉴스성 주제보다 오래 찾아질 주제를 우선한다. topics.md 줄 끝에 `검색어: <말>`을 붙인다. 단, 검색 수요 때문에 ①~⑤를 어기지 않는다(특히 종목 추천처럼 읽히는 인기 검색어는 제외).
- `stats.md`(조회수 기록)에서 반응이 좋았던 주제와 비슷한 쪽, `research/ideas.md`의 ★·(시청자 질문) 줄을 먼저 넣는다.
- 그날 사용자 보고에 "새 주제 N개 추가: …(제목만)"을 붙이고, 빼고 싶으면 운영 방에서 말해 달라고 안내한다.

## 자체 서비스 소개 (운영자가 만든 서비스)
채널의 신뢰("추천 안 하고 데이터만 본다")가 우선이다. 소개는 아래 규칙 안에서만.
- `topics.md`에서 `[소개: 서비스명]` 태그가 붙은 회차에만 넣는다. 태그 없는 회차에는 넣지 않는다.
- 넣는 곳은 **설명란(meta.description) 맨 아래**뿐. 대본(vo)·화면에는 넣지 않는다(사용자가 따로 요청한 경우 제외).
- 운영자가 직접 만든 서비스라는 사실을 반드시 같은 문단에 밝힌다. 가격·수익률 약속·"꼭 쓰세요" 같은 표현 금지. 영상 결론과 무관하게 "확인해 볼 수 있는 도구"로만 소개.
- 문구(spec의 meta.description 끝에 그대로 붙임):
  - PurgeFi 한국어: `🔧 지갑 정리 도구: PurgeFi (https://purgefi.com) — 솔라나 지갑의 빈 토큰 계정을 닫고 묶인 SOL 렌트를 돌려받는 도구입니다.\n※ 이 채널 운영자가 직접 만든 서비스입니다(이해관계 있음).`
  - PurgeFi 영어: `🔧 Wallet cleanup tool: PurgeFi (https://purgefi.com) — closes empty Solana token accounts and returns the locked SOL rent.\n※ Built by the creator of this channel (disclosure: I have a stake in it).`
- AlphaPipeline은 개발자·AI 에이전트용이라 쇼츠 소개 대상이 아니다. 실제로 그 회차 데이터를 AlphaPipeline으로 뽑았을 때만 출처 줄에 "데이터 일부: AlphaPipeline(운영자 제작)"으로 적는다.
- 주제를 보충할 때, 소개 태그 회차는 10편 중 최대 1편으로 한다.

