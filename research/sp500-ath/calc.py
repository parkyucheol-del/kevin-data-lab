"""사상 최고가에서 사면 물린다? — Shiller S&P500 월간(월평균 가격·배당, 1871~).
월평균 지수가 그때까지의 최고치를 넘은 달에 산 경우 vs 아무 달에나 산 경우, 1·3·5년 뒤 총수익(배당 포함)과 손실 비율."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
sp = P.cache("shiller", P.shiller_monthly)
px = sp.SP500.astype(float); dv = sp.Dividend.astype(float).ffill()
tr = ((px + dv / 12) / px.shift(1)).fillna(1.0); idx = tr.cumprod()
ath = px >= px.cummax()
for a in ["1950", "1990", "2010"]:
    print(f"== {a}~{px.index[-1]:%Y-%m}")
    for h in [12, 36, 60]:
        fwd = idx.shift(-h) / idx - 1
        d = pd.DataFrame({"f": fwd, "ath": ath}).loc[a:].dropna()
        A, N = d[d.ath].f, d.f
        print(f"{h//12}년 뒤: 최고가 달 {len(A)}번 평균 {A.mean():+.1%} 중앙 {A.median():+.1%} 손실 {(A<0).mean():.0%} | 아무 달 {len(N)}번 평균 {N.mean():+.1%} 중앙 {N.median():+.1%} 손실 {(N<0).mean():.0%}")
print(f"최고가 달 비율(1950~): {ath.loc['1950':].mean():.0%}")
big = []
for t in ath[ath].loc["1950":].index:                    # 최고가에서 산 뒤 최악의 경우: 5년 안 최대 하락
    w = idx.loc[t:t + pd.DateOffset(years=5)]
    big.append(((w / idx.loc[t]).min() - 1, t))
big.sort(); print("최고가 매수 후 5년 안 최대 하락, 나쁜 순 3개:", ", ".join(f"{t:%Y-%m} {v:+.0%}" for v, t in big[:3]))
print(f"최근 {px.index[-1]:%Y-%m}: 월평균 {px.iloc[-1]:,.0f}, 이전 최고 대비 {px.iloc[-1]/px.iloc[:-1].max()-1:+.1%}")
