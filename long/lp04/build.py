"""LP04 spec 생성: python3 long/lp04/build.py -> ko.json, en.json (숫자는 data.md / calc_out.txt).
다시 만들면 engine/sync_marks.py도 다시 돌린다(목소리 단어 시각)."""
import json, os, csv
D = os.path.dirname(os.path.abspath(__file__))
G = list(csv.reader(open(os.path.join(D, "sp_dd.csv"))))[1:]
X = [g[0][:4] for g in G]; HD, RL = ([float(g[k]) for g in G] for k in (1, 2)); IX = {g[0]: i for i, g in enumerate(G)}
def b(label, v, color, disp): return {"label": label, "value": abs(v), "color": color, "display": disp, "prefix": disp[0] if disp[0] in "+-" else "", "suffix": "".join(ch for ch in disp if ch not in "+-.0123456789"), "decimals": len(disp.split(".")[1].rstrip("%x배")) if "." in disp else 0}
def ci(tg, w, word=None, color=None):
    if word: return {"type": "underline", "target": tg, "at_word": w, "word": word, "color": color or "red"}
    return {"type": "circle", "target": tg, "at_word": w, **({"color": color} if color else {})}
def ul(tg, w, word=None, color="blue"): return {"type": "underline", "target": tg, "at_word": w, "color": color, **({"word": word} if word else {})}
def nt(t, x, y, w, color="red", rot=-4, size=80, maxw=480): return {"type": "note", "t": t, "x": x, "y": y, "at_word": w, "color": color, "rot": rot, "size": size, "maxw": maxw}
EV = [("2002-09", "2002"), ("2009-03", "2009"), ("2020-03", "2020")]

def ko():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "팔라는 경보 스물두 번 중, 열일곱 번이 틀렸어요. 그런데 이 규칙이, 데이터 검증을 통과했습니다. 많이들 믿는 투자 상식 열세 개를 확인했는데, 살아남은 건 딱 세 개였어요. 왜 살아남았는지, 그 대가는 뭔지 보여 드릴게요. 그리고 마지막에 셋을 한 번 더 시험했더니, 순위가 확 갈렸어요.",
      chapter="인트로", y=300, lines=[{"t": "'팔아라' 경보 22번 중", "size": 96}], big={"text": "17번이 틀렸다", "color": "yellow", "size": 200},
      captions=["그런데 이 규칙은 검증을 통과했습니다. 왜?"], chips=[["13개 검증", "blue"], ["10개 탈락", "red"], ["3개 생존", "blue"]], chip_at=[1.3, 1.6, 1.9], cap_at=0.3,
      marks=[ul("caption0", "통과했습니다", "통과했습니다", "red"), nt("순위가 갈렸다", 1600, 985, "순위가", "blue")])
    a("s2", "bullets", "산타 랠리, 오월에 팔기, 공포에 사기, 레버리지 세 배. 이런 말 열 개는 전부 탈락했어요. 남은 건 셋. 에스앤피 오백 십 개월선, 비트코인 이백일선, 그리고 반감기예요. 다 실패면 뭘 보라는 거냐. 오늘은 이 질문에 답해 볼게요.",
      title="지금까지 검증한 말 13개, 살아남은 3개", items=[{"t": "S&P500 10개월선: 깨지면 피한다", "sub": "한 달에 한 번 확인", "color": "blue"}, {"t": "비트코인 200일선: 아래면 현금", "sub": "일주일에 한 번 확인", "color": "blue"}, {"t": "비트코인 반감기: 1년 뒤엔 오른다", "sub": "4년에 한 번쯤 오는 이벤트", "color": "blue"}],
      note="나머지 10개는 탈락", marks=[ul("note", "전부 탈락", "10개", "red"), ul("item0", "십 개월선", "10개월선", "red"), ul("item1", "이백일선", "200일선", "red"), ul("item2", "반감기예요", "반감기", "red")])
    a("c1", "chapter", "첫 번째 생존자, 에스앤피 오백 십 개월선. 지수가 최근 열 달 평균보다 내려가면 팔고, 다시 올라오면 사요. 한 달에 한 번만 확인하고요.",
      chapter="1부 · S&P500 10개월선", num="생존자 1", title="S&P500 10개월선", sub="10개월 평균 위 = 보유 · 아래 = 현금(단기국채) · 한 달에 한 번", marks=[ul("sub", "팔고", "아래 = 현금", "red")])
    a("s3", "bars", "천구백구십년부터 팔라는 경보가 스물두 번 울렸어요. 그중 열일곱 번은 헛경보. 이천이십년 코로나 땐, 팔고 나니까 오히려 십팔 퍼센트가 올랐어요. 그런데 맞은 다섯 번 안에, 닷컴 붕괴와 금융위기가 들어 있었어요. 금융위기 때 피한 하락은, 삼십사 퍼센트였고요.",
      title="팔고 나서, 시장은 어떻게 됐을까?", sub="경보 뒤 다시 살 때까지 S&P500 수익 · 배당 포함 · 크게 움직인 6번", bars=[b("1990년\n헛경보", 11.7, "orange", "+12%"), b("2011년\n헛경보", 11.0, "orange", "+11%"), b("2020년\n헛경보", 18.0, "orange", "+18%"), b("2000년\n닷컴", 15.0, "green", "-15%"), b("2002년\n닷컴", 19.0, "green", "-19%"), b("2007년\n금융위기", 34.0, "green", "-34%")],
      result="자주 틀리고, 큰 폭락은 피했어요", result_color="yellow", detail="주황 = 팔아서 놓친 상승 · 초록 = 팔아서 피한 하락 · 22번 중 현금이 나았던 건 5번", marks=[ul("detail", "열일곱 번", "22번 중"), ci("value2", "십팔 퍼센트"), ci("value5", "삼십사", None, "green")])
    a("s4", "line", "고점에서 얼마나 빠졌는지 그려 보면 이래요. 빨간 선, 그냥 들고 있던 사람은 금융위기 때 거의 반 토막이 났어요. 파란 선, 규칙은 삼십칠 년 동안 가장 크게 빠진 게 십구 퍼센트. 작게 여러 번 틀리고, 크게 한 번 맞는 규칙인 거죠.",
      title="고점에서 얼마나 빠졌나", sub="직전 고점 = 100 · S&P500 배당 포함 · 월평균 가격 · 1990~2026년", x=X, ticks=[50, 60, 70, 80, 90, 100], ymin=45, ymax=104, xstep=60,
      series=[{"label": "그냥 보유", "color": "red", "values": HD, "end": "최대 -49%", "w": 6}, {"label": "10개월선 규칙", "color": "blue", "values": RL, "end": "최대 -19%", "w": 6}],
      marks=[nt("거의 반 토막", 1130, 800, "반 토막", "red", -4, 76, 400), nt("규칙은 여기까지", 1400, 620, "십구 퍼센트", "blue", 3, 72, 400)], result="작게 여러 번 틀리고, 크게 한 번 맞아요", result_color="yellow")
    a("s5", "bars", "물론 공짜는 아니에요. 서른일곱 해 중에 이긴 해는 여덟 번, 진 해는 스무 번이에요. 큰 폭락이 드물었던 이천십년 뒤로는, 일 년에 십삼 점 팔 퍼센트 대 십이 점 일 퍼센트로 뒤처졌고요. 폭락이 없으면, 보험료만 내는 셈이에요.",
      title="이 규칙의 대가", sub="연평균 수익 · 보유 vs 10개월선 규칙 · 세금·수수료 제외", bars=[b("1990년~\n보유", 10.8, "blue", "+10.8%"), b("1990년~\n규칙", 11.1, "orange", "+11.1%"), b("2010년~\n보유", 13.8, "blue", "+13.8%"), b("2010년~\n규칙", 12.1, "orange", "+12.1%")],
      result="37년 중 이긴 해 8번, 진 해 20번", result_color="red", detail="나머지 9년은 무승부(1년 내내 보유) · 폭락이 없으면 뒤처짐", marks=[ul("result", "여덟 번", "8번"), ci("value2", "십삼 점 팔", None, "blue"), ci("value3", "십이 점 일"), nt("보험료!", 1770, 560, "보험료만", "red", 5, 90, 260)])
    a("st1", "stamp", "더 벌게 해 주는 규칙이 아니라, 크게 무너지는 걸 막는 규칙이에요. 십 개월선... 통과입니다.", verdict="pass", strategy="S&P500 10개월선이 깨지면 피한다", reason="1990년~ 최대 하락 -49% → -19% · 수익은 연 +10.8% vs +11.1%로 비슷")
    a("c2", "chapter", "두 번째 생존자, 비트코인 이백일선. 가격이 이백일 평균보다 위면 들고 있고, 아래면 현금으로 빠져요. 그런데 이 규칙, 성적표가 좀 이상해요.",
      chapter="2부 · 비트코인 200일선", num="생존자 2", title="비트코인 200일선", sub="200일 평균 위 = 보유 · 아래 = 현금 · 매주 월요일 확인", marks=[ul("sub", "현금으로", "아래 = 현금", "red")])
    a("s6", "bars", "이천십팔년부터 아홉 해 동안, 규칙이 이긴 해는 딱 세 번이에요. 이천십팔년, 이천이십이년, 그리고 작년. 전부 폭락한 해였어요. 이천이십이년엔 보유가 육십사 퍼센트를 잃는 동안, 규칙은 거의 본전이었고요.",
      title="규칙이 이긴 해는 딱 3번", sub="비트코인 한 해 수익 · 보유 vs 200일선 규칙 · Coinbase 시세", bars=[b("2018년\n보유", 73.4, "red", "-73%"), b("2018년\n규칙", 51.8, "orange", "-52%"), b("2022년\n보유", 64.2, "red", "-64%"), b("2022년\n규칙", 0.5, "green", "+0.5%"), b("2026년\n보유", 43.6, "red", "-44%"), b("2026년\n규칙", 17.9, "orange", "-18%")],
      result="이긴 해 3번, 전부 폭락한 해", result_color="yellow", detail="2018~2026년 아홉 해 가운데", marks=[ul("result", "딱 세 번", "3번", "red"), ci("value2", "육십사"), ci("value3", "거의 본전", None, "green")])
    a("s7", "bars", "나머지 여섯 해는 전부 졌어요. 이천이십년엔 보유가 삼백오 퍼센트 오를 때, 규칙은 백칠십구 퍼센트. 이천이십삼년도 백오십육 대 팔십삼. 오르는 장에선 늦게 들어가니까, 절반 가까이 놓친 거예요.",
      title="나머지 6년은 전부 졌어요", sub="비트코인 한 해 수익 · 보유 vs 200일선 규칙 · 크게 오른 세 해", bars=[b("2019년\n보유", 94.1, "blue", "+94%"), b("2019년\n규칙", 48.5, "orange", "+49%"), b("2020년\n보유", 304.6, "blue", "+305%"), b("2020년\n규칙", 179.0, "orange", "+179%"), b("2023년\n보유", 155.8, "blue", "+156%"), b("2023년\n규칙", 82.8, "orange", "+83%")],
      result="오르는 해엔 늘 뒤처졌어요", result_color="red", detail="2021 · 2024 · 2025년도 패배", marks=[ul("title", "전부 졌어요", "전부", "red"), ci("value2", "삼백오", None, "blue"), ci("value3", "백칠십구"), ci("value5", "팔십삼")])
    a("s8", "bars", "더 놀라운 건 이거예요. 열여섯 번 들어가서, 열 번을 잃었어요. 그런데도 돈은 사 점 팔 배, 보유는 삼 점 육 배. 비결은 이천이십년 오월에 들어간, 단 한 번이었어요. 그 한 번을 빼면 일 점 일 배. 그때 한 번만 건너뛰었어도, 거의 본전이었다는 뜻이에요.",
      title="16번 들어가서, 10번 잃었는데", sub="2018년 1월 ~ 2026년 12월 · 처음 돈이 몇 배가 됐나", bars=[b("그냥 보유", 3.56, "blue", "3.6배"), b("200일선 규칙", 4.77, "green", "4.8배"), b("규칙에서\n그 한 번을 빼면", 1.09, "red", "1.1배")],
      result="9년 성적을 만든 건, 단 한 번의 거래", result_color="yellow", detail="2020년 5월 → 2021년 5월 +338% · 수수료 0.25%를 넣으면 규칙은 4.4배", marks=[ul("title", "열 번을", "10번", "red"), ci("value1", "사 점 팔", None, "green"), ul("detail", "이천이십년 오월", "2020년 5월"), ci("value2", "일 점 일")])
    a("st2", "stamp", "지키기 어렵고 자주 틀리지만, 폭락장 브레이크는 됐어요. 비트코인 이백일선... 통과입니다.", verdict="pass", strategy="비트코인이 200일선 아래면 현금", reason="2018년~ 최대 하락 -81% → -64% · 그래도 절반 넘게 빠질 수 있음")
    a("c3", "chapter", "마지막 생존자, 반감기. 새로 나오는 비트코인이 절반으로 줄어든 날부터, 일 년 뒤엔 올라 있다는 말이에요.",
      chapter="3부 · 반감기", num="생존자 3", title="반감기 1년 뒤엔 오른다", sub="2016년 7월 · 2020년 5월 · 2024년 4월", marks=[ul("sub", "줄어든 날", "2016년 7월", "red")])
    a("s9", "bars", "이천십육년 삼 점 팔 배, 이천이십년 육 점 육 배, 이천이십사년 일 점 삼 배. 세 번 다 올랐어요. 그런데 마지막엔 오른 폭이 확 줄었죠. 그리고 무엇보다, 겨우 세 번이에요.",
      title="반감기에 사서 1년 뒤", sub="반감기 날 종가 대비 · Coinbase 시세 · 2012년은 데이터가 없어 제외", bars=[b("2016년", 3.82, "green", "3.8배"), b("2020년", 6.62, "green", "6.6배"), b("2024년", 1.31, "orange", "1.3배")],
      result="3번 다 올랐지만, 겨우 3번", result_color="yellow", detail="아무 날에 사서 1년 뒤는 중앙값 1.7배 → 2024년은 그보다 낮았음", marks=[ci("value0", "삼 점 팔", None, "green"), ci("value1", "육 점 육", None, "green"), ci("value2", "일 점 삼"), ul("result", "겨우 세 번", "겨우 3번", "red")])
    a("s10", "dots", "그래서 확인해 봤어요. 반감기와 똑같은 간격으로, 아무 날이나 세 번을 고른 거예요. 구백칠십육 가지를 해 봤더니, 오십삼 퍼센트는 세 번 다 올랐어요. 반감기가 아니어도요.",
      title="반감기 말고, 아무 날 3번을 골랐다면?", sub="반감기와 같은 약 4년 간격 · 976가지", red=47, result="53%는 3번 다 올랐어요", result_color="green", detail="초록 = 세 번 모두 1년 뒤 상승 · 빨강 = 한 번이라도 하락",
      marks=[ul("sub", "구백칠십육", "976가지"), ul("result", "오십삼", "53%", "red")])
    a("st3", "stamp", "말 그대로만 보면 맞아요. 하지만 가장 약한 통과예요. 반감기 일 년 뒤엔 오른다... 통과입니다.", verdict="pass", strategy="반감기 1년 뒤엔 오른다", reason="3번 모두 상승(3.8 · 6.6 · 1.3배) · 단, 표본이 3번뿐이고 점점 줄어듦")
    a("c4", "chapter", "그런데 가장 중요한 시험이 남았어요. 혹시 앞의 두 규칙도, 그냥 운이 좋았던 건 아닐까요? 사고판 순서는 그대로 두고, 날짜만 통째로 밀어서 다시 돌려 봤어요.",
      chapter="4부 · 운 검사", num="마지막 시험", title="혹시, 그냥 운이었을까?", sub="사고판 순서는 그대로, 날짜만 밀어서 전부 다시 계산", marks=[ul("sub", "통째로", "날짜만 밀어서", "red")])
    a("s11", "bars", "에스앤피 십 개월선은 천 번 넘게 밀어 봐도, 진짜보다 더 번 경우가 일 퍼센트도 안 됐어요. 운으로는 거의 안 나오는 결과예요. 그런데 비트코인 이백일선은 십육 퍼센트. 날짜를 아무렇게나 바꿔도, 여섯 번에 한 번은 더 벌었다는 거죠. 반감기는 오십삼 퍼센트였고요. 똑같이 통과인데, 믿을 수 있는 정도가 전혀 달랐어요.",
      title="우연으로도 이만큼 나올 확률은?", sub="낮을수록 좋음 · 날짜만 바꿔도 진짜만큼(또는 그 이상) 나온 비율", bars=[b("S&P 10개월선\n1927년~", 0.8, "green", "0.8%"), b("비트코인 200일선\n2018년~", 16.4, "orange", "16%"), b("반감기\n3번", 53, "red", "53%")],
      result="같은 통과인데, 믿을 만한 정도가 달라요", result_color="yellow", detail="밀어 본 횟수: 1,199번 · 3,286번 / 반감기는 아무 날 3번 고르기 976가지", marks=[ci("value0", "일 퍼센트도", None, "green"), ci("value1", "십육"), ci("value2", "오십삼"), nt("동전 던지기 수준", 1690, 480, "전혀 달랐어요", "red", 4, 70, 400)])
    a("s12", "bullets", "그럼 탈락한 열 개는 쓸모없을까요? 뒤집어 보면 힌트가 있어요. 나눠 사기보다 한 번에 산 쪽이, 열 번 중 일곱 번 더 벌었고요. 오월에 팔기보다 계속 들고 있는 쪽이 나았고, 금리 인상이 시작돼도 주식은 여섯 번 중 다섯 번 올랐어요. 때를 맞히려던 말은 지고, 그냥 오래 들고 있던 쪽이, 데이터상 더 나았던 거예요.",
      chapter="5부 · 탈락한 말 뒤집기", title="탈락한 말을 뒤집으면, 더 나았던 쪽", items=[{"t": "나눠 사기 < 한 번에: 69%가 더 벌었음", "sub": "미국 주식 1926~2026년 · 시작 달 1,193번 · 대신 최악의 1년은 -66%", "color": "blue"}, {"t": "5월에 팔기 < 계속 보유: 연 8.6% vs 10.3%", "sub": "미국 주식 1927~2026년 · 대신 최대 하락은 -84%까지 겪음", "color": "blue"}, {"t": "금리 인상 = 하락? 1년 뒤 6번 중 5번 상승", "sub": "S&P500, 1994년 이후 인상 시작 6번", "color": "blue"}],
      note="때를 맞히려던 말은 전부 졌다", marks=[ul("item0", "일곱 번", "69%", "red"), ul("item1", "계속 들고", "계속 보유", "red"), ul("item2", "다섯 번", "6번 중 5번", "red")])
    a("s13", "bullets", "그럼 이 규칙들은 지금 뭐라고 할까요? 에스앤피 오백은 열 달 평균보다 겨우 영 점 삼 퍼센트 위. 규칙상 보유지만, 딱 경계선이에요. 비트코인은 이백일 평균보다 이십팔 퍼센트 아래라, 규칙상 현금이고요. 반감기 뒤 일 년은, 재작년 봄에 이미 끝났어요.",
      chapter="지금 상태", title="규칙상, 지금은?", items=[{"t": "S&P500 10개월선: 0.3% 위 → 규칙상 보유", "sub": "12월 평균 7,406 · 10개월 평균 7,386 · 경계선", "color": "green"}, {"t": "비트코인 200일선: 28% 아래 → 규칙상 현금", "sub": "12월 31일 49,316달러 · 200일 평균 68,016달러", "color": "red"}, {"t": "반감기: 2024년 4월 + 1년 → 이미 끝남", "sub": "2025년 4월까지 1.3배", "color": "blue"}],
      note="규칙의 상태일 뿐, 예측이 아니에요", marks=[ul("item0", "영 점 삼", "0.3% 위", "red"), ul("item1", "이십팔", "28% 아래", "red"), ul("item2", "이미 끝났어요", "이미 끝남", "red")])
    a("s14", "bullets", "참고로, 세금과 수수료는 뺐어요. 자주 사고파는 규칙일수록 실제 성적은 더 낮아져요. 그리고 비트코인은 겨우 아홉 해 기록이라, 앞으로도 통한다는 보장은 없어요.",
      chapter="정리", title="참고: 이렇게 검증했어요", items=[{"t": "세금·수수료는 빼고 계산", "sub": "200일선은 아홉 해 동안 31번 사고팔았음", "color": "red"}, {"t": "비트코인: Coinbase 공개 일봉", "sub": "2015년 7월 ~ 2026년 12월 31일 · 현금일 때 이자는 0으로 계산"}, {"t": "주식: Shiller S&P500 월평균 가격, 배당 포함", "sub": "현금 = 1개월 국채(Ken French) · 하루하루의 하락은 더 컸어요", "color": "blue"}],
      note="지나간 데이터로 확인하는 검증입니다", marks=[ul("item0", "세금과", "세금·수수료", "red"), ul("item1", "아홉 해", "비트코인")])
    a("s15", "board", "정리할게요. 에스앤피 십 개월선, 통과. 셋 중 가장 튼튼했어요. 비트코인 이백일선도 통과. 대신 성적이 거래 한 번에 달려 있었고요. 반감기도 통과지만, 세 번뿐이라 가장 약했어요. 그럼 경보를 열일곱 번이나 틀리고도 왜 살아남았을까요? 틀릴 땐 작게 놓치고, 맞을 땐 큰 폭락을 피했기 때문이에요. 살아남은 규칙은 맞히는 규칙이 아니라, 크게 잃지 않는 규칙이었어요. 여러분이 지키는 규칙은 뭔가요? 댓글로 남겨 주시면, 다음에 검증해 볼게요.",
      title="살아남은 규칙 3개, 그 대가까지", rows=[{"rule": "S&P500 10개월선이 깨지면 피한다", "verdict": "pass", "note": "최대 하락 -49% → -19% · 대가: 37년 중 20년 뒤처짐"}, {"rule": "비트코인이 200일선 아래면 현금", "verdict": "pass", "note": "최대 하락 -81% → -64% · 대가: 9년 중 6년 뒤처짐"}, {"rule": "비트코인 반감기 1년 뒤엔 오른다", "verdict": "pass", "note": "3번 모두 상승 · 한계: 표본 3번, 가장 약한 통과"}],
      cta=[{"t": "맞히는 규칙이 아니라, 크게 잃지 않는 규칙", "color": "yellow"}, {"t": "여러분이 지키는 규칙은? 댓글로 남겨 주세요", "color": "green"}],
      disclaimer=["투자 권유가 아닙니다. 과거 결과는 미래를 보장하지 않습니다.", "데이터: Coinbase BTC-USD 2015.7~2026.12.31 · Shiller S&P500 1927~2026.12 · Ken French · FRED · 세금·수수료 미반영"], marks=[ul("row0", "가장 튼튼", "10개월선", "red"), ul("row2", "가장 약했어요", "반감기"), ul("cta0", "크게 잃지 않는", "크게 잃지 않는", "red"), ul("cta1", "댓글로", "댓글로")])
    return {"style": "note", "lang": "ko", "ep": "L4", "series": "데이터로 살아남은 규칙들", "scenes": S,
      "thumb": {"lines": [{"t": "투자 상식 13개", "size": 165}, {"t": "3개만 생존", "size": 200, "color": "yellow"}, {"t": "왜 살아남았을까?", "size": 112}], "chips": [["10개 탈락", "red"], ["대가까지 공개", "blue"]]},
      "meta": {"title": "투자 규칙 13개 검증, 살아남은 건 3개뿐 (S&P500 10개월선·비트코인 200일선·반감기)",
               "tags": ["투자 규칙", "이동평균선 매매", "200일선", "비트코인 200일선", "10개월 이동평균", "S&P500", "비트코인 반감기", "백테스트", "데이터분석", "케빈의투자검증소"]}}

def en():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "It told you to sell 22 times. 17 of those were wrong. And yet, this rule passed my test. I've checked 13 popular investing beliefs against the data, and only three survived. I'll show you why they survived, and what they cost you. Then I ran all three through one more test, and one of them clearly stood out.",
      chapter="Intro", y=300, lines=[{"t": "It said \"sell\" 22 times.", "size": 96}], big={"text": "17 were wrong", "color": "yellow", "size": 200}, captions=["And yet this rule passed the test. Why?"],
      chips=[["13 tested", "blue"], ["10 failed", "red"], ["3 survived", "blue"]], chip_at=[1.3, 1.6, 1.9], cap_at=0.3, marks=[ul("caption0", "passed my test", "passed the test", "red"), nt("one more test...", 1600, 985, "one more test", "blue")])
    a("s2", "bullets", "The Santa rally. Sell in May. Buy the fear. Triple leverage. Ten beliefs like that all failed. Three are left. The S&P 500 10-month average, Bitcoin's 200-day average, and the halving. So if almost everything fails, what's left to look at? That's today's question.",
      title="13 beliefs tested, 3 survivors", items=[{"t": "S&P 500 10-month average: step aside below it", "sub": "checked once a month", "color": "blue"}, {"t": "Bitcoin 200-day average: cash below it", "sub": "checked once a week", "color": "blue"}, {"t": "Bitcoin halving: up one year later", "sub": "happens about every four years", "color": "blue"}],
      note="the other 10 failed", marks=[ul("note", "all failed", "10 failed", "red"), ul("item0", "10-month", "10-month average", "red"), ul("item1", "200-day", "200-day average", "red"), ul("item2", "the halving", "halving", "red")])
    a("c1", "chapter", "Survivor number one: the S&P 500 10-month average. When the index drops below its average of the last ten months, you sell. When it climbs back, you buy. You check once a month.",
      chapter="Part 1 · S&P 500 10-month", num="Survivor 1", title="The 10-month average", sub="Above the 10-month average = hold · below = cash (T-bills) · checked monthly", marks=[ul("sub", "you sell", "below = cash", "red")])
    a("s3", "bars", "Since 1990, it told you to sell 22 times. 17 of those were false alarms. In 2020, after you sold, the market jumped 18 percent without you. But inside the five good calls were the dot-com crash and the financial crisis. That one alone dodged a 34 percent drop.",
      title="After you sold, what did the market do?", sub="S&P 500 return from the sell signal until you bought back · with dividends · the 6 biggest", bars=[b("1990\nfalse alarm", 11.7, "orange", "+12%"), b("2011\nfalse alarm", 11.0, "orange", "+11%"), b("2020\nfalse alarm", 18.0, "orange", "+18%"), b("2000\ndot-com", 15.0, "green", "-15%"), b("2002\ndot-com", 19.0, "green", "-19%"), b("2007\n2008 crisis", 34.0, "green", "-34%")],
      result="Often wrong, but it dodged the big crashes", result_color="yellow", detail="orange = gains missed · green = drops avoided · cash was better in 5 of 22", marks=[ul("detail", "17 of those", "5 of 22"), ci("value2", "18 percent"), ci("value5", "34 percent", None, "green")])
    a("s4", "line", "Here's how far each one fell from its peak. The red line is just holding. In the financial crisis, it was nearly cut in half. The blue line is the rule. In 37 years, its worst drop was 19 percent. It's wrong small, many times. And right big, once in a while.",
      title="How far below the peak?", sub="Last peak = 100 · S&P 500 with dividends · monthly average prices · 1990-2026", x=X, ticks=[50, 60, 70, 80, 90, 100], ymin=45, ymax=104, xstep=60,
      series=[{"label": "Just holding", "color": "red", "values": HD, "end": "worst -49%", "w": 6}, {"label": "10-month rule", "color": "blue", "values": RL, "end": "worst -19%", "w": 6}],
      marks=[nt("nearly half gone", 1200, 800, "cut in half", "red", -4, 76, 420), nt("only this far", 1400, 620, "19 percent", "blue", 3, 76, 400)], result="Wrong small, many times. Right big, once in a while.", result_color="yellow")
    a("s5", "bars", "It isn't free, though. Out of 37 years, the rule won 8 and lost 20. And since 2010, with few big crashes, it fell behind: 12.1 percent a year against 13.8 for just holding. When there's no crash, you're basically paying for insurance.",
      title="What this rule costs you", sub="Average yearly return · holding vs the 10-month rule · before taxes and fees", bars=[b("Since 1990\nhold", 10.8, "blue", "+10.8%"), b("Since 1990\nrule", 11.1, "orange", "+11.1%"), b("Since 2010\nhold", 13.8, "blue", "+13.8%"), b("Since 2010\nrule", 12.1, "orange", "+12.1%")],
      result="37 years: won 8, lost 20", result_color="red", detail="The other 9 were ties (in the market all year) · without a crash, it lags", marks=[ul("result", "won 8", "won 8"), ci("value3", "12.1"), ci("value2", "13.8", None, "blue"), nt("insurance!", 1770, 560, "insurance", "red", 5, 68, 240)])
    a("st1", "stamp", "It doesn't make you richer. It keeps you out of the worst crashes. The 10-month average? Passed.", verdict="pass", strategy="Step aside below the S&P 500 10-month average", reason="Since 1990: worst drop -49% → -19% · about the same return, +10.8% vs +11.1% a year")
    a("c2", "chapter", "Survivor number two: Bitcoin's 200-day average. Above it, you hold. Below it, you move to cash. But this one has a very strange report card.",
      chapter="Part 2 · Bitcoin 200-day", num="Survivor 2", title="Bitcoin's 200-day average", sub="Above the 200-day average = hold · below = cash · checked every Monday", marks=[ul("sub", "move to cash", "below = cash", "red")])
    a("s6", "bars", "In nine years, from 2018 on, the rule beat holding only three times. 2018, 2022, and last year. All of them were crash years. In 2022, holders lost 64 percent, and the rule basically broke even.",
      title="The rule won only 3 years", sub="Bitcoin yearly return · holding vs the 200-day rule · Coinbase prices", bars=[b("2018\nhold", 73.4, "red", "-73%"), b("2018\nrule", 51.8, "orange", "-52%"), b("2022\nhold", 64.2, "red", "-64%"), b("2022\nrule", 0.5, "green", "+0.5%"), b("2026\nhold", 43.6, "red", "-44%"), b("2026\nrule", 17.9, "orange", "-18%")],
      result="3 wins, and all of them crash years", result_color="yellow", detail="out of nine years, 2018 to 2026", marks=[ul("result", "three times", "3 wins", "red"), ci("value2", "64 percent"), ci("value3", "broke even", None, "green")])
    a("s7", "bars", "The other six years, it lost every time. In 2020, Bitcoin went up 305 percent, and the rule made 179. In 2023, 156 against 83. In a rising market it gets in late, so it misses close to half the gains.",
      title="It lost the other 6 years", sub="Bitcoin yearly return · holding vs the 200-day rule · three big up years", bars=[b("2019\nhold", 94.1, "blue", "+94%"), b("2019\nrule", 48.5, "orange", "+49%"), b("2020\nhold", 304.6, "blue", "+305%"), b("2020\nrule", 179.0, "orange", "+179%"), b("2023\nhold", 155.8, "blue", "+156%"), b("2023\nrule", 82.8, "orange", "+83%")],
      result="In up years, it always fell behind", result_color="red", detail="it also lost in 2021, 2024 and 2025", marks=[ul("title", "lost every time", "lost", "red"), ci("value2", "305", None, "blue"), ci("value3", "179"), ci("value5", "against 83")])
    a("s8", "bars", "And here's the really surprising part. It got in 16 times, and lost money on 10 of them. Still, it ended with 4.8 times the money, against 3.6 for holding. The secret was one single trade, in May 2020. Take that one out, and it's 1.1 times. Skip just that one signal, and you roughly broke even.",
      title="16 trades, 10 of them lost money", sub="January 2018 to December 2026 · how many times your money", bars=[b("Just holding", 3.56, "blue", "3.6x"), b("200-day rule", 4.77, "green", "4.8x"), b("The rule without\nthat one trade", 1.09, "red", "1.1x")],
      result="One trade made nine years of results", result_color="yellow", detail="May 2020 → May 2021: +338% · with a 0.25% fee per trade, the rule made 4.4x", marks=[ul("title", "lost money on 10", "10 of them", "red"), ci("value1", "4.8 times", None, "green"), ul("detail", "May 2020", "May 2020"), ci("value2", "1.1 times")])
    a("st2", "stamp", "It's hard to follow, and it's often wrong. But it worked as a brake in crashes. Bitcoin's 200-day average? Passed.", verdict="pass", strategy="Move to cash below Bitcoin's 200-day average", reason="Since 2018: worst drop -81% → -64% · you could still lose more than half")
    a("c3", "chapter", "The last survivor: the halving. That's the day the supply of new Bitcoin gets cut in half. The belief is that a year later, the price is higher.",
      chapter="Part 3 · The halving", num="Survivor 3", title="Up one year after the halving", sub="July 2016 · May 2020 · April 2024", marks=[ul("sub", "cut in half", "July 2016", "red")])
    a("s9", "bars", "2016, 3.8 times. 2020, 6.6 times. 2024, 1.3 times. Up all three times. But the last one was much smaller. And more importantly, that's only three times.",
      title="Bought on halving day, one year later", sub="vs the halving-day close · Coinbase prices · 2012 left out (no data)", bars=[b("2016", 3.82, "green", "3.8x"), b("2020", 6.62, "green", "6.6x"), b("2024", 1.31, "orange", "1.3x")],
      result="Up 3 for 3. But that's only 3.", result_color="yellow", detail="Any random day: median 1.7x a year later, so 2024 was below that", marks=[ci("value0", "3.8", None, "green"), ci("value1", "6.6", None, "green"), ci("value2", "1.3"), ul("result", "only three times", "only 3", "red")])
    a("s10", "dots", "So I checked. I picked three random days, spaced exactly like the halvings. I tried all 976 combinations, and 53 percent of them were also up all three times. No halving needed.",
      title="What if you picked 3 random days instead?", sub="Spaced about 4 years apart, like the halvings · 976 combinations", red=47, result="53% were also up 3 for 3", result_color="green", detail="green = up a year later all three times · red = down at least once",
      marks=[ul("sub", "976", "976 combinations"), ul("result", "53 percent", "53%", "red")])
    a("st3", "stamp", "Taken literally, it's true. But it's the weakest pass of the three. Up a year after the halving? Passed.", verdict="pass", strategy="Bitcoin is up one year after the halving", reason="Up 3 for 3 (3.8x, 6.6x, 1.3x) · but only 3 samples, and the last was the smallest")
    a("c4", "chapter", "But the most important test is still left. What if the first two rules just got lucky? So I kept their pattern of buying and selling, shifted it to different dates, and ran everything again.",
      chapter="Part 4 · The luck test", num="The final test", title="Was it just luck?", sub="Same pattern of buys and sells, shifted to every other possible date", marks=[ul("sub", "shifted it", "shifted", "red")])
    a("s11", "bars", "For the S&P rule, I shifted it more than a thousand times, and less than 1 percent of them beat the real one. You almost never get that by luck. But Bitcoin's 200-day rule? 16 percent. With random dates, about one in six did even better. And the halving was 53. They all passed, but how much you can trust them is completely different.",
      title="How often could luck do this well?", sub="Lower is better · share of shifted dates that did as well or better", bars=[b("S&P 10-month\nsince 1927", 0.8, "green", "0.8%"), b("Bitcoin 200-day\nsince 2018", 16.4, "orange", "16%"), b("Halving\n3 times", 53, "red", "53%")],
      result="They all passed, but not equally", result_color="yellow", detail="shifts tried: 1,199 and 3,286 / halving: 976 sets of 3 random days", marks=[ci("value0", "less than 1", None, "green"), ci("value1", "16 percent"), ci("value2", "was 53"), nt("like a coin flip", 1690, 480, "completely different", "red", 4, 72, 400)])
    a("s12", "bullets", "So are the ten that failed useless? Flip them over, and there's a hint. Buying all at once beat spreading it out about 7 times out of 10. Staying invested beat selling in May. And after rate hikes began, stocks were up five times out of six. The beliefs that tried to time the market lost. In the data, simply staying in did better.",
      chapter="Part 5 · Flip the failures", title="Flip the failures: what did better?", items=[{"t": "All at once beat spreading out 69% of the time", "sub": "US stocks 1926-2026 · 1,193 start months · but its worst year was -66%", "color": "blue"}, {"t": "Staying in beat Sell in May: 10.3% vs 8.6% a year", "sub": "US stocks 1927-2026 · but you sat through drops of up to -84%", "color": "blue"}, {"t": "Rate hikes? Up 5 of 6 times a year later", "sub": "S&P 500, the 6 times hikes began since 1994", "color": "blue"}],
      note="the timing beliefs lost", marks=[ul("item0", "7 times", "69%", "red"), ul("item1", "Staying invested", "Staying in", "red"), ul("item2", "five times", "5 of 6", "red")])
    a("s13", "bullets", "So what do these rules say right now? The S&P 500 is just 0.3 percent above its ten-month average. That means hold, by the rule, but it's right on the line. Bitcoin is 28 percent below its 200-day average, so by the rule, that's cash. And the year after the halving ended back in April 2025.",
      chapter="Where they stand", title="What the rules say right now", items=[{"t": "S&P 500 10-month: 0.3% above → rule says hold", "sub": "December average 7,406 · 10-month average 7,386 · right on the line", "color": "green"}, {"t": "Bitcoin 200-day: 28% below → rule says cash", "sub": "$49,316 on December 31 · 200-day average $68,016", "color": "red"}, {"t": "Halving: April 2024 + 1 year → already over", "sub": "1.3x by April 2025", "color": "blue"}],
      note="a rule's status, not a prediction", marks=[ul("item0", "0.3 percent", "0.3% above", "red"), ul("item1", "28 percent", "28% below", "red"), ul("item2", "ended back", "already over", "red")])
    a("s14", "bullets", "One warning. Taxes and fees are left out, and the more a rule trades, the more they hurt. And Bitcoin only has nine years of results here, so nothing says it has to keep working.",
      chapter="Wrap-up", title="How I tested this", items=[{"t": "Taxes and fees are left out", "sub": "The 200-day rule switched 31 times in nine years", "color": "red"}, {"t": "Bitcoin: Coinbase public daily prices", "sub": "July 2015 to December 31, 2026 · cash earned no interest"}, {"t": "Stocks: Shiller S&P 500 monthly averages, with dividends", "sub": "Cash = 1-month T-bills (Ken French) · day-to-day drops were bigger", "color": "blue"}],
      note="just a check on the past", marks=[ul("item0", "Taxes and fees", "Taxes and fees", "red"), ul("item1", "Bitcoin only", "Bitcoin")])
    a("s15", "board", "So. The S&P 10-month average: passed, and it was the sturdiest of the three. Bitcoin's 200-day: passed too, but it all hung on one trade. The halving: passed, but with three samples, it's the weakest. So how did a rule survive being wrong 17 times? When it was wrong, it missed a little. When it was right, it dodged a big crash. The rules that survived weren't the ones that predict. They were the ones that avoid losing big. What rule do you follow? Tell me in the comments, and I'll test it next.",
      title="3 survivors, and what they cost", rows=[{"rule": "Step aside below the S&P 10-month", "verdict": "pass", "note": "Worst drop -49% → -19% · cost: behind in 20 of 37 years"}, {"rule": "Cash below Bitcoin's 200-day", "verdict": "pass", "note": "Worst drop -81% → -64% · cost: behind in 6 of 9 years"}, {"rule": "Up one year after the halving", "verdict": "pass", "note": "Up 3 for 3 · but only 3 samples, the weakest pass"}],
      cta=[{"t": "Not predicting. Just not losing big.", "color": "yellow"}, {"t": "What rule do you follow? Tell me below", "color": "green"}],
      disclaimer=["Not investment advice. Past results do not guarantee future returns.", "Data: Coinbase BTC-USD Jul 2015 - Dec 31, 2026 · Shiller S&P 500 1927 - Dec 2026 · Ken French · FRED · no taxes or fees"], marks=[ul("row0", "sturdiest", "S&P 10-month", "red"), ul("row2", "weakest", "halving"), ul("cta0", "avoid losing big", "not losing big", "red"), ul("cta1", "Tell me", "Tell me below")])
    return {"style": "note", "lang": "en", "ep": "L4", "series": "Rules that survived", "scenes": S,
      "thumb": {"lines": [{"t": "13 rules tested", "size": 160}, {"t": "only 3 survived", "size": 145, "color": "yellow"}, {"t": "and what they cost", "size": 105}], "chips": [["10 failed", "red"], ["real data", "blue"]]},
      "meta": {"title": "I tested 13 investing rules. Only 3 survived (200-day average, 10-month average, halving)",
               "tags": ["investing rules", "200 day moving average", "bitcoin 200 day moving average", "10 month moving average", "market timing", "S&P 500", "bitcoin halving", "backtest", "trend following", "Kevin's Data Lab"]}}

for s in (ko(), en()):
    for sc in s["scenes"]:
        for m in sc.get("marks", []):
            assert m.get("at_word", "") in sc["vo"], (s["lang"], sc["id"], m.get("at_word"))
            tg, w = m.get("target"), m.get("word")
            if w:
                i = int(tg[-1]) if tg[-1].isdigit() else 0; k = tg.rstrip("0123456789")
                t = {"item": lambda: sc["items"][i]["t"], "row": lambda: sc["rows"][i]["rule"], "cta": lambda: sc["cta"][i]["t"], "caption": lambda: sc["captions"][i], "lines": lambda: sc["lines"][i]["t"]}.get(k, lambda: sc[k])()
                assert w in t, (s["lang"], sc["id"], tg, w)
    json.dump(s, open(os.path.join(D, s["lang"] + ".json"), "w"), ensure_ascii=False, indent=1)
    print(s["lang"], len(s["scenes"]), "장면", sum(len(x["vo"]) for x in s["scenes"]), "글자")
