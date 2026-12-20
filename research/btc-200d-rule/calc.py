"""비트코인 200일 평균 규칙: 종가 > 200일 단순이동평균이면 보유, 아니면 현금(이자 0).
매주 월요일 종가로 판정 → 다음 날부터 적용(룩어헤드 없음). 편도 비용 0.25% 옵션.
데이터: Coinbase BTC-USD 일봉(2015-07~). 실행: python3 calc.py"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P

px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")
r = px.pct_change().fillna(0); ma = px.rolling(200).mean()
sig = (px > ma).astype(float)
pos = sig.where(sig.index.weekday == 0).ffill().shift(1).fillna(0)
pos[ma.isna().shift(1, fill_value=True)] = 0

def stats(rr, w=None):
    eq = (1 + rr).cumprod(); y = (rr.index[-1] - rr.index[0]).days / 365.25
    return eq.iloc[-1], eq.iloc[-1] ** (1 / y) - 1, (eq / eq.cummax() - 1).min()

for start in ["2016-03-01", "2018-01-01", "2022-01-01"]:
    for cost in (0.0, 0.0025):
        p = pos[start:]; rr = r[start:]
        rule = p * rr - p.diff().abs().fillna(0) * cost
        m1, c1, d1 = stats(rr); m2, c2, d2 = stats(rule)
        sw = int((p.diff().abs() > 0).sum())
        print(f"{start}~{px.index[-1].date()} 비용{cost:.2%}: 보유 {m1:.2f}배(연 {c1:+.1%}, MDD {d1:.0%}) | 규칙 {m2:.2f}배(연 {c2:+.1%}, MDD {d2:.0%}) | 투자비중 {p.mean():.0%} | 전환 {sw}회")
for y in (2018, 2022):
    a = r[str(y)]; w = pos[str(y)]
    print(f"{y}년: 보유 {(1+a).prod()-1:+.0%} / 규칙 {(1+a*w).prod()-1:+.0%}")
print(f"현재({px.index[-1].date()}): 종가 {px.iloc[-1]:,.0f}, 200일선 {ma.iloc[-1]:,.0f} ({px.iloc[-1]/ma.iloc[-1]-1:+.1%}), 규칙 {'보유' if pos.iloc[-1] else '현금'}")
