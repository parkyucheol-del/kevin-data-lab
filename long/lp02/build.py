"""LP02 spec 생성: python3 long/lp02/build.py -> ko.json, en.json (숫자는 data.md).
다시 만들면 engine/sync_marks.py도 다시 돌린다(목소리 단어 시각)."""
import json, os, csv
D = os.path.dirname(os.path.abspath(__file__))
G = list(csv.reader(open(os.path.join(D, "growth.csv"))))[1:]
X = [g[0][:7].replace("-", ".") for g in G]; HO = [float(g[1]) for g in G]; RU = [float(g[2]) for g in G]
def b(label, v, color, disp): return {"label": label, "value": abs(v), "color": color, "display": disp, "prefix": disp[0] if disp[0] in "+-" else "", "suffix": "".join(ch for ch in disp if ch not in "+-.0123456789"), "decimals": len(disp.split(".")[1].rstrip("%x배")) if "." in disp else 0}
def ci(tg, w, word=None, color=None):
    # 문장 속 단어는 동그라미가 옆 글자를 덮어서 밑줄로 (훅만 동그라미)
    if word and tg != "lines0": return {"type": "underline", "target": tg, "at_word": w, "word": word, "color": color or "red"}
    return {"type": "circle", "target": tg, "at_word": w, **({"word": word} if word else {}), **({"color": color} if color else {})}
def ul(tg, w, word=None, color="blue"): return {**ci(tg, w, word, color), "type": "underline"}
def nt(t, x, y, w, color="red", rot=-4, size=80, maxw=480): return {"type": "note", "t": t, "x": x, "y": y, "at_word": w, "color": color, "rot": rot, "size": size, "maxw": maxw}

def ko():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "비트코인이 육십사 퍼센트 폭락한 해, 본전을 지킨 규칙이 있어요. 공포에 사기, 나눠 사기, 반감기, 이백일선. 사람들이 믿는 네 가지 방법 중에 어떤 걸까요? 끝까지 보시면, 지금 두 방법이 정반대로 말하고 있다는 것도 알게 돼요.",
      chapter="인트로", y=300, lines=[{"t": "비트코인이  -64%  폭락한 해", "size": 96}], big={"text": "본전 지킨 규칙 하나", "color": "yellow", "size": 170},
      captions=["사람들이 믿는 방법 4가지 중 어떤 걸까?"], chips=[["공포에 사기", "blue"], ["나눠 사기", "blue"], ["반감기", "blue"], ["200일선", "blue"]], chip_at=[1.49, 1.84, 2.11, 2.35], cap_at=0.3,
      marks=[ci("lines0", "폭락", "-64%"), nt("넷 중에 뭘까?", 1560, 985, "어떤 걸까", "blue")])
    a("c1", "chapter", "첫 번째 후보, 남들이 겁낼 때 사라. 공포탐욕지수가 이십 이하로 떨어진 날마다, 비트코인을 샀다고 해볼게요.",
      chapter="1부 · 공포에 사기", num="1부", title="남들이 겁낼 때 사라?", sub="공포탐욕지수 20 이하(극단 공포)인 날 매수", marks=[ul("sub", "이십 이하", "20 이하")])
    a("s2", "bars", "이천십팔년부터 그런 날이 사백육십칠 일 있었어요. 일 년 뒤 수익은 보통 삼십삼 퍼센트. 나쁘지 않죠? 그런데 아무 날이나 샀어도 삼십구 퍼센트였어요. 용기 내서 산 보람이 없었던 거예요.",
      title="공포에 산 날, 1년 뒤 수익은?", sub="1년 뒤 수익 중앙값 · 극단 공포 467일(2018~) 중 1년이 지난 323일",
      bars=[b("극단 공포에\n산 날", 33.1, "red", "+33.1%"), b("아무 날이나\n산 날", 38.9, "blue", "+38.9%")], result="아무 날이나 산 게 조금 더 나았어요", result_color="yellow", detail="1년 뒤 플러스였던 비율도 59% vs 64%",
      marks=[ci("value0", "삼십삼"), ci("value1", "삼십구"), nt("용기값은 0원", 1590, 560, "용기", "blue", 5)])
    a("s3", "bullets", "게다가 같은 공포라도 언제냐에 따라 완전히 갈렸어요. 이천이십년 공포에 샀다면 일 년 뒤 칠백칠십 퍼센트. 그런데 이천이십일년과 이천이십오년 공포에 샀다면, 둘 다 마이너스 삼십이 퍼센트였어요. 공포가 곧 바닥은 아니었던 거죠.",
      title="같은 공포, 1년 뒤는 제각각", items=[{"t": "2020년 공포에 샀다면 → +770%", "color": "green"}, {"t": "2021년 공포에 샀다면 → -32%", "color": "red"}, {"t": "2022년 공포에 샀다면 → -5%", "color": "orange"}, {"t": "2025년 공포에 샀다면 → -32%", "color": "red"}],
      note="서로 떨어진 공포 시기는 17번뿐이라 운도 커요", marks=[ul("item0", "칠백칠십", "+770%", "green"), ci("item1", "이천이십일년", "-32%"), ci("item3", "마이너스", "-32%")])
    a("st1", "stamp", "공포에 사면 더 번다... 실패입니다.", verdict="fail", strategy="극단적 공포에 사면 더 번다", reason="1년 뒤 +33.1% vs 아무 날 +38.9%")
    a("c2", "chapter", "그럼 언제 살지 고민하지 말고, 나눠 사면 어떨까요? 같은 돈을 한 번에 다 넣기와, 열두 달에 나눠 넣기를 붙여 봤어요.",
      chapter="2부 · 나눠 사기", num="2부", title="모르겠으면 나눠 사라?", sub="목돈을 한 번에 vs 12개월에 나눠서", marks=[ul("sub", "열두 달", "12개월에 나눠서")])
    a("s4", "dots", "시작하는 달을 한 달씩 옮겨 가며 백이십오 번 돌렸어요. 결과는, 한 번에 산 쪽이 육십칠 퍼센트 이겼어요. 세 번 중 두 번이에요. 나눠 사는 동안 가격이 먼저 올라가 버린 경우가 많았던 거죠.",
      title="1년 뒤, 누가 더 벌었을까?", sub="비트코인 2015~2026 · 시작 달을 옮겨 가며 125번 · 파랑 = 한 번에 산 쪽 승", red=33, good_color="blue", bad_color="orange",
      result="67%는 한 번에 산 쪽이 이겼어요", result_color="yellow", detail="125번 중 84번 · 나눠 산 쪽은 41번", marks=[ci("result", "육십칠", "67%"), nt("3번 중 2번!", 1590, 1000, "세 번 중", "blue")])
    a("s5", "bars", "그런데 나머지 한 번이 무서워요. 이천이십일년 십일월, 고점에서 한 번에 넣었다면 일 년 뒤 마이너스 육십칠 퍼센트. 나눠 샀다면 마이너스 삼십오 퍼센트. 이천십팔년 고점도 비슷했어요. 나눠 사기는 더 버는 방법이 아니라, 덜 다치는 방법이에요.",
      title="하필 고점에서 시작했다면?", sub="시작하고 1년 뒤 손실", bars=[b("2021년 11월\n한 번에", 66.6, "red", "-66.6%"), b("2021년 11월\n나눠서", 35.1, "orange", "-35.1%"), b("2018년 1월\n한 번에", 73.4, "red", "-73.4%"), b("2018년 1월\n나눠서", 48.9, "orange", "-48.9%")],
      result="더 버는 방법이 아니라, 덜 다치는 방법", result_color="yellow", detail="이미 목돈이 있을 때의 비교 · 월급을 모아 사는 건 다른 얘기예요", marks=[ci("value0", "육십칠"), ci("value1", "삼십오"), ul("result", "덜 다치는", "덜 다치는 방법")])
    a("st2", "stamp", "고점에선 도움이 됐지만, 나눠 사면 더 번다는 말은... 실패입니다.", verdict="fail", strategy="나눠 사면 더 번다", reason="125번 중 84번은 한 번에 산 쪽이 승 · 대신 고점 손실은 줄어듦")
    a("c3", "chapter", "세 번째는 반감기. 약 사 년마다, 새로 나오는 비트코인이 절반으로 줄어드는 날이에요. 그 뒤엔 매번 오른다는 말, 진짜일까요?",
      chapter="3부 · 반감기", num="3부", title="반감기 뒤엔 매번 오른다?", sub="약 4년마다, 새로 나오는 비트코인이 절반으로", marks=[ul("sub", "절반", "절반")])
    a("s6", "bars", "드디어 맞는 말이 나왔어요. 반감기 날 사서 일 년 뒤, 이천십육년엔 삼 점 팔 배, 이천이십년엔 육 점 육 배, 이천이십사년엔 일 점 삼 배. 세 번 다 올랐어요. 그런데 마지막이 유난히 작죠. 아무 날이나 샀을 때 보통이 일 점 칠 배니까, 그보다도 못했어요.",
      title="반감기 날 샀다면, 1년 뒤 몇 배?", sub="1.0배 = 본전 · 아무 날 = 2015년부터 아무 날이나 샀을 때 1년 뒤 중앙값",
      bars=[b("2016년", 3.82, "green", "3.8배"), b("2020년", 6.62, "green", "6.6배"), b("2024년", 1.31, "orange", "1.3배"), b("아무 날", 1.70, "blue", "1.7배")], result="3번 중 3번 올랐어요", result_color="green", detail="하지만 가장 최근은 아무 날보다도 못했어요",
      marks=[ci("value1", "육 점 육"), ci("value2", "일 점 삼"), nt("어라?", 1165, 520, "유난히", "blue", 6, 100), ci("value3", "일 점 칠")])
    a("s7", "bars", "더 큰 함정은 타이밍이에요. 고점은 세 번 다, 반감기 약 일 년 반 뒤에 왔어요. 바로 그 무렵에 샀다면 일 년 뒤, 마이너스 칠십삼, 마이너스 육십팔, 마이너스 이십구 퍼센트. 같은 반감기라도, 늦게 산 사람은 세 번 다 잃었어요.",
      title="그런데, 1년 반 뒤에 샀다면?", sub="반감기 540일째에 사서 1년 뒤 손실 · 실제 고점은 525~546일째", bars=[b("2016년\n반감기", 73, "red", "-73%"), b("2020년\n반감기", 68, "red", "-68%"), b("2024년\n반감기", 29, "red", "-29%")],
      result="늦게 산 사람은 3번 다 잃었어요", result_color="red", detail="2024년 반감기는 벌써 982일 전 (2026.12.28 기준)", marks=[ci("value0", "칠십삼"), ci("value1", "육십팔"), ci("value2", "이십구"), ul("detail", "늦게 산", "982일 전")])
    a("st3", "stamp", "겨우 세 번뿐이라 조심해야 하지만, 반감기 뒤 일 년은 오른다... 통과입니다.", verdict="pass", strategy="반감기 뒤 1년은 오른다", reason="3번 중 3번 상승 · 단, 표본이 3번뿐이고 최근엔 1.3배로 작아짐")
    a("c4", "chapter", "마지막, 이백일선. 가격이 지난 이백 일 평균보다 위에 있으면 들고, 아래로 깨지면 현금으로 빠지는 규칙이에요. 일주일에 한 번만 확인해요.",
      chapter="4부 · 200일선", num="4부", title="200일선이 깨지면 피하라?", sub="200일 평균 위 = 보유 · 아래 = 현금 · 매주 월요일 확인", marks=[ul("sub", "현금으로", "아래 = 현금", "red")])
    a("s8", "bars", "맨 처음에 말한 규칙이 바로 이거예요. 이천이십이년, 들고 있던 사람은 마이너스 육십사 퍼센트. 규칙을 지킨 쪽은 거의 본전. 일 년 대부분을 현금으로 피해 있었거든요. 이천십팔년에도, 올해도, 덜 잃었어요.",
      title="폭락한 해, 얼마나 잃었을까?", sub="보유 = 그냥 들고 있기 · 규칙 = 200일선 규칙 · 2026년은 12월 28일까지",
      bars=[b("2018년\n보유", 73.4, "red", "-73%"), b("2018년\n규칙", 51.8, "green", "-52%"), b("2022년\n보유", 64.2, "red", "-64%"), b("2022년\n규칙", 0.5, "green", "+0.5%"), b("2026년\n보유", 45.0, "red", "-45%"), b("2026년\n규칙", 17.9, "green", "-18%")],
      result="폭락한 세 해 모두 덜 잃었어요", result_color="green", marks=[ci("value2", "육십사"), ci("value3", "거의 본전"), ul("result", "올해도", "덜 잃었어요")])
    a("s9", "line", "이천십팔년 초에 백만 원을 넣었다면, 그냥 들고 있었을 때 지금 약 삼백사십칠만 원. 규칙대로 했다면 약 사백칠십칠만 원이에요. 여기까지만 보면, 완벽한 규칙 같죠?",
      title="2018년 초에 100만 원을 넣었다면", sub="단위: 만 원(로그 눈금) · 세금·수수료 미반영 · 수수료 0.25%씩 내면 규칙은 약 442만 원", x=X, log=True, ticks=[50, 100, 200, 500, 1000, 2000], tick_fmt="{v:,.0f}", ymin=15, ymax=3500, xn=9,
      series=[{"label": "200일선 규칙", "color": "green", "values": [round(v * 100, 1) for v in RU], "end": "약 477만 원"}, {"label": "그냥 보유", "color": "orange", "values": [round(v * 100, 1) for v in HO], "end": "약 347만 원"}],
      marks=[nt("완벽한데...?", 1690, 420, "완벽한", "blue", -5, 76, 330)], result="보유 347만 원 vs 규칙 477만 원", result_color="yellow")
    a("s10", "bars", "그런데 반전이 있어요. 해마다 따져 보니, 이 규칙은 아홉 해 중 여섯 해를 그냥 들고 있는 것보다 못했어요. 이천이십년엔 삼백오 퍼센트 대 백칠십구 퍼센트. 이천이십사년엔 백이십일 대 오십팔. 이긴 건 딱 세 해, 전부 폭락한 해였어요.",
      title="오르는 해엔? 9년 중 6년은 졌어요", sub="2018~2026년 해마다 비교 · 오른 해 중 세 번",
      bars=[b("2020년\n보유", 304.6, "orange", "+305%"), b("2020년\n규칙", 179.0, "green", "+179%"), b("2023년\n보유", 155.8, "orange", "+156%"), b("2023년\n규칙", 82.8, "green", "+83%"), b("2024년\n보유", 120.8, "orange", "+121%"), b("2024년\n규칙", 58.1, "green", "+58%")],
      result="이긴 건 3년뿐, 전부 폭락한 해", result_color="red", detail="규칙이 진 해: 2019 · 2020 · 2021 · 2023 · 2024 · 2025", marks=[ul("title", "아홉 해", "9년 중 6년"), ci("value0", "삼백오"), ci("value4", "백이십일"), ul("result", "딱 세 해", "3년뿐", "red")])
    a("s11", "bullets", "대가는 더 있어요. 규칙을 지켜도 고점에서 육십사 퍼센트까지 빠진 적이 있고, 새로 들어간 열다섯 번 중 이익은 여섯 번뿐이었어요. 두 달 전만 해도, 전체 수익은 그냥 보유와 거의 같았고요. 며칠 선을 쓰느냐에 따라서도 결과가 달라져요.",
      title="200일선 규칙의 대가", items=[{"t": "규칙을 지켜도 최대 -64% (보유는 -81%)", "color": "red"}, {"t": "새로 들어간 15번 중 이익은 6번뿐", "color": "red"}, {"t": "두 달 전(11월 1일)까지는 5.6배 vs 5.8배로 비슷", "color": "orange"}, {"t": "100일선으로 바꾸면 2022년은 -27%", "color": "orange"}],
      note="더 버는 엔진보다는, 브레이크에 가까워요", marks=[ci("item0", "육십사", "-64%"), ul("item1", "여섯 번", "6번뿐", "red"), ul("item2", "거의 같았", "5.6배 vs 5.8배")])
    a("st4", "stamp", "많이 버는 엔진이 아니라, 크게 잃지 않는 브레이크. 이백일선이 깨지면 피하라... 통과입니다.", verdict="pass", strategy="200일선이 깨지면 피하라", reason="2018년~ 3.5배 → 4.8배 · 최대 하락 -81% → -64%")
    a("s12", "bullets", "자, 이제 가장 큰 반전이에요. 이 영상을 만든 십이월 이십팔일, 공포지수는 십삼. 첫 번째 방법은 사라고 해요. 그런데 가격은 이백일선보다 이십구 퍼센트 아래. 네 번째 방법은 피하라고 해요. 우연이 아니에요. 극단 공포였던 날의 구십오 퍼센트가, 이백일선 아래였거든요. 두 방법은 거의 항상 반대로 말하고 있었어요.",
      chapter="5부 · 가장 큰 반전", title="지금, 두 방법이 정반대로 말해요", items=[{"t": "공포지수 13 → \"공포에 사라\"", "sub": "극단 공포(20 이하) · 2026년 12월 28일", "color": "green"}, {"t": "200일선보다 29% 아래 → \"피하라\"", "sub": "가격 48,148달러 · 200일 평균 68,244달러", "color": "red"}, {"t": "극단 공포 467일 중 95%가 200일선 아래", "sub": "442일 · 두 방법은 거의 항상 반대로 말해요", "color": "blue"}],
      note="둘 다 따를 수는 없어요", marks=[ci("item0", "십삼", "13"), ci("item1", "이십구", "29% 아래"), ci("item2", "구십오", "95%", "blue")])
    a("s13", "bars", "그럼 이백일선 위에서 사면 더 벌었을까요? 위에서 산 날은 일 년 뒤 보통 삼십육 퍼센트. 아래에서 산 날은 사십 퍼센트. 거의 차이가 없어요. 통과한 이백일선조차, 언제 살지는 못 맞힌 거예요. 도움이 된 건 사는 순간이 아니라, 깨지면 빠져나오는 규칙이었어요.",
      title="그럼 200일선 위에서 사면 더 벌까?", sub="사서 1년 들고 있었을 때 수익 중앙값 · 2018~2025년에 산 날", bars=[b("200일선 위\n1,620일", 36.3, "green", "+36.3%"), b("200일선 아래\n1,264일", 40.0, "orange", "+40.0%"), b("아무 날\n2,884일", 38.9, "blue", "+38.9%")],
      result="200일선도 '언제 살까'는 못 맞혔어요", result_color="yellow", detail="차이를 만든 건, 깨지면 빠져나오는 규칙", marks=[ci("value0", "삼십육"), ci("value1", "사십 퍼센트"), ul("detail", "빠져나오는", "깨지면 빠져나오는 규칙", "red")])
    a("s14", "bullets", "참고로 비트코인 가격은 코인베이스 공개 시세, 이천십오년부터예요. 겨우 십일 년이라 앞으로도 똑같을 거라는 보장은 없고, 세금과 수수료는 빼고 계산했어요.",
      chapter="정리", title="참고: 이렇게 검증했어요", items=[{"t": "비트코인: Coinbase 공개 일봉", "sub": "2015년 7월 ~ 2026년 12월 28일"}, {"t": "공포탐욕지수: alternative.me", "sub": "2018년 2월 ~ · 매일 계산이라 기간이 서로 겹쳐요", "color": "blue"}, {"t": "세금·수수료는 빼고 계산", "sub": "자주 사고파는 규칙일수록 실제론 더 불리해요", "color": "red"}],
      note="예측이 아니라, 지나간 데이터로 확인하는 검증입니다", marks=[ul("item2", "세금과", "세금·수수료", "red")])
    a("s15", "board", "정리할게요. 공포에 사기와 나눠 사기는 실패. 반감기와 이백일선은 통과. 폭락한 해에 본전을 지킨 건, 이백일선이었어요. 그래서, 언제 사야 할까요? 완벽하게 살 때를 알려 준 방법은 없었어요. 차이를 만든 건 사는 날이 아니라, 깨질 때 피하는 규칙이었어요. 여러분이 믿는 방법은 뭔가요? 댓글로 남겨 주시면 다음에 검증해 볼게요.",
      title="비트코인 매수법 4가지 판정표", rows=[{"rule": "극단적 공포에 사면 더 번다", "verdict": "fail", "note": "1년 뒤 +33.1% < 아무 날 +38.9%"}, {"rule": "나눠 사면 더 번다", "verdict": "fail", "note": "67%는 한 번에 산 쪽이 승 · 고점에선 덜 다침"}, {"rule": "반감기 뒤 1년은 오른다", "verdict": "pass", "note": "3번 중 3번 · 표본이 3번뿐, 1년 반 뒤엔 손실"}, {"rule": "200일선이 깨지면 피하라", "verdict": "pass", "note": "2022년 -64% → +0.5% · 오르는 해엔 뒤처짐"}],
      cta=[{"t": "언제 살까? 보다, 언제 피할까?", "color": "yellow"}, {"t": "여러분이 믿는 방법은? 댓글로 남겨 주세요", "color": "green"}],
      disclaimer=["투자 권유가 아닙니다. 과거 결과는 미래를 보장하지 않습니다.", "데이터: Coinbase BTC-USD 2015.7~2026.12 · 공포탐욕지수 alternative.me 2018.2~ · 단기금리 FRED · 세금·수수료 미반영"], marks=[ul("row3", "이백일선이었어요", "200일선", "red"), ul("cta0", "깨질 때", "언제 피할까?", "red"), ul("cta1", "댓글로", "댓글로")])
    return {"style": "note", "lang": "ko", "ep": "L2", "series": "비트코인, 언제 사야 할까", "scenes": S,
      "thumb": {"lines": [{"t": "비트코인 -64%", "size": 185}, {"t": "이 규칙은 본전", "size": 185, "color": "yellow"}, {"t": "언제 사야 할까?", "size": 110}], "chips": [["매수법 4가지", "blue"], ["전부 검증", "red"]]},
      "meta": {"title": "비트코인 언제 사야 할까? 공포에 사기·나눠 사기·반감기·200일선, 4가지 다 검증했습니다",
               "tags": ["비트코인", "비트코인 언제 사야", "공포탐욕지수", "적립식 거치식", "비트코인 반감기", "200일선", "비트코인 투자", "코인 투자", "데이터분석", "케빈의투자검증소"]}}

def en():
    S = []
    def a(id, type, vo, **k): S.append({"id": id, "type": type, **k, "vo": vo})
    a("s1", "hook", "Bitcoin crashed 64 percent that year, and one rule broke even. Buying the fear, spreading it out, the halving, or the 200-day average. Which of these four popular methods was it? Stick around, because right now, two of them are saying the exact opposite.",
      chapter="Intro", y=300, lines=[{"t": "The year Bitcoin crashed  -64%", "size": 96}], big={"text": "one rule broke even", "color": "yellow", "size": 170}, captions=["Which of these 4 popular methods was it?"],
      chips=[["Buy the fear", "blue"], ["Spread it out", "blue"], ["The halving", "blue"], ["200-day average", "blue"]], chip_at=[1.51, 1.84, 2.18, 2.49], cap_at=0.3, marks=[ci("lines0", "64 percent", "-64%"), nt("which one?", 1600, 985, "Which of these", "blue")])
    a("c1", "chapter", "Candidate number one: buy when others are fearful. Say you bought Bitcoin every day the Fear and Greed Index was at 20 or below.",
      chapter="Part 1 · Buy the fear", num="Part 1", title="Buy when others are fearful?", sub="Buy on days the Fear & Greed Index is 20 or below", marks=[ul("sub", "20 or below", "20 or below")])
    a("s2", "bars", "Since 2018, there were 467 days like that. A year later, the typical gain was 33 percent. Not bad, right? But buying on just any day made 39 percent. All that courage, and nothing to show for it.",
      title="Buy extreme fear: one year later?", sub="Median 1-year return · 467 fear days since 2018, 323 of them already a year old",
      bars=[b("Extreme fear\ndays", 33.1, "red", "+33.1%"), b("Any day\nat all", 38.9, "blue", "+38.9%")], result="Buying on any day did slightly better", result_color="yellow", detail="Up a year later: 59% of fear days vs 64% of all days",
      marks=[ci("value0", "33 percent"), ci("value1", "39 percent"), nt("courage bonus: 0", 1590, 560, "courage", "blue", 5)])
    a("s3", "bullets", "And the same fear gave wildly different results. Buy the fear in 2020, and a year later you were up 770 percent. Buy the fear in 2021 or in 2025, and you were down 32 percent both times. Fear did not mean the bottom was in.",
      title="Same fear, very different years", items=[{"t": "Fear in 2020 → +770% a year later", "color": "green"}, {"t": "Fear in 2021 → -32%", "color": "red"}, {"t": "Fear in 2022 → -5%", "color": "orange"}, {"t": "Fear in 2025 → -32%", "color": "red"}],
      note="only 17 separate fear episodes, so luck matters a lot", marks=[ul("item0", "770", "+770%", "green"), ci("item1", "2021", "-32%"), ci("item3", "32 percent", "-32%")])
    a("st1", "stamp", "Buy extreme fear and you'll earn more? Failed.", verdict="fail", strategy="Buying extreme fear earns more", reason="1 year later: +33.1% vs +38.9% on any day")
    a("c2", "chapter", "So why not stop guessing, and just spread it out? I put the same money in all at once, versus over twelve months.",
      chapter="Part 2 · Spread it out", num="Part 2", title="Not sure when? Spread it out?", sub="A lump sum today vs the same money over 12 months", marks=[ul("sub", "twelve months", "12 months")])
    a("s4", "dots", "I ran it 125 times, moving the starting month each time. Buying all at once won 67 percent of the time. That's two out of three. While you were spreading it out, the price had often already run away.",
      title="A year later, who had more?", sub="Bitcoin 2015-2026 · 125 starting months · blue = all at once won", red=33, good_color="blue", bad_color="orange", result="All at once won 67% of the time", result_color="yellow", detail="84 of 125 starts · spreading it out won 41", marks=[ci("result", "67 percent", "67%"), nt("2 out of 3!", 1590, 1000, "two out of three", "blue")])
    a("s5", "bars", "But that other one in three is scary. Go all in at the November 2021 peak, and a year later you're down 67 percent. Spread it out, and you're down 35. The 2018 peak looked similar. So spreading it out isn't a way to earn more. It's a way to get hurt less.",
      title="What if you started at the peak?", sub="Loss one year after starting", bars=[b("Nov 2021\nall at once", 66.6, "red", "-66.6%"), b("Nov 2021\nspread out", 35.1, "orange", "-35.1%"), b("Jan 2018\nall at once", 73.4, "red", "-73.4%"), b("Jan 2018\nspread out", 48.9, "orange", "-48.9%")],
      result="Not a way to earn more. A way to get hurt less.", result_color="yellow", detail="This is about a lump sum you already have, not investing each paycheck", marks=[ci("value0", "67 percent"), ci("value1", "35"), ul("result", "hurt less", "hurt less")])
    a("st2", "stamp", "It helped at the peaks. But spread it out and you'll earn more? Failed.", verdict="fail", strategy="Spreading it out earns more", reason="All at once won 84 of 125 times · but spreading out softened the peaks")
    a("c3", "chapter", "Number three, the halving. About every four years, the supply of new Bitcoin gets cut in half. People say the price always goes up after it. Is that true?",
      chapter="Part 3 · The halving", num="Part 3", title="It always rises after a halving?", sub="About every 4 years, new Bitcoin supply is cut in half", marks=[ul("sub", "cut in half", "cut in half")])
    a("s6", "bars", "Finally, one that holds up. Buy on halving day, and a year later you had 3.8 times your money in 2016, 6.6 times in 2020, and 1.3 times in 2024. Up all three times. But look how small that last one is. A typical day gave you 1.7 times, so the latest halving did worse than that.",
      title="Bought on halving day: 1 year later?", sub="1.0x = break-even · any day = median for buying on any day since 2015",
      bars=[b("2016", 3.82, "green", "3.8x"), b("2020", 6.62, "green", "6.6x"), b("2024", 1.31, "orange", "1.3x"), b("Any day", 1.70, "blue", "1.7x")], result="Up 3 out of 3 times", result_color="green", detail="But the latest one did worse than a typical day",
      marks=[ci("value1", "6.6"), ci("value2", "1.3 times"), nt("wait...", 1165, 520, "look how small", "blue", 6, 100), ci("value3", "1.7 times")])
    a("s7", "bars", "The bigger trap is timing. All three times, the peak came about a year and a half after the halving. Buy around then, and a year later you were down 73 percent, 68 percent, and 29 percent. Same halving. But the late buyers lost all three times.",
      title="But what if you bought 1.5 years later?", sub="Bought 540 days after the halving, loss one year later · actual peaks: day 525 to 546", bars=[b("2016\nhalving", 73, "red", "-73%"), b("2020\nhalving", 68, "red", "-68%"), b("2024\nhalving", 29, "red", "-29%")],
      result="Late buyers lost all 3 times", result_color="red", detail="The 2024 halving was already 982 days ago (as of Dec 28, 2026)", marks=[ci("value0", "73"), ci("value1", "68"), ci("value2", "29"), ul("detail", "late buyers", "982 days ago")])
    a("st3", "stamp", "It's only three times, so be careful. But is Bitcoin up a year after the halving? Passed.", verdict="pass", strategy="Bitcoin is up a year after the halving", reason="3 for 3 · but only 3 samples, and the latest was just 1.3x")
    a("c4", "chapter", "Last one, the 200-day average. Hold while the price is above its average of the last 200 days. When it breaks below, move to cash. You check just once a week.",
      chapter="Part 4 · 200-day average", num="Part 4", title="Step aside below the 200-day?", sub="Above the average = hold · below = cash · checked every Monday", marks=[ul("sub", "move to cash", "below = cash", "red")])
    a("s8", "bars", "And this is the rule from the start of the video. In 2022, holders lost 64 percent. The rule basically broke even, because it sat in cash for almost the whole year. In 2018, and again this year, it also lost less.",
      title="How much did you lose in crash years?", sub="Hold = just holding · Rule = 200-day rule · 2026 is through December 28",
      bars=[b("2018\nhold", 73.4, "red", "-73%"), b("2018\nrule", 51.8, "green", "-52%"), b("2022\nhold", 64.2, "red", "-64%"), b("2022\nrule", 0.5, "green", "+0.5%"), b("2026\nhold", 45.0, "red", "-45%"), b("2026\nrule", 17.9, "green", "-18%")],
      result="It lost less in all three crash years", result_color="green", marks=[ci("value2", "64 percent"), ci("value3", "broke even"), ul("result", "again this year", "lost less")])
    a("s9", "line", "Put in a thousand dollars at the start of 2018. Just hold, and today you have about 3,470 dollars. Follow the rule, and it's about 4,770. So far, it looks like the perfect rule, right?",
      title="$1,000 at the start of 2018", sub="No taxes or fees · log scale · with a 0.25% fee per trade the rule ends near $4,420", x=X, log=True, ticks=[500, 1000, 2000, 5000, 10000, 20000], tick_fmt="${v:,.0f}", ymin=150, ymax=35000, xn=9,
      series=[{"label": "200-day rule", "color": "green", "values": [round(v * 1000) for v in RU], "end": "about $4,770"}, {"label": "Just hold", "color": "orange", "values": [round(v * 1000) for v in HO], "end": "about $3,470"}],
      marks=[nt("perfect...?", 1690, 420, "perfect", "blue", -5, 76, 330)], result="Hold $3,470 vs rule $4,770", result_color="yellow")
    a("s10", "bars", "But here's the twist. Year by year, the rule did worse than just holding in six out of nine years. In 2020, 305 percent for holders, 179 for the rule. In 2024, 121 against 58. It only won three years, and every one of them was a crash.",
      title="In good years? It lost 6 years out of 9", sub="Compared year by year, 2018-2026 · three of the up years shown",
      bars=[b("2020\nhold", 304.6, "orange", "+305%"), b("2020\nrule", 179.0, "green", "+179%"), b("2023\nhold", 155.8, "orange", "+156%"), b("2023\nrule", 82.8, "green", "+83%"), b("2024\nhold", 120.8, "orange", "+121%"), b("2024\nrule", 58.1, "green", "+58%")],
      result="It won only 3 years, all of them crashes", result_color="red", detail="Years the rule fell behind: 2019 · 2020 · 2021 · 2023 · 2024 · 2025", marks=[ul("title", "six out of nine", "6 years out of 9"), ci("value0", "305"), ci("value4", "121"), ul("result", "only won three", "only 3 years", "red")])
    a("s11", "bullets", "And there's more to pay. Even with the rule, you once sat through a 64 percent drop. Out of 15 new entries, only 6 made money. Just two months ago, the total return was almost the same as holding. And the result changes with the length of the average you pick.",
      title="What the 200-day rule costs you", items=[{"t": "Still a -64% worst drop (holding: -81%)", "color": "red"}, {"t": "Only 6 of 15 new entries made money", "color": "red"}, {"t": "Until Nov 1 it was 5.6x vs 5.8x, almost a tie", "color": "orange"}, {"t": "With a 100-day average, 2022 was -27%", "color": "orange"}],
      note="less an engine, more a brake", marks=[ci("item0", "64 percent", "-64%"), ul("item1", "only 6", "Only 6 of 15", "red"), ul("item2", "almost the same", "5.6x vs 5.8x")])
    a("st4", "stamp", "It's not an engine for bigger gains. It's a brake against big losses. Step aside below the 200-day? Passed.", verdict="pass", strategy="Step aside when the 200-day breaks", reason="Since 2018: 3.5x → 4.8x · worst drop -81% → -64%")
    a("s12", "bullets", "Now, the biggest twist. On December 28th, the day I made this video, the fear index was at 13. Method one says buy. But the price was 29 percent below its 200-day average. Method four says stay out. And that's no accident. 95 percent of extreme fear days were below the 200-day average. These two methods have almost always disagreed.",
      chapter="Part 5 · The biggest twist", title="Right now, two methods say the opposite", items=[{"t": "Fear index at 13 → \"buy the fear\"", "sub": "Extreme fear (20 or below) · December 28, 2026", "color": "green"}, {"t": "29% below the 200-day → \"stay out\"", "sub": "Price $48,148 · 200-day average $68,244", "color": "red"}, {"t": "95% of extreme fear days were below the 200-day", "sub": "442 of 467 days · the two almost always disagree", "color": "blue"}],
      note="you can't follow both", marks=[ci("item0", "13", "13"), ci("item1", "29 percent", "29% below"), ci("item2", "95 percent", "95%", "blue")])
    a("s13", "bars", "So does buying above the 200-day average earn more? Bought above it, the typical gain a year later was 36 percent. Bought below it, 40 percent. Hardly any difference. Even the rule that passed couldn't tell you when to buy. What helped wasn't the moment you got in. It was getting out when the line broke.",
      title="Does buying above the 200-day pay more?", sub="Median return after holding one year · days bought 2018-2025", bars=[b("Above\n1,620 days", 36.3, "green", "+36.3%"), b("Below\n1,264 days", 40.0, "orange", "+40.0%"), b("Any day\n2,884 days", 38.9, "blue", "+38.9%")],
      result="Even the 200-day couldn't tell you when to buy", result_color="yellow", detail="What made the difference: getting out when the line broke", marks=[ci("value0", "36 percent"), ci("value1", "40 percent"), ul("detail", "getting out", "getting out when the line broke", "red")])
    a("s14", "bullets", "Quick note on the data. Bitcoin prices are public daily prices from Coinbase, starting in 2015. That's only eleven years, so there's no guarantee it repeats. And taxes and fees are left out.",
      chapter="Wrap-up", title="How I tested this", items=[{"t": "Bitcoin: Coinbase public daily prices", "sub": "July 2015 to December 28, 2026"}, {"t": "Fear & Greed Index: alternative.me", "sub": "Since February 2018 · daily samples, so the periods overlap", "color": "blue"}, {"t": "Taxes and fees are left out", "sub": "The more a rule trades, the worse it looks in real life", "color": "red"}],
      note="not a prediction, just a check on the past", marks=[ul("item2", "taxes and fees", "Taxes and fees", "red")])
    a("s15", "board", "So, buying the fear and spreading it out: failed. The halving and the 200-day average: passed. And the rule that broke even in the crash was the 200-day. So when should you buy Bitcoin? No method could name the perfect day. What made the difference wasn't the day you bought. It was stepping aside when the line broke. Which method do you trust? Tell me in the comments, and I'll test it next.",
      title="4 ways to time Bitcoin: the scorecard", rows=[{"rule": "Buying extreme fear earns more", "verdict": "fail", "note": "1 year later +33.1% < any day +38.9%"}, {"rule": "Spreading it out earns more", "verdict": "fail", "note": "All at once won 67% · but it softens the peaks"}, {"rule": "Up a year after the halving", "verdict": "pass", "note": "3 for 3 · only 3 samples, late buyers lost"}, {"rule": "Step aside below the 200-day", "verdict": "pass", "note": "2022: -64% → +0.5% · lags in good years"}],
      cta=[{"t": "Not \"when to buy\" but \"when to step aside\"", "color": "yellow"}, {"t": "Which method do you trust? Tell me below", "color": "green"}],
      disclaimer=["Not investment advice. Past results do not guarantee future returns.", "Data: Coinbase BTC-USD Jul 2015 - Dec 2026 · Fear & Greed Index alternative.me since Feb 2018 · T-bill rate FRED · no taxes or fees"], marks=[ul("row3", "was the 200-day", "200-day", "red"), ul("cta0", "stepping aside", "when to step aside", "red"), ul("cta1", "Tell me", "Tell me below")])
    return {"style": "note", "lang": "en", "ep": "L2", "series": "When to buy Bitcoin", "scenes": S,
      "thumb": {"lines": [{"t": "Bitcoin -64%", "size": 185}, {"t": "This broke even", "size": 138, "color": "yellow"}, {"t": "When to buy?", "size": 115}], "chips": [["4 buying methods", "blue"], ["tested", "red"]]},
      "meta": {"title": "When should you buy Bitcoin? Fear, DCA, the halving, the 200-day: I tested all 4",
               "tags": ["when to buy bitcoin", "bitcoin", "fear and greed index", "dollar cost averaging", "bitcoin halving", "200 day moving average", "bitcoin strategy", "backtest", "Kevin's Data Lab"]}}

for s in (ko(), en()):
    for sc in s["scenes"]:
        for m in sc.get("marks", []):
            assert m["at_word"] in sc["vo"], (s["lang"], sc["id"], m["at_word"])
    json.dump(s, open(os.path.join(D, s["lang"] + ".json"), "w"), ensure_ascii=False, indent=1)
    print(s["lang"], len(s["scenes"]), "장면", sum(len(x["vo"]) for x in s["scenes"]), "글자")
