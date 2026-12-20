"""반감기 뒤 1년, 비트코인은 매번 올랐나? 반감기 날 종가 대비 +90/+180/+365/+540일 배수, 그리고 반감기 전 1년.
데이터: Coinbase BTC-USD 일봉(2015-07~) → 2016·2020·2024 반감기. (2012 반감기는 Coinbase 이전이라 빠짐)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import pandas as pd, prices as P
px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")
for d in ["2016-07-09", "2020-05-11", "2024-04-20"]:
    t = pd.Timestamp(d); p0 = px.asof(t)
    row = [f"{d}: 반감기 날 ${p0:,.0f}"]
    row.append(f"직전 1년 {p0/px.asof(t-pd.Timedelta(days=365)):.2f}배")
    for h in (90, 180, 365, 540):
        tt = t + pd.Timedelta(days=h)
        row.append(f"+{h}일 {px.asof(tt)/p0:.2f}배" if tt <= px.index[-1] else f"+{h}일 (아직)")
    seg = px[t:t + pd.Timedelta(days=730)]
    row.append(f"2년 안 고점 {seg.idxmax().date()} ({(seg.idxmax()-t).days}일 뒤, {seg.max()/p0:.1f}배)")
    print(" | ".join(row))
