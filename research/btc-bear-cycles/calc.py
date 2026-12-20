"""비트코인 하락장은 고점에서 몇 %까지, 며칠 동안 빠졌나? 사이클 고점 → 저점 → 고점 회복.
데이터: Coinbase BTC-USD 일봉(2015-07~). 사이클 고점은 직전 최고가를 크게 넘은 큰 고점(2017-12, 2021-11, 2025-10)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import pandas as pd, prices as P
px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")
for a, b in [("2017-06-01", "2018-06-01"), ("2021-06-01", "2022-01-01"), ("2025-06-01", "2026-01-01")]:
    pk = px[a:b].idxmax(); P0 = px[pk]
    after = px[pk:]; nxt = after[after > P0]
    seg = after[:nxt.index[0]] if len(nxt) else after
    tr = seg.idxmin()
    rec = f"{(nxt.index[0]-tr).days}일 뒤 회복" if len(nxt) else "아직 미회복"
    print(f"고점 {pk.date()} ${P0:,.0f} → 저점 {tr.date()} ${seg.min():,.0f} ({seg.min()/P0-1:.0%}, {(tr-pk).days}일) → {rec}")
print(f"현재 {px.index[-1].date()} ${px.iloc[-1]:,.0f}, 마지막 고점 대비 {px.iloc[-1]/px['2025'].max()-1:.0%}")
