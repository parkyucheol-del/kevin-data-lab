"""'가장 강한 코인으로 갈아타기'는 통할까? BTC·ETH·SOL 중 90일 수익률 1위를 매달 초 보유 vs BTC 보유 vs 셋 균등.
규칙은 미리 고정, 전날 종가 신호, 편도 0.25% 비용. 2022-01 이전 = '과거(학습)', 이후 = '검증'.
데이터: Coinbase 일봉 BTC-USD(2015-07~), ETH-USD(2016-05~), SOL-USD(2021-06~). SOL 상장 전에는 있는 코인끼리만."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
px = pd.concat({c: P.cache(f"cb_{c}-USD", P.coinbase_daily, f"{c}-USD", "2016-05-18" if c == "ETH" else ("2021-06-01" if c == "SOL" else "2015-07-20"))
                for c in ("BTC", "ETH", "SOL")}, axis=1).loc["2016-09-01":]
ret = px.pct_change(); m90 = (px / px.shift(90) - 1).shift(1)
first = px.groupby(px.index.to_period("M")).head(1).index
w_top = pd.DataFrame(0.0, index=px.index, columns=px.columns)
for t in first:
    s = m90.loc[t].dropna()
    if len(s): w_top.loc[t, s.idxmax()] = 1.0
w_top.loc[~w_top.index.isin(first)] = np.nan; w_top = w_top.ffill().fillna(0)
w_eq = px.notna().div(px.notna().sum(axis=1), axis=0); w_eq.loc[~w_eq.index.isin(first)] = np.nan; w_eq = w_eq.ffill().fillna(0)
def run(w):
    w = w.shift(1).fillna(0); g = (w * ret.fillna(0)).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * 0.0025
    return g
def st(g):
    eq = (1 + g).cumprod(); y = len(g) / 365.25
    return f"연 {eq.iloc[-1]**(1/y)-1:+.0%}, MDD {(eq/eq.cummax()-1).min():.0%}"
btc = ret.BTC.fillna(0)
for lab, g in [("BTC 보유", btc), ("셋 균등(월초)", run(w_eq)), ("90일 1위로 갈아타기", run(w_top))]:
    print(f"{lab}: 과거 2016-09~2021 {st(g[:'2021'])} | 검증 2022~ {st(g['2022':])}")
