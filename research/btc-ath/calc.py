"""비트코인도 최고가 경신 때 사면? — Coinbase BTC-USD 일봉(UTC 종가, 2015-07~).
종가가 그때까지의 최고치를 넘은 날 산 경우 vs 아무 날 산 경우, 90일·1년 뒤 수익과 손실 비율."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
s = P.cache("btc", P.coinbase_daily).asfreq("D").ffill()
ath = s >= s.cummax(); ath.iloc[:30] = False                  # 시작 직후는 빼기
for h in [90, 365]:
    fwd = s.shift(-h) / s - 1; d = pd.DataFrame({"f": fwd, "a": ath}).dropna()
    A, N = d[d.a].f, d.f
    print(f"{h}일 뒤: 최고가 날 {len(A)}번 평균 {A.mean():+.0%} 중앙 {A.median():+.0%} 손실 {(A<0).mean():.0%} | 아무 날 {len(N)}번 평균 {N.mean():+.0%} 중앙 {N.median():+.0%} 손실 {(N<0).mean():.0%}")
    for yr in sorted(set(A.index.year)):
        a = A[A.index.year == yr]; print(f"  {yr}: 최고가 날 {len(a)}번, {h}일 뒤 중앙 {a.median():+.0%}, 손실 {(a<0).mean():.0%}")
last = s[ath].index[-1]
print(f"마지막 최고가 날 {last:%Y-%m-%d} {s[last]:,.0f}달러 / 최근 {s.index[-1]:%Y-%m-%d} {s.iloc[-1]:,.0f}달러 ({s.iloc[-1]/s[last]-1:+.0%})")
worst = [((s.loc[t:t + pd.Timedelta(days=365)] / s[t]).min() - 1, t) for t in s[ath].index]
worst.sort(); print("최고가 매수 후 1년 안 최대 하락, 나쁜 순 3개:", ", ".join(f"{t:%Y-%m-%d} {v:+.0%}" for v, t in worst[:3]))
