"""LP04 spec 생성: python3 long/lp04/build.py -> ko.json, en.json (숫자는 data.md).
다시 만들면 engine/sync_marks.py도 다시 돌린다(목소리 단어 시각)."""
import json, os, csv
D = os.path.dirname(os.path.abspath(__file__))
G = list(csv.reader(open(os.path.join(D, "growth.csv"))))[1:]
X = [g[0][:4] for g in G]; HO = [float(g[1]) for g in G]; CA = [float(g[3]) for g in G]
def b(label, v, color, disp): return {"label": label, "value": abs(v), "color": color, "display": disp, "prefix": disp[0] if disp[0] in "+-" else "", "suffix": "".join(ch for ch in disp if ch not in "+-.0123456789"), "decimals": len(disp.split(".")[1].rstrip("%x배")) if "." in disp else 0}
def ci(tg, w, word=None, color=None):
    if word and tg != "lines0": return {"type": "underline", "target": tg, "at_word": w, "word": word, "color": color or "red"}
    return {"type": "circle", "target": tg, "at_word": w, **({"word": word} if word else {}), **({"color": color} if color else {})}
def ul(tg, w, word=None, color="blue"): return {**ci(tg, w, word, color), "type": "underline"}
def nt(t, x, y, w, color="red", rot=-4, size=80, maxw=480): return {"type": "note", "t": t, "x": x, "y": y, "at_word": w, "color": color, "rot": rot, "size": size, "maxw": maxw}

def ko():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "비싸다고 피했더니, 사십사 배가 열 배가 됐어요. 최고가에 사면 물린다, 떨어지면 사라, 깨지면 피해라, 비싸면 피해라. 많이들 믿는 네 가지 말, 백 년 치 데이터로 확인해 봤어요. 통과한 건 딱 하나. 그리고 마지막엔, 경고가 맞았는데도 손해를 본 이상한 결과가 나와요.",
      chapter="인트로", y=300, lines=[{"t": "비싸다고 주식을 피했더니", "size": 96}], big={"text": "44배 → 10배", "color": "yellow", "size": 200},
      captions=["미국 주식 1990~2026 · 지금 사도 될까?"], chips=[["최고가면 물린다", "blue"], ["떨어지면 산다", "blue"], ["깨지면 피한다", "blue"], ["비싸면 피한다", "blue"]], chip_at=[1.3, 1.6, 1.9, 2.2], cap_at=0.3,
      marks=[ul("lines0", "피했더니", "피했더니", "red"), nt("통과는 딱 하나", 1540, 985, "딱 하나", "blue")])
    a("c1", "chapter", "첫 번째 말, 최고가에 사면 물린다. 미국 주식이 역대 최고가를 찍은 날마다, 그날 샀다고 해 볼게요.",
      chapter="1부 · 최고가", num="1부", title="최고가에 사면 물린다?", sub="역대 최고가를 새로 쓴 날마다 매수", marks=[ul("sub", "최고가를 찍은", "역대 최고가")])
    a("s2", "bars", "천구백이십육년부터 그런 날이 천육백 일쯤 있었어요. 일 년 뒤 수익은 보통 십사 퍼센트. 그런데 아무 날이나 샀어도 십사 퍼센트였어요. 일 년 뒤 손해를 본 비율도 이십사 대 이십오 퍼센트. 거의 똑같죠?",
      title="최고가에 산 날, 1년 뒤는?", sub="미국 주식시장 전체 1926~2026 · 최고가 1,577일 vs 아무 날 26,108일 · 배당 포함",
      bars=[b("수익 중앙값\n최고가에 산 날", 13.9, "red", "+13.9%"), b("수익 중앙값\n아무 날", 13.6, "blue", "+13.6%"), b("손해 본 비율\n최고가에 산 날", 24.0, "red", "24%"), b("손해 본 비율\n아무 날", 25.2, "blue", "25%")], result="1년 뒤엔 아무 날과 거의 같았어요", result_color="yellow", detail="최고가는 끝이 아니라, 다음 최고가의 중간일 때가 많았어요",
      marks=[ci("value0", "보통 십사"), ci("value1", "아무 날"), nt("어, 똑같네?", 1610, 400, "거의 똑같죠", "blue", 5)])
    a("s3", "bullets", "물론 크게 물린 적도 있어요. 천구백이십구년 고점에 샀다면, 배당까지 받아도 본전까지 십오 년. 이천칠년 고점은 사 년 넘게 걸렸어요. 그래서 오 년 뒤에도 손해인 비율은 최고가 쪽이 이십일 퍼센트로, 아무 날 십이 퍼센트보다 높아요. 절반 넘게가 대공황 직전에 산 날이에요.",
      title="그래도 크게 물린 적은 있어요", items=[{"t": "1929년 고점 → 본전까지 15.4년", "color": "red"}, {"t": "2007년 고점 → 본전까지 4.4년", "color": "orange"}, {"t": "5년 뒤에도 손해: 최고가 21% vs 아무 날 12%", "color": "red"}, {"t": "1950년 이후만 보면 10% vs 6.5%", "color": "blue"}],
      note="5년 뒤 손해의 절반 넘게가 1927~1929년에 산 날", marks=[ul("item0", "십오 년", "15.4년", "red"), ul("item2", "이십일", "21%", "red"), ul("note", "대공황", "1927~1929년")])
    a("st1", "stamp", "드물게 크게 물리지만, 보통은 아니었어요. 최고가에 사면 물린다... 실패입니다.", verdict="fail", strategy="최고가에 사면 물린다", reason="1년 뒤 손해 비율 24% vs 아무 날 25% · 5년 뒤엔 21% vs 12%")
    a("c2", "chapter", "그럼 욕심을 조금 내 볼까요? 최고가에선 참고, 십 퍼센트 떨어지면 그때 사는 거예요. 기다리는 동안엔 이자를 받고요.",
      chapter="2부 · 기다리기", num="2부", title="떨어지면 그때 산다?", sub="최고가에서 -10% 될 때까지 단기국채로 대기", marks=[ul("sub", "십 퍼센트", "-10%", "red")])
    a("s4", "dots", "십 퍼센트 하락은 오 년 안에 거의 항상 왔어요. 구십육 퍼센트. 그런데 정말로 더 싸게 산 건, 사십이 퍼센트뿐이었어요. 기다리는 사이에 가격이 먼저 올라 버려서, 십 퍼센트 떨어진 값이 처음 값보다 비쌌던 거예요.",
      title="기다려서 정말 더 싸게 샀을까?", sub="최고가 1,474일에서 각각 시작 · 5년 안 · 파랑 = 더 싸게 샀다", red=58, good_color="blue", bad_color="orange",
      result="더 싸게 산 건 42%뿐", result_color="yellow", detail="54%는 오히려 더 비싸게 · 4%는 기회가 안 옴 (하락 자체는 96%가 왔어요)", marks=[ul("detail", "구십육", "96%"), ul("result", "사십이", "42%", "red"), nt("떨어졌는데 더 비싸?", 1540, 1040, "비쌌던", "blue", -4, 72)])
    a("s5", "bars", "오 년 뒤 수익은, 바로 산 쪽이 보통 육십 퍼센트. 기다린 쪽은 오십 퍼센트. 기준을 오 퍼센트나 이십 퍼센트 하락으로 바꾸면, 이긴 횟수는 기다린 쪽이 조금 더 많았어요. 그래도 수익은, 셋 다 바로 산 쪽이 높았어요.",
      title="5년 뒤, 누가 더 벌었을까?", sub="5년 뒤 수익 중앙값 · 최고가 1,474일에서 시작 · 배당·이자 포함", bars=[b("바로\n샀다면", 60.2, "blue", "+60.2%"), b("-5%\n기다림", 54.7, "orange", "+54.7%"), b("-10%\n기다림", 49.9, "orange", "+49.9%"), b("-20%\n기다림", 51.3, "orange", "+51.3%")],
      result="기다린 쪽이 셋 다 덜 벌었어요", result_color="yellow", detail="이긴 횟수로는 -5%·-20% 기다림이 54~55%로 조금 앞섬", marks=[ci("value0", "육십 퍼센트"), ci("value2", "오십 퍼센트"), ul("detail", "이긴 횟수", "54~55%")])
    a("st2", "stamp", "하락은 왔지만, 더 싸지는 않았어요. 떨어지면 그때 산다... 실패입니다.", verdict="fail", strategy="최고가에선 참고, 떨어지면 산다", reason="-10%를 기다려 더 싸게 산 건 42% · 5년 수익 +49.9% vs +60.2%")
    a("c3", "chapter", "그럼 사는 건 그냥 사고, 위험할 때만 피하면 어떨까요? 지수가 지난 열 달 평균 아래로 깨지면, 현금으로 빠지는 규칙이에요. 한 달에 한 번만 확인해요.",
      chapter="3부 · 10개월선", num="3부", title="10개월선이 깨지면 피한다?", sub="10개월 평균 위 = 보유 · 아래 = 현금(단기국채) · 한 달에 한 번", marks=[ul("sub", "현금으로", "아래 = 현금", "red")])
    a("s6", "bars", "드디어 힘을 쓰는 규칙이 나왔어요. 닷컴 폭락 때, 들고 있던 사람은 마이너스 사십 퍼센트, 규칙은 마이너스 사 퍼센트. 금융위기 땐 마이너스 사십사 퍼센트, 규칙은 본전. 이천이십이년에도 덜 잃었어요.",
      title="큰 폭락 때, 얼마나 잃었을까?", sub="S&P500 배당 포함 · 월평균 가격 기준 · 고점~저점 구간",
      bars=[b("닷컴\n보유", 39.9, "red", "-40%"), b("닷컴\n규칙", 4.1, "green", "-4%"), b("금융위기\n보유", 44.3, "red", "-44%"), b("금융위기\n규칙", 0.1, "green", "-0.1%"), b("2022년\n보유", 16.7, "red", "-17%"), b("2022년\n규칙", 4.4, "green", "-4%")],
      result="천천히 오는 폭락은 잘 피했어요", result_color="green", marks=[ci("value0", "마이너스 사십 퍼센트"), ci("value2", "사십사"), ci("value3", "본전", None, "green"), ul("result", "덜 잃었어요", "잘 피했어요")])
    a("s7", "bullets", "하지만 대가가 있어요. 한 달 만에 무너진 코로나 땐, 하나도 못 피했어요. 천구백구십년부터 서른일곱 해 중, 그냥 보유를 이긴 해는 여덟 번뿐. 이천십년 이후로는 해마다 십이 퍼센트로, 그냥 들고 있던 십사 퍼센트에 뒤졌어요.",
      title="10개월선 규칙의 대가", items=[{"t": "코로나 급락: 보유 -19%, 규칙도 -19%", "color": "red"}, {"t": "1990년~ 37년 중 이긴 해는 8번뿐", "sub": "9번은 똑같고, 20번은 졌어요", "color": "red"}, {"t": "2010년~ 연 +12.1% vs 보유 +13.8%", "color": "orange"}],
      note="많이 버는 규칙이 아니라, 덜 무너지는 규칙", marks=[ul("item0", "하나도", "규칙도 -19%", "red"), ul("item1", "여덟 번", "8번뿐", "red"), ul("item2", "십이 퍼센트", "+12.1%")])
    a("st3", "stamp", "수익은 비슷한데, 큰 폭락은 피했어요. 십 개월선이 깨지면 피한다... 통과입니다.", verdict="pass", strategy="10개월선이 깨지면 피한다", reason="1990년~ 최대 하락 -49% → -19% · 수익 연 +10.8% vs +11.1%")
    a("c4", "chapter", "마지막, 비싸면 피해라. 주가가 지난 십 년 평균 이익의 몇 배인지 보는, 케이프라는 숫자가 있어요. 보통은 십칠쯤. 그런데 십이월 지금은, 삼십팔이에요.",
      chapter="4부 · 비싸면 피한다", num="4부", title="비싸면 피해야 한다?", sub="CAPE(주가 ÷ 10년 평균 이익) · 1881년부터 중앙값 17 → 지금 38", marks=[ul("sub", "삼십팔", "지금 38", "red")])
    a("s8", "bars", "역사만 보면 무서운 숫자예요. 십오보다 쌀 때 산 사람은, 그 뒤 십 년 동안 물가를 빼고도 해마다 구 점 오 퍼센트를 벌었어요. 그런데 비쌀수록 수익이 줄더니, 삼십오를 넘었을 때 산 사람은 해마다 마이너스 삼 퍼센트.",
      title="CAPE가 이럴 때 샀다면, 다음 10년은?", sub="다음 10년 연 수익 중앙값 · 물가를 뺀 실질, 배당 포함 · S&P500 1881~2016년에 산 달",
      bars=[b("15 미만", 9.5, "green", "+9.5%"), b("15~20", 6.2, "green", "+6.2%"), b("20~25", 4.9, "blue", "+4.9%"), b("25~30", 5.6, "blue", "+5.6%"), b("30~35", 0.6, "orange", "+0.6%"), b("35 이상", 3.0, "red", "-3.0%")],
      result="비싸게 산 뒤 10년은 힘들었어요", result_color="red", detail="빨간 막대는 손실(마이너스)", marks=[ci("value0", "구 점 오"), ci("value5", "마이너스 삼"), nt("지금 여기!", 1660, 530, "삼십오를", "red", 6)])
    a("s9", "dots", "삼십오를 넘은 달에 산 경우, 팔십오 퍼센트가 십 년 뒤에도 손해였어요. 지금이 바로 그 구간이고요. 다만, 이건 전부 천구백구십팔년부터 이천일년 사이, 닷컴 버블 딱 한 번에서 나온 결과예요.",
      title="CAPE 35 이상에서 샀다면, 10년 뒤", sub="물가를 뺀 실질 수익 · 배당 포함 · 빨강 = 손해", red=85, good_color="green", bad_color="red", result="85%는 10년 뒤에도 손해", result_color="red", detail="34개월 중 29개월 · 전부 1998~2001년 닷컴 버블 한 번",
      marks=[ul("result", "팔십오", "85%"), ul("detail", "닷컴 버블", "닷컴 버블 한 번", "red")])
    a("s10", "line", "그럼 비쌀 때 피하면 되겠네요? 여기서 가장 큰 반전이에요. 천구백구십년에 백만 원을 넣고, 케이프가 이십오를 넘을 때마다 현금으로 피했다면, 지금 약 천이십구만 원. 그냥 들고 있었다면, 약 사천삼백칠십오만 원이에요.",
      chapter="5부 · 가장 큰 반전", title="1990년 초에 100만 원을 넣었다면", sub="단위: 만 원(로그 눈금) · 배당·이자 포함 · 세금·수수료 미반영 · CAPE 25를 넘은 다음 달부터 현금", x=X, log=True, ticks=[100, 300, 1000, 3000], tick_fmt="{v:,.0f}", ymin=80, ymax=6000, xn=9,
      series=[{"label": "그냥 보유", "color": "green", "values": [round(v * 100, 1) for v in HO], "end": "약 4,375만 원"}, {"label": "비싸면 피하기", "color": "red", "values": [round(v * 100, 1) for v in CA], "end": "약 1,029만 원"}],
      marks=[nt("피한 게 손해?", 700, 420, "그냥 들고", "blue", -5, 80, 420)], result="보유 4,375만 원 vs 피하기 1,029만 원", result_color="yellow")
    a("s11", "bars", "기준이 너무 낮았던 걸까요? 삼십으로 올려도 삼십사 배. 삼십오로 올려도 삼십육 배. 어떤 기준으로 피해도, 그냥 들고 있던 사십사 배를 못 이겼어요.",
      title="기준을 바꾸면 이길까?", sub="1990~2026년 몇 배가 됐나 · CAPE가 기준을 넘으면 현금", bars=[b("그냥\n보유", 43.7, "green", "43.7배"), b("35 넘으면\n피하기", 36.2, "orange", "36.2배"), b("30 넘으면\n피하기", 33.6, "orange", "33.6배"), b("25 넘으면\n피하기", 10.3, "red", "10.3배")],
      result="어떤 기준도 보유를 못 이겼어요", result_color="yellow", detail="1927년부터 봐도: 보유 연 10.4% vs 피하기 9.0~10.2%", marks=[ci("value2", "삼십사 배"), ci("value1", "삼십육 배"), ci("value0", "사십사 배", None, "blue")])
    a("s12", "bullets", "경고가 틀린 게 아니에요. 너무 일찍 울린 거예요. 이십오를 처음 넘은 건 천구백구십오년 십이월. 닷컴 고점은 그보다 사 년이나 뒤였어요. 이천십사년에 또 넘었는데, 그 뒤로 주식은 사 점 칠 배, 현금은 일 점 삼 배. 피한 사람은 그 상승을 다 놓친 거죠.",
      title="경고는 맞았는데, 너무 일찍 울렸어요", items=[{"t": "1995년 12월, 25를 넘음", "sub": "닷컴 고점은 4년 3개월 뒤인 2000년 3월", "color": "orange"}, {"t": "2014년 6월, 다시 25를 넘음", "sub": "그 뒤 지금까지 주식 4.7배 · 현금 1.3배", "color": "red"}, {"t": "1990년부터 61%의 시간을 현금으로", "sub": "2015년 이후로는 거의 내내(97%) 25 위", "color": "blue"}],
      note="'비싸다'는 '곧 떨어진다'가 아니에요", marks=[ul("item0", "천구백구십오년", "1995년 12월"), ul("item1", "이천십사년", "2014년 6월", "red"), ul("note", "다 놓친", "'곧 떨어진다'가 아니에요", "red")])
    a("st4", "stamp", "비싸게 사면 십 년이 힘들었던 건 사실. 하지만, 그러니까 피해라... 실패입니다.", verdict="fail", strategy="비싸면 피한다", reason="1990년~ 보유 43.7배 vs 피하기 10.3~36.2배")
    a("s14", "bullets", "참고로 이건 전부 미국 주식 지수 이야기예요. 개별 종목이나 한국 주식은 다를 수 있어요. 세금과 수수료는 뺐고, 과거가 그대로 되풀이된다는 보장도 없어요.",
      chapter="정리", title="참고: 이렇게 검증했어요", items=[{"t": "1·2부: 미국 주식시장 전체 일별", "sub": "Ken French 데이터 1926년 7월 ~ 2026년 10월 · 최고가는 배당을 뺀 가격으로 추정"}, {"t": "3·4부: S&P500 월평균 가격", "sub": "Shiller 데이터 ~ 2026년 12월 · 하루하루의 하락은 더 컸어요", "color": "blue"}, {"t": "세금·수수료·환율은 빼고 계산", "sub": "날마다·달마다 시작해 기간이 서로 겹쳐요", "color": "red"}],
      note="예측이 아니라, 지나간 데이터로 확인하는 검증입니다", marks=[ul("item1", "미국 주식 지수", "S&P500"), ul("item2", "세금과", "세금·수수료", "red")])
    a("s15", "board", "정리할게요. 최고가라서, 떨어질까 봐, 비싸서. 사람들이 미루는 세 가지 이유는 전부 실패. 통과한 건, 깨지면 피하는 규칙 하나였어요. 그래서, 지금 사도 될까요? 데이터는 비싸다는 이유만으로 피한 쪽이 더 못 벌었다고 말해요. 동시에, 이만큼 비쌀 때 산 사람은 십 년을 버텨야 했다고도 말하고요. 여러분은 지금 어떤 이유로 망설이고 있나요? 댓글로 남겨 주시면 다음에 검증해 볼게요.",
      title="주식, 지금 사도 될까? 판정표", rows=[{"rule": "최고가에 사면 물린다", "verdict": "fail", "note": "1년 뒤 손해 24% vs 아무 날 25%"}, {"rule": "떨어지면 그때 산다", "verdict": "fail", "note": "-10%를 기다려 더 싸게 산 건 42%뿐"}, {"rule": "10개월선이 깨지면 피한다", "verdict": "pass", "note": "최대 하락 -49% → -19% · 오르는 해엔 뒤처짐"}, {"rule": "비싸면 피한다", "verdict": "fail", "note": "44배 → 10배 · 단, 35 이상 매수는 10년 고생"}],
      cta=[{"t": "비싸다 ≠ 곧 떨어진다", "color": "yellow"}, {"t": "지금 망설이는 이유는? 댓글로 남겨 주세요", "color": "green"}],
      disclaimer=["투자 권유가 아닙니다. 과거 결과는 미래를 보장하지 않습니다.", "데이터: Ken French 미국 주식시장 1926.7~2026.10 · Shiller S&P500 1881~2026.12 · 세금·수수료 미반영"], marks=[ul("row2", "깨지면 피하는", "10개월선", "red"), ul("cta0", "더 못 벌었다고", "비싸다", "red"), ul("cta1", "댓글로", "댓글로")])
    return {"style": "note", "lang": "ko", "ep": "L4", "series": "주식, 지금 사도 될까", "scenes": S,
      "thumb": {"lines": [{"t": "비싸서 피했더니", "size": 165}, {"t": "44배 → 10배", "size": 200, "color": "yellow"}, {"t": "주식 지금 사도 될까?", "size": 112}], "chips": [["4가지 속설", "blue"], ["100년 검증", "red"]]},
      "meta": {"title": "S&P500 지금 사도 될까? 최고가·조정 기다리기·10개월선·고평가, 100년 데이터로 4가지 검증",
               "tags": ["S&P500", "S&P500 지금 사도 될까", "미국주식", "주식 최고가", "조정 기다리기", "CAPE", "주식 고평가", "10개월 이동평균", "데이터분석", "케빈의투자검증소"]}}

def en():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "Avoiding expensive stocks turned a 44x gain into 10x. Never buy at the top. Wait for the dip. Get out when the trend breaks. Stay out when it's expensive. I checked all four against a hundred years of data. Only one passed. And the last one is strange: the warning was right, and following it still cost you.",
      chapter="Intro", y=300, lines=[{"t": "They avoided stocks for being expensive", "size": 84}], big={"text": "44x → 10x", "color": "yellow", "size": 210}, captions=["US stocks 1990-2026 · Is it too late to buy?"],
      chips=[["Never buy the top", "blue"], ["Wait for the dip", "blue"], ["Trend breaks: exit", "blue"], ["Expensive: stay out", "blue"]], chip_at=[1.1, 1.4, 1.7, 2.0], cap_at=0.3, marks=[ul("lines0", "expensive", "expensive", "red"), nt("only one passed", 1560, 985, "Only one", "blue")])
    a("c1", "chapter", "Belief number one: buy at an all-time high, and you'll get stuck. So let's buy US stocks on every single day they hit a record high.",
      chapter="Part 1 · Record highs", num="Part 1", title="Buy at the top, get stuck?", sub="Buy on every day the market sets a new all-time high", marks=[ul("sub", "record high", "new all-time high")])
    a("s2", "bars", "Since 1926, there were about 1,600 days like that. A year later, the typical gain was 14 percent. But buying on just any day also made 14 percent. And the chance of being down a year later? 24 percent versus 25. Basically the same.",
      title="Bought at a record high: 1 year later?", sub="Total US stock market 1926-2026 · 1,577 record days vs 26,108 days · dividends included",
      bars=[b("Median gain\nrecord high", 13.9, "red", "+13.9%"), b("Median gain\nany day", 13.6, "blue", "+13.6%"), b("Chance of loss\nrecord high", 24.0, "red", "24%"), b("Chance of loss\nany day", 25.2, "blue", "25%")], result="After a year, almost no difference", result_color="yellow", detail="A record high was often just a stop on the way to the next one",
      marks=[ci("value0", "14 percent"), ci("value1", "any day"), nt("wait, same?", 1610, 400, "Basically the same", "blue", 5)])
    a("s3", "bullets", "Now, some people did get badly stuck. Buy at the 1929 peak, and even with dividends it took 15 years to get back to even. The 2007 peak took over four. So after five years, 21 percent of record-high buys were still down, against 12 percent for any day. More than half of those came right before the Great Depression.",
      title="But a few buyers did get badly stuck", items=[{"t": "1929 peak → 15.4 years to break even", "color": "red"}, {"t": "2007 peak → 4.4 years to break even", "color": "orange"}, {"t": "Still down after 5 years: 21% vs 12% any day", "color": "red"}, {"t": "Since 1950 only: 10% vs 6.5%", "color": "blue"}],
      note="over half of those 5-year losses: bought in 1927-1929", marks=[ul("item0", "15 years", "15.4 years", "red"), ul("item2", "21 percent", "21%", "red"), ul("note", "Great Depression", "1927-1929")])
    a("st1", "stamp", "It happens, but it's rare. Buy at the top and you'll get stuck? Failed.", verdict="fail", strategy="Buy at a record high, get stuck", reason="Down after 1 year: 24% vs 25% on any day · after 5 years: 21% vs 12%")
    a("c2", "chapter", "So let's get a little greedy. Don't buy at the high. Wait until the market drops 10 percent, then buy. While you wait, your cash earns interest.",
      chapter="Part 2 · Wait for the dip", num="Part 2", title="Wait for the dip, then buy?", sub="Sit in T-bills until the market is down -10% from its high", marks=[ul("sub", "10 percent", "-10%", "red")])
    a("s4", "dots", "A 10 percent drop almost always came within five years. 96 percent of the time. But waiting only got you a cheaper price 42 percent of the time. The market ran up first, so even after falling 10 percent, it still cost more than on the day you started waiting.",
      title="Did waiting really get a better price?", sub="Starting from 1,474 record-high days · within 5 years · blue = bought cheaper", red=58, good_color="blue", bad_color="orange", result="Only 42% actually bought cheaper", result_color="yellow", detail="54% paid more · 4% never got the dip (the dip itself came 96% of the time)", marks=[ul("detail", "96 percent", "96%"), ul("result", "42 percent", "42%", "red"), nt("a dip, but pricier?", 1560, 1040, "still cost more", "blue", -4, 72)])
    a("s5", "bars", "Five years later, buying right away typically made 60 percent. Waiting made 50. If you change the dip to 5 or 20 percent, waiting actually wins slightly more often. But the typical return? Buying right away was still ahead of all three.",
      title="Five years later, who had more?", sub="Median 5-year return · starting from 1,474 record-high days · dividends and interest included", bars=[b("Bought\nright away", 60.2, "blue", "+60.2%"), b("Waited\nfor -5%", 54.7, "orange", "+54.7%"), b("Waited\nfor -10%", 49.9, "orange", "+49.9%"), b("Waited\nfor -20%", 51.3, "orange", "+51.3%")],
      result="All three ways of waiting earned less", result_color="yellow", detail="By number of wins, waiting for -5% or -20% was slightly ahead (54-55%)", marks=[ci("value0", "60 percent"), ci("value2", "made 50"), ul("detail", "slightly more often", "54-55%")])
    a("st2", "stamp", "The dip came. The bargain didn't. Wait for the dip? Failed.", verdict="fail", strategy="Wait for the dip, then buy", reason="Waiting for -10% was cheaper only 42% of the time · 5 years: +49.9% vs +60.2%")
    a("c3", "chapter", "So what if you just buy, and only step aside when things look dangerous? When the index falls below its average of the last ten months, you move to cash. You check once a month.",
      chapter="Part 3 · 10-month average", num="Part 3", title="Step aside below the 10-month?", sub="Above the 10-month average = hold · below = cash (T-bills) · checked monthly", marks=[ul("sub", "move to cash", "below = cash", "red")])
    a("s6", "bars", "Finally, a rule that does something. In the dot-com crash, holders lost 40 percent. The rule lost 4. In the financial crisis, holders lost 44 percent, and the rule was flat. In 2022, it lost less again.",
      title="How much did you lose in big crashes?", sub="S&P 500 with dividends · monthly average prices · peak to bottom",
      bars=[b("Dot-com\nhold", 39.9, "red", "-40%"), b("Dot-com\nrule", 4.1, "green", "-4%"), b("2008 crisis\nhold", 44.3, "red", "-44%"), b("2008 crisis\nrule", 0.1, "green", "-0.1%"), b("2022\nhold", 16.7, "red", "-17%"), b("2022\nrule", 4.4, "green", "-4%")],
      result="It dodged the slow crashes well", result_color="green", marks=[ci("value0", "40 percent"), ci("value2", "44 percent"), ci("value3", "was flat", None, "green"), ul("result", "lost less again", "dodged")])
    a("s7", "bullets", "But it has a price. The covid crash took one month, and the rule dodged none of it. In 37 years since 1990, it beat simple holding only 8 times. And since 2010, it made 12 percent a year, behind the 14 percent you got from doing nothing.",
      title="What the 10-month rule costs you", items=[{"t": "Covid crash: hold -19%, rule -19% too", "color": "red"}, {"t": "Beat holding in only 8 of 37 years", "sub": "Since 1990 · 9 ties, 20 losses", "color": "red"}, {"t": "Since 2010: +12.1% a year vs +13.8% holding", "color": "orange"}],
      note="not a rule to earn more, a rule to fall less", marks=[ul("item0", "dodged none", "rule -19% too", "red"), ul("item1", "only 8 times", "only 8 of 37", "red"), ul("item2", "12 percent", "+12.1%")])
    a("st3", "stamp", "About the same return, without the biggest crashes. Step aside below the ten-month average? Passed.", verdict="pass", strategy="Step aside below the 10-month average", reason="Since 1990: worst drop -49% → -19% · +10.8% vs +11.1% a year")
    a("c4", "chapter", "Last one: stay out when stocks are expensive. There's a number called CAPE. It's the price compared to ten years of average earnings. Normally it's around 17. This December, it's 38.",
      chapter="Part 4 · Too expensive", num="Part 4", title="Too expensive? Stay out?", sub="CAPE = price ÷ 10-year average earnings · median since 1881: 17 → now 38", marks=[ul("sub", "it's 38", "now 38", "red")])
    a("s8", "bars", "Look at history, and that's a scary number. People who bought below 15 made 9.5 percent a year over the next ten years, even after inflation. But the pricier it got, the less they made. And people who bought above 35? They lost 3 percent a year.",
      title="Buy at this CAPE: the next 10 years?", sub="Median yearly return over the next 10 years · after inflation, with dividends · S&P 500, bought 1881-2016",
      bars=[b("Below 15", 9.5, "green", "+9.5%"), b("15-20", 6.2, "green", "+6.2%"), b("20-25", 4.9, "blue", "+4.9%"), b("25-30", 5.6, "blue", "+5.6%"), b("30-35", 0.6, "orange", "+0.6%"), b("Above 35", 3.0, "red", "-3.0%")],
      result="Paying up meant a rough decade", result_color="red", detail="The red bar is a loss", marks=[ci("value0", "9.5"), ci("value5", "lost 3"), nt("we are here!", 1660, 530, "above 35", "red", 6)])
    a("s9", "dots", "Of the months above 35, 85 percent were still losing money ten years later. And that's exactly where we are now. But all of it comes from 1998 to 2001. One single event, the dot-com bubble.",
      title="Bought above CAPE 35: 10 years later", sub="After inflation, with dividends · red = still at a loss", red=85, good_color="green", bad_color="red", result="85% were still down 10 years later", result_color="red", detail="29 of 34 months · all from one event, the dot-com bubble of 1998-2001",
      marks=[ul("result", "85 percent", "85%"), ul("detail", "One single", "one event", "red")])
    a("s10", "line", "So just stay out when it's expensive, right? Here's the biggest twist. Put in a thousand dollars in 1990, and move to cash every time CAPE goes above 25. Today you'd have about 10,300 dollars. Just hold, and you'd have about 43,700.",
      chapter="Part 5 · The biggest twist", title="$1,000 at the start of 1990", sub="Dividends and interest included · no taxes or fees · log scale · in cash from the month after CAPE passes 25", x=X, log=True, ticks=[1000, 3000, 10000, 30000], tick_fmt="${v:,.0f}", ymin=800, ymax=60000, xn=9,
      series=[{"label": "Just hold", "color": "green", "values": [round(v * 1000) for v in HO], "end": "about $43,700"}, {"label": "Avoid expensive", "color": "red", "values": [round(v * 1000) for v in CA], "end": "about $10,300"}],
      marks=[nt("being careful cost this?", 700, 420, "Just hold", "blue", -5, 80, 560)], result="Hold $43,700 vs avoid $10,300", result_color="yellow")
    a("s11", "bars", "Maybe 25 was too strict? Raise it to 30, and you get 34 times your money. Raise it to 35, and you get 36 times. No version of staying out beat the 44 times you got from just holding.",
      title="Does a different cutoff fix it?", sub="How many times your money, 1990-2026 · in cash while CAPE is above the cutoff", bars=[b("Just\nhold", 43.7, "green", "43.7x"), b("Avoid\nabove 35", 36.2, "orange", "36.2x"), b("Avoid\nabove 30", 33.6, "orange", "33.6x"), b("Avoid\nabove 25", 10.3, "red", "10.3x")],
      result="No cutoff beat just holding", result_color="yellow", detail="Same since 1927: holding 10.4% a year vs 9.0-10.2% for staying out", marks=[ci("value2", "34 times"), ci("value1", "36 times"), ci("value0", "44 times", None, "blue")])
    a("s12", "bullets", "The warning wasn't wrong. It just rang far too early. CAPE first passed 25 in December 1995. The dot-com peak came four years later. It passed 25 again in 2014, and since then stocks made 4.7 times, while cash made 1.3. If you stayed out, you missed all of it.",
      title="The warning was right, but far too early", items=[{"t": "December 1995: CAPE passes 25", "sub": "The dot-com peak came 4 years and 3 months later, in March 2000", "color": "orange"}, {"t": "June 2014: it passes 25 again", "sub": "Since then: stocks 4.7x · cash 1.3x", "color": "red"}, {"t": "In cash for 61% of the time since 1990", "sub": "Since 2015, CAPE has been above 25 almost nonstop (97%)", "color": "blue"}],
      note="\"expensive\" does not mean \"about to fall\"", marks=[ul("item0", "December 1995", "December 1995"), ul("item1", "in 2014", "June 2014", "red"), ul("note", "missed all", "\"about to fall\"", "red")])
    a("st4", "stamp", "Yes, buying expensive meant a rough decade. But so stay out? Failed.", verdict="fail", strategy="Stay out when it's expensive", reason="Since 1990: holding 43.7x vs staying out 10.3x to 36.2x")
    a("s14", "bullets", "Quick note. This is all about broad US stock indexes. Single stocks and other countries can look very different. Taxes and fees are left out, and there's no guarantee the past repeats.",
      chapter="Wrap-up", title="How I tested this", items=[{"t": "Parts 1-2: total US stock market, daily", "sub": "Ken French data, Jul 1926 - Oct 2026 · record highs use an estimated price without dividends"}, {"t": "Parts 3-4: S&P 500 monthly average prices", "sub": "Shiller data through Dec 2026 · day-to-day drops were bigger", "color": "blue"}, {"t": "Taxes and fees are left out", "sub": "Starting every day or month means the periods overlap", "color": "red"}],
      note="not a prediction, just a check on the past", marks=[ul("item1", "US stock indexes", "S&P 500"), ul("item2", "Taxes and fees", "Taxes and fees", "red")])
    a("s15", "board", "So. It's at the top, it might dip, it's too expensive. Three reasons people wait, and all three failed. The one that passed was stepping aside when the trend breaks. So is it too late to buy? The data says staying out just because it's expensive earned less. It also says people who bought at prices like these had to sit through a rough decade. What's making you hesitate right now? Tell me in the comments, and I'll test it next.",
      title="Too late to buy stocks? The scorecard", rows=[{"rule": "Buy at the top, get stuck", "verdict": "fail", "note": "Down after 1 year: 24% vs 25% on any day"}, {"rule": "Wait for the dip, then buy", "verdict": "fail", "note": "Waiting for -10% was cheaper only 42% of the time"}, {"rule": "Step aside below the 10-month", "verdict": "pass", "note": "Worst drop -49% → -19% · lags in good years"}, {"rule": "Stay out when it's expensive", "verdict": "fail", "note": "44x → 10x · but above 35 meant a rough decade"}],
      cta=[{"t": "Expensive ≠ about to fall", "color": "yellow"}, {"t": "What's making you hesitate? Tell me below", "color": "green"}],
      disclaimer=["Not investment advice. Past results do not guarantee future returns.", "Data: Ken French US market Jul 1926 - Oct 2026 · Shiller S&P 500 1881 - Dec 2026 · no taxes or fees"], marks=[ul("row2", "stepping aside", "10-month", "red"), ul("cta0", "earned less", "Expensive", "red"), ul("cta1", "Tell me", "Tell me below")])
    return {"style": "note", "lang": "en", "ep": "L4", "series": "Too late to buy stocks?", "scenes": S,
      "thumb": {"lines": [{"t": "Too expensive?", "size": 150}, {"t": "44x → 10x", "size": 210, "color": "yellow"}, {"t": "Is it too late to buy?", "size": 110}], "chips": [["4 beliefs", "blue"], ["100 years tested", "red"]]},
      "meta": {"title": "Is it too late to buy stocks? All-time highs, waiting for a dip, CAPE: 100 years of data",
               "tags": ["is it too late to buy stocks", "S&P 500", "all time high", "wait for the dip", "buy the dip", "CAPE ratio", "stock market overvalued", "10 month moving average", "backtest", "Kevin's Data Lab"]}}

for s in (ko(), en()):
    for sc in s["scenes"]:
        for m in sc.get("marks", []):
            assert m["at_word"] in sc["vo"], (s["lang"], sc["id"], m["at_word"])
    json.dump(s, open(os.path.join(D, s["lang"] + ".json"), "w"), ensure_ascii=False, indent=1)
    print(s["lang"], len(s["scenes"]), "장면", sum(len(x["vo"]) for x in s["scenes"]), "글자")
