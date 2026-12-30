"""LP03 spec 생성: python3 long/lp03/build.py -> ko.json, en.json (숫자는 data.md).
다시 만들면 engine/sync_marks.py도 다시 돌린다(목소리 단어 시각)."""
import json, os, csv
D = os.path.dirname(os.path.abspath(__file__))
G = list(csv.reader(open(os.path.join(D, "bear_paths.csv"))))[1:]
G = [g for g in G if int(g[0]) <= 440]  # 세 하락장 모두 값이 있는 구간
X = [g[0] for g in G[:-1]] + [""]; P17, P21, P25 = ([float(g[k]) for g in G] for k in (1, 2, 3))
def b(label, v, color, disp): return {"label": label, "value": abs(v), "color": color, "display": disp, "prefix": disp[0] if disp[0] in "+-" else "", "suffix": "".join(ch for ch in disp if ch not in "+-.0123456789"), "decimals": len(disp.split(".")[1].rstrip("%x배")) if "." in disp else 0}
def ci(tg, w, word=None, color=None):
    if word and tg != "lines0": return {"type": "underline", "target": tg, "at_word": w, "word": word, "color": color or "red"}
    return {"type": "circle", "target": tg, "at_word": w, **({"word": word} if word else {}), **({"color": color} if color else {})}
def ul(tg, w, word=None, color="blue"): return {**ci(tg, w, word, color), "type": "underline"}
def nt(t, x, y, w, color="red", rot=-4, size=80, maxw=480): return {"type": "note", "t": t, "x": x, "y": y, "at_word": w, "color": color, "rot": rot, "size": size, "maxw": maxw}

def ko():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "금리를 올리기 시작했는데, 주식은 여섯 번 중 다섯 번 올랐어요. 그럼 급락한 비트코인은요? 사흘 만에 이십칠 퍼센트가 빠지고, 금리까지 오르는 지금. 이럴 때 사람들이 하는 네 가지 말을 데이터로 확인해 봤어요. 통과한 건 딱 하나고, 그 하나가 지금 아슬아슬한 자리에 있어요.",
      chapter="인트로", y=300, lines=[{"t": "금리 인상이 시작된 뒤 1년, 주식은", "size": 88}], big={"text": "6번 중 5번 올랐다", "color": "yellow", "size": 180},
      captions=["그럼 급락한 비트코인은? · 지금 같은 장, 데이터로 보면"], chips=[["급락하면 반등", "blue"], ["하락장은 1년", "blue"], ["금리 인상=폭락", "blue"], ["깨지면 피한다", "blue"]], chip_at=[1.3, 1.6, 1.9, 2.2], cap_at=0.3,
      marks=[ul("lines0", "올리기 시작", "금리 인상", "red"), nt("통과는 딱 하나", 1540, 985, "딱 하나", "blue")])
    a("c1", "chapter", "첫 번째 말, 이렇게 크게 빠졌으니 곧 반등한다. 비트코인이 하루에 십 퍼센트 넘게 빠진 날마다, 그날 샀다고 해 볼게요.",
      chapter="1부 · 급락한 날 사기", num="1부", title="크게 빠졌으니 곧 반등한다?", sub="비트코인이 하루 -10% 넘게 빠진 날 종가에 매수", marks=[ul("sub", "십 퍼센트", "-10%", "red")])
    a("s2", "bars", "이천십오년부터 그런 날이 마흔두 번 있었어요. 다음 날 오른 비율은 육십이 퍼센트로, 아무 날 오십이 퍼센트보다 높아요. 그런데 일주일 뒤엔 오십오 대 오십사로 똑같아지고, 한 달 뒤엔 육십오 대 오십칠. 조금 낫긴 하죠?",
      title="급락한 날 샀다면, 올랐을 확률은?", sub="비트코인 2015~2026.12.29 · 급락일 42번(한 달 뒤는 40번) vs 아무 날",
      bars=[b("1일 뒤\n급락일", 61.9, "red", "62%"), b("1일 뒤\n아무 날", 52.2, "blue", "52%"), b("7일 뒤\n급락일", 54.8, "red", "55%"), b("7일 뒤\n아무 날", 54.0, "blue", "54%"), b("30일 뒤\n급락일", 65.0, "red", "65%"), b("30일 뒤\n아무 날", 57.0, "blue", "57%")],
      result="조금 낫지만, 확실한 반등은 아니에요", result_color="yellow", detail="급락은 몰려서 와서, 서로 떨어진 시기로 세면 26번뿐", marks=[ci("value0", "육십이"), ci("value2", "오십오 대"), ci("value4", "육십오")])
    a("s3", "bars", "문제는 언제 급락했느냐예요. 이백일 평균 위에서 급락한 날은, 한 달 뒤 보통 육 점 육 퍼센트. 그런데 지금처럼 이백일 평균 아래, 이미 약한 장에서 급락한 날은 일 점 칠 퍼센트. 아무 날에 산 이 점 팔 퍼센트보다도 못했어요.",
      title="약한 장에서 급락했다면?", sub="사서 30일 뒤 수익 중앙값 · 급락일 = 하루 -10% 이상", bars=[b("200일선 위\n급락 22번", 6.6, "green", "+6.6%"), b("200일선 아래\n급락 15번", 1.7, "red", "+1.7%"), b("아무 날\n4,151일", 2.8, "blue", "+2.8%")],
      result="약한 장의 급락은 아무 날보다 못했어요", result_color="red", detail="지금: 200일선보다 29% 아래 (12월 29일)", marks=[ci("value0", "육 점 육", None, "green"), ci("value1", "일 점 칠"), ul("detail", "지금처럼", "29% 아래"), ci("value2", "이 점 팔", None, "blue")])
    a("s4", "bars", "더 무서운 건 따로 있어요. 지난 두 번의 하락장에서, 첫 급락에 산 사람은 바닥까지 칠십오 퍼센트, 오십칠 퍼센트를 더 잃었어요. 하락장 하나에 급락이 열두 번, 다섯 번씩 왔거든요. 첫 급락은 끝이 아니라 시작이었던 거예요.",
      title="하락장의 '첫 급락'에 샀다면, 바닥까지", sub="고점 뒤 첫 -10% 급락일 종가 → 그 하락장 최저 종가", bars=[b("2017년 12월\n첫 급락", 75, "red", "-75%"), b("2022년 1월\n첫 급락", 57, "red", "-57%"), b("2026년 2월\n첫 급락", 31, "orange", "-31%")],
      result="첫 급락은 끝이 아니라 시작이었어요", result_color="red", detail="급락 횟수: 2018년 하락장 12번 · 2022년 5번 · 이번 3번(지금까지)", marks=[ci("value0", "칠십오"), ci("value1", "오십칠"), ul("detail", "열두 번", "12번")])
    a("st1", "stamp", "좋은 장에서라면 몰라도, 지금 같은 약한 장에선 아니었어요. 크게 빠졌으니 곧 반등한다... 실패입니다.", verdict="fail", strategy="크게 빠졌으니 곧 반등한다", reason="200일선 아래 급락: 30일 뒤 +1.7% vs 아무 날 +2.8% (급락 전체는 +5.9%)")
    a("c2", "chapter", "두 번째 말, 비트코인 하락장은 일 년이면 끝난다. 실제로 지난 두 번은 고점에서 딱 일 년쯤 뒤에 바닥이 나왔어요. 그럼 이번엔요?",
      chapter="2부 · 하락장의 길이", num="2부", title="하락장은 1년이면 끝난다?", sub="고점에서 최저점까지: 2018년 364일 · 2022년 378일", marks=[ul("sub", "일 년쯤", "364일"), ul("sub", "바닥이", "378일")])
    a("s5", "line", "고점을 백으로 놓고 겹쳐 봤어요. 이천십칠년 고점은 팔십사 퍼센트, 이천이십일년 고점은 칠십칠 퍼센트까지 빠졌고요. 이번엔 일 년째까지 훨씬 덜 빠졌어요. 그런데 일 년이 지난 뒤에, 오히려 더 무너졌어요.",
      title="고점에서 며칠이 지났을 때, 가격은?", sub="고점 가격 = 100 · 가로축 = 고점 뒤 날짜 수 · Coinbase 일봉", x=X, ticks=[20, 40, 60, 80, 100], ymin=0, ymax=112, xn=11,
      series=[{"label": "이번 (2025~)", "color": "red", "values": P25, "end": "최저 -66%", "w": 9}, {"label": "2021년 고점", "color": "blue", "values": P21, "end": "최저 -77%"}, {"label": "2017년 고점", "color": "orange", "values": P17, "end": "최저 -84%"}],
      marks=[{"i": 36, "text": "1년", "color": "ink"}, nt("여기서 또?", 1560, 440, "오히려", "red", -5, 80, 360)], result="1년이 지났는데, 더 내려갔어요", result_color="yellow")
    a("s6", "bars", "이번 최저점은 십이월 오일, 고점에서 사백이십오 일째였어요. 일 년 공식은 이미 깨진 거예요. 반대로 깊이는, 아직 셋 중에 가장 얕고요. 여기가 바닥인지 아닌지는, 데이터로 알 수 없어요.",
      title="고점에서 최저점까지 며칠?", sub="이번 하락장은 지금까지의 최저점 기준 (2026년 12월 29일까지)", bars=[b("2018년\n-84%", 364, "orange", "364일"), b("2022년\n-77%", 378, "blue", "378일"), b("이번\n-66%", 425, "red", "425일+")], baseline={"value": 365, "label": "1년"},
      result="기간은 이미 가장 길고, 깊이는 가장 얕아요", result_color="yellow", detail="고점을 되찾기까지: 2017년 고점은 1,080일 · 2021년 고점은 847일", marks=[ci("value2", "사백이십오"), ul("result", "가장 얕고", "가장 얕아요"), nt("바닥? 몰라요", 1710, 560, "바닥인지", "blue", 4, 80, 340)])
    a("st2", "stamp", "겨우 두 번으로 만든 공식이었어요. 하락장은 일 년이면 끝난다... 실패입니다.", verdict="fail", strategy="비트코인 하락장은 1년이면 끝난다", reason="364일 · 378일, 그런데 이번엔 425일째에 더 낮은 저점")
    a("c3", "chapter", "이제 주식이에요. 세 번째 말, 금리를 올리면 주식은 떨어진다. 미국 연준은 구월에 금리를 올리기 시작했고, 십이월에 또 올렸어요.",
      chapter="3부 · 금리 인상", num="3부", title="금리를 올리면 주식은 떨어진다?", sub="2026년 9월 인상 시작 → 12월 또 인상 · 지금 4.00~4.25%", marks=[ul("sub", "구월에", "9월 인상 시작", "red")])
    a("s7", "bars", "천구백구십사년부터, 한동안 안 올리던 금리를 다시 올리기 시작한 건 여섯 번. 일 년 뒤 에스앤피 오백은 다섯 번 올랐어요. 천구백구십칠년엔 삼십팔 퍼센트나요. 떨어진 건 이천이십이년, 한 번뿐이었어요.",
      title="금리 인상이 시작되고 1년 뒤, S&P500은?", sub="1년 넘게 인상이 없다가 처음 올린 달부터 1년 · 배당 포함 · 월평균 가격", bars=[b("1994년", 5.1, "green", "+5.1%"), b("1997년", 38.2, "green", "+38.2%"), b("1999년", 11.9, "green", "+11.9%"), b("2004년", 8.0, "green", "+8.0%"), b("2015년", 11.7, "green", "+11.7%"), b("2022년", 8.1, "red", "-8.1%")],
      result="6번 중 5번 올랐어요", result_color="green", detail="1954년부터 더 길게 세어도 21번 중 16번 상승 (빨간 막대는 손실)", marks=[ul("result", "다섯 번 올랐", "5번"), ci("value1", "삼십팔", None, "blue"), ci("value5", "이천이십이년")])
    a("s8", "bars", "물론 안심하긴 일러요. 인상이 시작된 뒤 일 년 수익은 구 점 팔 퍼센트로, 평소 십오 퍼센트보다 덜 올랐거든요. 그리고 천구백오십사년부터 스물한 번을, 물가로 나눠 봤더니 확 갈렸어요. 물가가 오 퍼센트보다 낮을 땐 열네 번 중 열세 번 올랐는데, 오 퍼센트를 넘을 땐 일곱 번 중 세 번뿐. 지금 물가는 삼 점 칠 퍼센트예요.",
      title="그럼 언제 떨어졌을까? 물가로 나눠 보면", sub="금리 인상 시작 21번(1954~) · 1년 뒤 S&P500이 올랐던 비율 · 그때의 소비자물가 기준", bars=[b("물가 5% 미만\n14번 중 13번", 92.9, "green", "93%"), b("물가 5% 이상\n7번 중 3번", 42.9, "red", "43%")],
      result="물가가 높을 때 시작한 인상이 위험했어요", result_color="red", detail="지금 물가 3.7%(11월) · 1994년 이후 인상기 1년 +9.8% vs 평소 +15.0%", marks=[ul("detail", "구 점 팔", "+9.8%"), ci("value0", "열세 번", None, "green"), ci("value1", "세 번뿐"), nt("지금은 3.7%", 1600, 480, "지금 물가", "blue", 4, 90)])
    a("st3", "stamp", "덜 오르긴 했지만, 대부분은 올랐어요. 금리를 올리면 주식은 떨어진다... 실패입니다.", verdict="fail", strategy="금리를 올리면 주식은 떨어진다", reason="1년 뒤 6번 중 5번 상승 · 단, 표본 6번뿐이고 평소보단 덜 오름")
    a("c4", "chapter", "마지막 말, 추세가 깨지면 일단 피해라. 에스앤피 오백이 지난 열 달 평균보다 아래로 내려가면, 현금으로 빠지는 규칙이에요. 한 달에 한 번만 확인하고요.",
      chapter="4부 · 10개월선", num="4부", title="추세가 깨지면 일단 피해라?", sub="10개월 평균 위 = 보유 · 아래 = 현금(단기국채) · 한 달에 한 번", marks=[ul("sub", "현금으로", "아래 = 현금", "red")])
    a("s9", "bars", "큰 폭락에선 확실히 힘을 썼어요. 닷컴 때 들고 있던 사람은 마이너스 사십 퍼센트, 규칙은 마이너스 사 퍼센트. 금융위기엔 마이너스 사십사 퍼센트, 규칙은 거의 본전. 하지만 한 달 만에 무너진 코로나 땐, 하나도 못 피했어요.",
      title="큰 폭락 때, 얼마나 잃었을까?", sub="S&P500 배당 포함 · 월평균 가격 기준 · 고점~저점 구간",
      bars=[b("닷컴\n보유", 39.9, "red", "-40%"), b("닷컴\n규칙", 4.1, "green", "-4%"), b("금융위기\n보유", 44.3, "red", "-44%"), b("금융위기\n규칙", 0.1, "green", "-0.1%"), b("코로나\n보유", 18.8, "red", "-19%"), b("코로나\n규칙", 18.8, "orange", "-19%")],
      result="천천히 오는 폭락은 피하고, 급락은 못 피해요", result_color="yellow", detail="2010년 이후 전체로는 규칙 연 +12.1% vs 보유 +13.8%로 뒤처짐", marks=[ci("value0", "마이너스 사십 퍼센트"), ci("value2", "사십사"), ci("value3", "거의 본전", None, "green"), ci("value5", "하나도")])
    a("st4", "stamp", "더 벌게 해 주진 않아도, 크게 무너지는 건 막아 줬어요. 추세가 깨지면 피해라... 통과입니다.", verdict="pass", strategy="10개월선이 깨지면 피한다", reason="1990년~ 최대 하락 -49% → -19% · 수익은 연 +10.8% vs +11.1%")
    a("s10", "bars", "그런데 반전이 있어요. 이 규칙을 금리 인상기에만 써 보면요. 이천이십이년엔 마이너스 팔 퍼센트를 거의 본전으로 막아 줬어요. 그런데 천구백구십사년, 천구백구십구년, 이천사년엔 전부, 그냥 들고 있느니만 못했어요. 겁먹고 빠졌다가, 상승을 놓친 거죠.",
      chapter="5부 · 가장 큰 반전", title="인상기에 이 규칙을 따랐다면?", sub="인상 시작 뒤 1년 수익 · 보유 vs 10개월선 규칙", bars=[b("2022년\n보유", 8.1, "red", "-8.1%"), b("2022년\n규칙", 0.5, "green", "-0.5%"), b("1994년\n보유", 5.1, "blue", "+5.1%"), b("1994년\n규칙", 0.4, "orange", "-0.4%"), b("2004년\n보유", 8.0, "blue", "+8.0%"), b("2004년\n규칙", 0.5, "orange", "+0.5%")],
      result="인상기 6번: 이긴 건 2번, 진 건 3번", result_color="red", detail="1999년도 규칙 +4.8% vs 보유 +11.9% · 2015년은 규칙이 조금 승 · 1997년은 무승부", marks=[ci("value1", "거의 본전", None, "green"), ci("value3", "천구백구십사년"), ci("value5", "이천사년"), ul("result", "놓친", "진 건 3번", "red")])
    a("s11", "bullets", "그럼 지금은 어디에 있을까요? 십이월 에스앤피 오백은, 열 달 평균보다 겨우 영 점 삼 퍼센트 위. 딱 경계선이에요. 반면 비트코인은 이백일 평균보다 이십구 퍼센트 아래, 이미 한참 전에 깨졌고요. 같은 공포 속에서도, 두 시장은 전혀 다른 자리에 서 있는 거예요.",
      title="지금, 두 시장이 서 있는 자리", items=[{"t": "S&P500: 10개월 평균보다 0.3% 위", "sub": "12월 평균 7,406 · 10개월 평균 7,386 · 딱 경계선", "color": "orange"}, {"t": "비트코인: 200일 평균보다 29% 아래", "sub": "12월 29일 48,029달러 · 고점 대비 -61%", "color": "red"}, {"t": "금리: 9월부터 0.5%p 인상, 4.00~4.25%", "sub": "연준 위원들의 12월 전망은 내년에도 추가 인상", "color": "blue"}],
      note="같은 공포, 다른 자리", marks=[ul("item0", "영 점 삼", "0.3% 위", "red"), ul("item1", "이십구", "29% 아래", "red"), ul("note", "전혀 다른", "다른 자리")])
    a("s14", "bullets", "참고로 표본이 정말 적어요. 하락장은 세 번, 천구백구십사년 이후 금리 인상은 여섯 번. 세금과 수수료는 뺐고, 이번에도 똑같을 거라는 보장은 없어요.",
      chapter="정리", title="참고: 이렇게 검증했어요", items=[{"t": "비트코인: Coinbase 공개 일봉", "sub": "2015년 7월 ~ 2026년 12월 29일 · 하락장은 큰 고점 3번 기준"}, {"t": "주식: Shiller S&P500 월평균 가격, 배당 포함", "sub": "금리·물가는 FRED · 하루하루의 하락은 월평균보다 더 컸어요", "color": "blue"}, {"t": "세금·수수료는 빼고 계산", "sub": "표본이 적을수록, 우연일 가능성도 커요", "color": "red"}],
      note="예측이 아니라, 지나간 데이터로 확인하는 검증입니다", marks=[ul("item0", "세 번", "비트코인"), ul("item2", "세금과", "세금·수수료", "red")])
    a("s15", "board", "정리할게요. 크게 빠졌으니 반등한다, 실패. 하락장은 일 년이면 끝난다, 실패. 금리를 올리면 주식은 떨어진다, 이것도 실패. 통과한 건, 추세가 깨지면 피하는 규칙 하나였어요. 지금 같은 장에서 데이터가 말하는 건 이거예요. 급락도, 금리 뉴스도, 그것만으로는 답이 아니었어요. 차이를 만든 건 물가와 추세였어요. 여러분은 지금 뭐가 가장 불안한가요? 댓글로 남겨 주시면 다음에 검증해 볼게요.",
      title="지금 같은 장, 4가지 말 판정표", rows=[{"rule": "크게 빠졌으니 곧 반등한다", "verdict": "fail", "note": "약한 장 급락: 30일 뒤 +1.7% < 아무 날 +2.8%"}, {"rule": "비트코인 하락장은 1년이면 끝", "verdict": "fail", "note": "이번엔 425일째에 더 낮은 저점"}, {"rule": "금리를 올리면 주식은 떨어진다", "verdict": "fail", "note": "1년 뒤 6번 중 5번 상승 · 예외는 2022년"}, {"rule": "10개월선이 깨지면 피한다", "verdict": "pass", "note": "최대 하락 -49% → -19% · 인상기엔 자주 손해"}],
      cta=[{"t": "뉴스보다, 물가와 추세", "color": "yellow"}, {"t": "지금 뭐가 가장 불안한가요? 댓글로 남겨 주세요", "color": "green"}],
      disclaimer=["투자 권유가 아닙니다. 과거 결과는 미래를 보장하지 않습니다.", "데이터: Coinbase BTC-USD 2015.7~2026.12.29 · Shiller S&P500 ~2026.12 · FRED 금리·물가 · 세금·수수료 미반영"], marks=[ul("row3", "추세가 깨지면", "10개월선", "red"), ul("cta0", "물가와 추세", "물가와 추세", "red"), ul("cta1", "댓글로", "댓글로")])
    return {"style": "note", "lang": "ko", "ep": "L3", "series": "지금 같은 장, 데이터로 보면", "scenes": S,
      "thumb": {"lines": [{"t": "비트코인 급락", "size": 170}, {"t": "금리 인상까지", "size": 170, "color": "yellow"}, {"t": "데이터는 뭐라고 할까?", "size": 108}], "chips": [["4가지 말", "blue"], ["전부 검증", "red"]]},
      "meta": {"title": "비트코인 급락에 금리 인상 공포까지, 지금 같은 장에서 데이터가 말하는 것",
               "tags": ["비트코인 급락", "비트코인", "금리 인상", "금리 인상 주식", "비트코인 하락장", "S&P500", "연준 금리", "10개월 이동평균", "데이터분석", "케빈의투자검증소"]}}

def en():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "A year after rate hikes began, stocks were up five times out of six. So what about Bitcoin after a crash? It just lost 27 percent in three days, and rates are going up. I tested four things people say in a market like this. Only one passed, and right now, it's sitting on a knife's edge.",
      chapter="Intro", y=300, lines=[{"t": "One year after rate hikes begin, stocks were", "size": 80}], big={"text": "up 5 times out of 6", "color": "yellow", "size": 175}, captions=["And Bitcoin after a crash? · What the data says about a market like this"],
      chips=[["Crash = bounce", "blue"], ["Bear = 1 year", "blue"], ["Hikes = crash", "blue"], ["Trend breaks: exit", "blue"]], chip_at=[1.3, 1.6, 1.9, 2.2], cap_at=0.3, marks=[ul("lines0", "rate hikes", "rate hikes", "red"), nt("only one passed", 1560, 985, "Only one", "blue")])
    a("c1", "chapter", "Number one: it fell so hard, it has to bounce. So let's buy Bitcoin at the close of every day it dropped more than 10 percent.",
      chapter="Part 1 · Buy the crash", num="Part 1", title="It fell so hard, it must bounce?", sub="Buy Bitcoin at the close of every -10% day", marks=[ul("sub", "10 percent", "-10% day", "red")])
    a("s2", "bars", "Since 2015, there were 42 days like that. The next day, it was up 62 percent of the time, better than 52 on any day. But after a week, it's 55 against 54. The same. And after a month, 65 against 57. A little better, right?",
      title="Bought the crash day: chance of being up?", sub="Bitcoin 2015 - Dec 29, 2026 · 42 crash days (40 with a full month) vs any day",
      bars=[b("1 day\ncrash day", 61.9, "red", "62%"), b("1 day\nany day", 52.2, "blue", "52%"), b("7 days\ncrash day", 54.8, "red", "55%"), b("7 days\nany day", 54.0, "blue", "54%"), b("30 days\ncrash day", 65.0, "red", "65%"), b("30 days\nany day", 57.0, "blue", "57%")],
      result="Slightly better, but no sure bounce", result_color="yellow", detail="Crashes come in clusters: only 26 separate episodes", marks=[ci("value0", "62 percent"), ci("value2", "55 against"), ci("value4", "65 against")])
    a("s3", "bars", "But it depends on when the crash comes. Above the 200-day average, the typical gain a month later was 6.6 percent. Below it, in a market that's already weak, like now, just 1.7 percent. That's worse than the 2.8 percent you got on any random day.",
      title="What if the market was already weak?", sub="Median return 30 days later · crash day = down 10% or more", bars=[b("Above 200-day\n22 crashes", 6.6, "green", "+6.6%"), b("Below 200-day\n15 crashes", 1.7, "red", "+1.7%"), b("Any day\n4,151 days", 2.8, "blue", "+2.8%")],
      result="In a weak market, worse than any random day", result_color="red", detail="Now: 29% below the 200-day average (December 29)", marks=[ci("value0", "6.6", None, "green"), ul("detail", "like now", "29% below"), ci("value1", "1.7"), ci("value2", "2.8", None, "blue")])
    a("s4", "bars", "And here's the scary part. In the last two bear markets, if you bought the first crash, you lost another 75 percent, and another 57 percent, before the bottom. One bear market had 12 of these crash days. The other had 5. The first crash wasn't the end. It was the start.",
      title="Bought the first crash? Loss to the bottom", sub="First -10% day after the peak → lowest close of that bear market", bars=[b("Dec 2017\nfirst crash", 75, "red", "-75%"), b("Jan 2022\nfirst crash", 57, "red", "-57%"), b("Feb 2026\nfirst crash", 31, "orange", "-31%")],
      result="The first crash was the start, not the end", result_color="red", detail="Crash days: 12 in the 2018 bear market · 5 in 2022 · 3 this time so far", marks=[ci("value0", "75 percent"), ci("value1", "57 percent"), ul("detail", "had 12", "12 in the 2018")])
    a("st1", "stamp", "In a strong market, maybe. In a weak one like this, no. It fell so hard, it must bounce? Failed.", verdict="fail", strategy="It fell so hard, it must bounce", reason="Crashes below the 200-day: +1.7% in 30 days vs +2.8% any day (all crashes: +5.9%)")
    a("c2", "chapter", "Number two: Bitcoin bear markets last one year. And the last two really did hit bottom about a year after the peak. So what about this one?",
      chapter="Part 2 · How long it lasts", num="Part 2", title="Bear markets last one year?", sub="Peak to bottom: 364 days in 2018 · 378 days in 2022", marks=[ul("sub", "last two", "364 days"), ul("sub", "about a year", "378 days")])
    a("s5", "line", "I set each peak to 100 and laid them on top of each other. The 2017 peak fell 84 percent. The 2021 peak fell 77. This time, it held up much better for the first year. And then, after the year was over, it broke down again.",
      title="Days since the peak: where was the price?", sub="Peak price = 100 · horizontal axis = days since the peak · Coinbase daily prices", x=X, ticks=[20, 40, 60, 80, 100], ymin=0, ymax=112, xn=11,
      series=[{"label": "Now (2025 peak)", "color": "red", "values": P25, "end": "low -66%", "w": 9}, {"label": "2021 peak", "color": "blue", "values": P21, "end": "low -77%"}, {"label": "2017 peak", "color": "orange", "values": P17, "end": "low -84%"}],
      marks=[{"i": 36, "text": "1 year", "color": "ink"}, nt("again?!", 1540, 440, "broke down", "red", -5, 90, 360)], result="The year was up, and it fell further", result_color="yellow")
    a("s6", "bars", "This time, the lowest point so far came on December 5th, 425 days after the peak. So the one-year rule is already broken. On the other hand, this is still the shallowest of the three. Is that the bottom? The data can't tell you.",
      title="How many days from peak to low?", sub="This one uses the lowest close so far (through December 29, 2026)", bars=[b("2018\n-84%", 364, "orange", "364"), b("2022\n-77%", 378, "blue", "378"), b("Now\n-66%", 425, "red", "425+")], baseline={"value": 365, "label": "1 year"},
      result="Already the longest, still the shallowest", result_color="yellow", detail="Back to the old peak: 1,080 days after 2017 · 847 days after 2021", marks=[ci("value2", "425 days"), ul("result", "shallowest", "shallowest"), nt("bottom? no idea", 1710, 560, "the bottom", "blue", 4, 72, 340)])
    a("st2", "stamp", "It was a rule built on just two examples. Bear markets last one year? Failed.", verdict="fail", strategy="Bitcoin bear markets last one year", reason="364 days, 378 days, and now a lower low on day 425")
    a("c3", "chapter", "Now, stocks. Number three: when rates go up, stocks go down. The Fed started raising rates in September, and raised them again in December.",
      chapter="Part 3 · Rate hikes", num="Part 3", title="Rates go up, stocks go down?", sub="Hikes began September 2026 → again in December · now 4.00-4.25%", marks=[ul("sub", "in September", "September 2026", "red")])
    a("s7", "bars", "Since 1994, the Fed started a new round of hikes six times. A year later, the S&P 500 was up five of those times. After 1997, by 38 percent. The only loss was 2022.",
      title="S&P 500, one year after hikes began", sub="First hike after more than a year without one · with dividends · monthly average prices", bars=[b("1994", 5.1, "green", "+5.1%"), b("1997", 38.2, "green", "+38.2%"), b("1999", 11.9, "green", "+11.9%"), b("2004", 8.0, "green", "+8.0%"), b("2015", 11.7, "green", "+11.7%"), b("2022", 8.1, "red", "-8.1%")],
      result="Up 5 times out of 6", result_color="green", detail="Counting back to 1954: up 16 times out of 21 (the red bar is a loss)", marks=[ul("result", "five of those", "5 times"), ci("value1", "38 percent", None, "blue"), ci("value5", "2022")])
    a("s8", "bars", "But don't relax yet. After hikes began, stocks typically gained 9.8 percent in a year, less than the usual 15. And when I split all 21 rounds since 1954 by inflation, the gap was huge. With inflation under 5 percent, stocks were up 13 times out of 14. Above 5 percent? Only 3 out of 7. Right now, inflation is 3.7 percent.",
      title="So when did it go wrong? Split by inflation", sub="21 starts of rate hikes since 1954 · how often the S&P 500 was up a year later", bars=[b("Below 5%\n13 of 14 times", 92.9, "green", "93%"), b("5% or higher\n3 of 7 times", 42.9, "red", "43%")],
      result="Hikes that began with high inflation were the danger", result_color="red", detail="Inflation now: 3.7% (Nov) · since 1994, +9.8% in the year after hikes vs a usual +15.0%", marks=[ul("detail", "9.8", "+9.8%"), ci("value0", "13 times", None, "green"), ci("value1", "Only 3"), nt("now: 3.7%", 1600, 480, "Right now", "blue", 4, 90)])
    a("st3", "stamp", "They gained less than usual, but most of the time they still went up. Rates go up, stocks go down? Failed.", verdict="fail", strategy="Rates go up, stocks go down", reason="Up 5 of 6 times a year later · but only 6 samples, and weaker than usual")
    a("c4", "chapter", "Last one: when the trend breaks, get out of the way. If the S&P 500 falls below its average of the last ten months, you move to cash. You check once a month.",
      chapter="Part 4 · 10-month average", num="Part 4", title="When the trend breaks, step aside?", sub="Above the 10-month average = hold · below = cash (T-bills) · checked monthly", marks=[ul("sub", "move to cash", "below = cash", "red")])
    a("s9", "bars", "In the big crashes, this one really worked. In the dot-com crash, holders lost 40 percent. The rule lost 4. In the financial crisis, holders lost 44, and the rule was basically flat. But covid crashed in a single month, and the rule dodged none of it.",
      title="How much did you lose in big crashes?", sub="S&P 500 with dividends · monthly average prices · peak to bottom",
      bars=[b("Dot-com\nhold", 39.9, "red", "-40%"), b("Dot-com\nrule", 4.1, "green", "-4%"), b("2008 crisis\nhold", 44.3, "red", "-44%"), b("2008 crisis\nrule", 0.1, "green", "-0.1%"), b("Covid\nhold", 18.8, "red", "-19%"), b("Covid\nrule", 18.8, "orange", "-19%")],
      result="It dodges slow crashes, not sudden ones", result_color="yellow", detail="Overall since 2010, the rule lagged: +12.1% a year vs +13.8% for holding", marks=[ci("value0", "40 percent"), ci("value2", "lost 44"), ci("value3", "basically flat", None, "green"), ci("value5", "dodged none")])
    a("st4", "stamp", "It won't make you richer, but it kept you out of the worst crashes. When the trend breaks, step aside? Passed.", verdict="pass", strategy="Step aside below the 10-month average", reason="Since 1990: worst drop -49% → -19% · +10.8% vs +11.1% a year")
    a("s10", "bars", "But here's the twist. Look at that rule only when rates were rising. In 2022, it turned an 8 percent loss into almost nothing. But in 1994, in 1999, and in 2004, it did worse than just holding. It got scared, stepped out, and missed the gains.",
      chapter="Part 5 · The biggest twist", title="The same rule, during rate hikes", sub="Return in the year after hikes began · just holding vs the 10-month rule", bars=[b("2022\nhold", 8.1, "red", "-8.1%"), b("2022\nrule", 0.5, "green", "-0.5%"), b("1994\nhold", 5.1, "blue", "+5.1%"), b("1994\nrule", 0.4, "orange", "-0.4%"), b("2004\nhold", 8.0, "blue", "+8.0%"), b("2004\nrule", 0.5, "orange", "+0.5%")],
      result="6 rounds of hikes: 2 wins, 3 losses", result_color="red", detail="1999: rule +4.8% vs hold +11.9% · 2015: small win for the rule · 1997: a tie", marks=[ci("value1", "almost nothing", None, "green"), ci("value3", "in 1994"), ci("value5", "in 2004"), ul("result", "missed the gains", "3 losses", "red")])
    a("s11", "bullets", "So where are we now? In December, the S&P 500 was just 0.3 percent above its ten-month average. Right on the line. Bitcoin is 29 percent below its 200-day average. That line broke a while ago. Same fear in the news, but these two markets are standing in very different places.",
      title="Where the two markets stand now", items=[{"t": "S&P 500: 0.3% above its 10-month average", "sub": "December average 7,406 · 10-month average 7,386 · right on the line", "color": "orange"}, {"t": "Bitcoin: 29% below its 200-day average", "sub": "$48,029 on December 29 · 61% below the peak", "color": "red"}, {"t": "Rates: up 0.5 points since September, 4.00-4.25%", "sub": "Fed officials' December projections point to more hikes in 2027", "color": "blue"}],
      note="same fear, different places", marks=[ul("item0", "0.3 percent", "0.3% above", "red"), ul("item1", "29 percent", "29% below", "red"), ul("note", "very different", "different places")])
    a("s14", "bullets", "One warning: the samples are tiny. Three Bitcoin bear markets. Six rounds of rate hikes since 1994. Taxes and fees are left out, and nothing says it has to repeat.",
      chapter="Wrap-up", title="How I tested this", items=[{"t": "Bitcoin: Coinbase public daily prices", "sub": "July 2015 to December 29, 2026 · bear markets counted from 3 major peaks"}, {"t": "Stocks: Shiller S&P 500 monthly averages, with dividends", "sub": "Rates and inflation from FRED · day-to-day drops were bigger", "color": "blue"}, {"t": "Taxes and fees are left out", "sub": "The smaller the sample, the more it could just be luck", "color": "red"}],
      note="not a prediction, just a check on the past", marks=[ul("item0", "Three Bitcoin", "Bitcoin"), ul("item2", "Taxes and fees", "Taxes and fees", "red")])
    a("s15", "board", "So. It fell so hard, it must bounce: failed. Bear markets last one year: failed. Rates go up, stocks go down: also failed. The one that passed was stepping aside when the trend breaks. And here's what the data says about a market like this. A crash alone wasn't the answer. Neither was a rate hike. What made the difference was inflation, and the trend. What worries you most right now? Tell me in the comments, and I'll test it next.",
      title="A market like this: the scorecard", rows=[{"rule": "It fell so hard, it must bounce", "verdict": "fail", "note": "In a weak market: +1.7% in 30 days < any day +2.8%"}, {"rule": "Bitcoin bear markets last one year", "verdict": "fail", "note": "This time, a lower low on day 425"}, {"rule": "Rates go up, stocks go down", "verdict": "fail", "note": "Up 5 of 6 times a year later · the exception: 2022"}, {"rule": "Step aside below the 10-month", "verdict": "pass", "note": "Worst drop -49% → -19% · often costly in hikes"}],
      cta=[{"t": "Not the headlines. Inflation and the trend.", "color": "yellow"}, {"t": "What worries you most? Tell me below", "color": "green"}],
      disclaimer=["Not investment advice. Past results do not guarantee future returns.", "Data: Coinbase BTC-USD Jul 2015 - Dec 29, 2026 · Shiller S&P 500 through Dec 2026 · FRED rates and inflation · no taxes or fees"], marks=[ul("row3", "stepping aside", "10-month", "red"), ul("cta0", "inflation, and the trend", "Inflation and the trend", "red"), ul("cta1", "Tell me", "Tell me below")])
    return {"style": "note", "lang": "en", "ep": "L3", "series": "A market like this", "scenes": S,
      "thumb": {"lines": [{"t": "Bitcoin crash", "size": 175}, {"t": "+ rate hikes", "size": 190, "color": "yellow"}, {"t": "What does the data say?", "size": 88}], "chips": [["4 beliefs", "blue"], ["all tested", "red"]]},
      "meta": {"title": "Bitcoin crash and rate hikes: what the data says about a market like this",
               "tags": ["bitcoin crash", "bitcoin", "rate hikes", "fed rate hike stocks", "bitcoin bear market", "S&P 500", "federal reserve", "10 month moving average", "backtest", "Kevin's Data Lab"]}}

for s in (ko(), en()):
    for sc in s["scenes"]:
        for m in sc.get("marks", []):
            assert m.get("at_word", "") in sc["vo"], (s["lang"], sc["id"], m.get("at_word"))
    json.dump(s, open(os.path.join(D, s["lang"] + ".json"), "w"), ensure_ascii=False, indent=1)
    print(s["lang"], len(s["scenes"]), "장면", sum(len(x["vo"]) for x in s["scenes"]), "글자")
