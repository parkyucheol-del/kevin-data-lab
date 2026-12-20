"""주식 80% + 비트코인 20%를 섞으면? 매달 초 80/20으로 리밸런싱. 비트코인 몫은 그냥 보유 vs 200일선 규칙(아래면 현금).
주식 = S&P500 배당 포함 월 수익(Shiller 월평균 가격 기반), 현금 = Ken French RF, BTC = Coinbase 일봉→월 수익. 비용 미반영. 2017-01~."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
sp = P.cache("shiller", P.shiller_monthly); px = sp.SP500.astype(float); dv = sp.Dividend.astype(float).ffill()
stk = ((px + dv / 12) / px.shift(1) - 1)
rf = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip")["RF"] / 100
b = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD"); br = b.pct_change().fillna(0); ma = b.rolling(200).mean()
pos = (b > ma).astype(float).where(b.index.weekday == 0).ffill().shift(1).fillna(0)
Mo = lambda s: (1 + s).resample("MS").prod() - 1
pos_m = pos.resample("MS").mean()
X = pd.DataFrame({"stk": stk, "rf": rf.reindex(stk.index).ffill(), "btc": Mo(br), "brk": Mo(pos * br), "pos": pos_m}).dropna().loc["2017-01":]
X["brk"] = X.brk + (1 - X.pos) * X.rf
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 12; yr = (1 + r).groupby(r.index.year).prod() - 1
    return f"연 {eq.iloc[-1]**(1/y)-1:+.1%}, MDD {(eq/eq.cummax()-1).min():.0%}, 최악의 해 {yr.min():+.0%}"
print(f"기간 {X.index[0]:%Y-%m}~{X.index[-1]:%Y-%m}")
print("주식 100%:", st(X.stk))
print("주식 80 + BTC 20 (보유):", st(0.8 * X.stk + 0.2 * X.btc))
print("주식 80 + BTC 20 (200일 규칙):", st(0.8 * X.stk + 0.2 * X.brk))
print("주식 95 + BTC 5 (보유):", st(0.95 * X.stk + 0.05 * X.btc))
for a in ("2017", "2022"):
    Y = X.loc[a:]; print(f"{a}~: 주식100 {st(Y.stk)} | 80/20 규칙 {st(0.8*Y.stk+0.2*Y.brk)}")
