"""비싸게(CAPE 높을 때) 사면 다음 10년 수익이 낮나? CAPE 구간별 다음 10년 실질 연수익(배당 포함, 물가 반영).
데이터: Shiller S&P500 월간(datahub: Real Price, Real Dividend, PE10), 1881~. 겹치는 10년 표본이라 독립 표본 수는 적음."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
sp = P.cache("shiller", P.shiller_monthly)
rp = sp["Real Price"].astype(float); rd = sp["Real Dividend"].astype(float).ffill().fillna(0)
rtr = ((rp + rd / 12) / rp.shift(1)).fillna(1).cumprod()
cape = pd.to_numeric(sp.PE10, errors="coerce")
f10 = (rtr.shift(-120) / rtr) ** 0.1 - 1
d = pd.DataFrame({"cape": cape, "f10": f10}).dropna()
for lo, hi in [(0, 10), (10, 15), (15, 20), (20, 25), (25, 30), (30, 35), (35, 99)]:
    s = d[(d.cape >= lo) & (d.cape < hi)].f10
    if len(s): print(f"CAPE {lo}~{hi if hi<99 else ''}: {len(s)}개월, 다음 10년 실질 연수익 중앙값 {s.median():+.1%} (하위10% {s.quantile(.1):+.1%}, 상위10% {s.quantile(.9):+.1%}), 마이너스 비율 {(s<0).mean():.0%}")
print(f"상관계수 {d.cape.corr(d.f10):.2f}, 기간 {d.index[0]:%Y-%m}~{d.index[-1]:%Y-%m}(10년 뒤가 있는 달까지)")
print(f"현재 CAPE {cape.dropna().iloc[-1]:.1f} ({cape.dropna().index[-1]:%Y-%m})")
