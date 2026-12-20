"""공포탐욕지수 구간별로 비트코인을 샀다면 30/90/365일 뒤?
데이터: alternative.me Crypto Fear & Greed(2018-02~, 일별) + Coinbase BTC-USD 일봉. 겹치는 표본(매일)이라 독립 표본 수는 훨씬 적음."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")
fg = P.cache("fng", P.fear_greed); fg.index = fg.index.normalize()
df = pd.DataFrame({"p": px, "fg": fg}).dropna()
for h in (30, 90, 365):
    df[f"f{h}"] = px.shift(-h).reindex(df.index) / df.p - 1
low90 = px[::-1].rolling(91, min_periods=91).min()[::-1].reindex(df.index) / df.p - 1   # 다음 90일 안 최저가
df["worst90"] = low90
bins = [(0, 20, "0~20 극단 공포"), (21, 40, "21~40 공포"), (41, 60, "41~60 중립"), (61, 80, "61~80 탐욕"), (81, 100, "81~100 극단 탐욕")]
print("구간, 일수, 30일 중앙값, 90일 중앙값, 1년 중앙값, 1년 뒤 플러스 비율, 90일 안 최저점 중앙값")
for lo, hi, lab in bins:
    s = df[(df.fg >= lo) & (df.fg <= hi)]
    print(f"{lab}: {len(s)}일, {s.f30.median():+.1%}, {s.f90.median():+.1%}, {s.f365.median():+.1%}, {(s.f365.dropna()>0).mean():.0%}, {s.worst90.median():+.1%}")
a = df.dropna(subset=["f365"])
print(f"전체(아무 날이나): {len(df)}일, {df.f30.median():+.1%}, {df.f90.median():+.1%}, {a.f365.median():+.1%}, {(a.f365>0).mean():.0%}")
ex = df[df.fg <= 20]
ep = (ex.index.to_series().diff().dt.days > 30).cumsum()
print(f"극단 공포(≤20) 일수 {len(ex)}, 서로 30일 넘게 떨어진 '에피소드' 수 {ep.nunique()}  (기간 {df.index[0].date()}~{df.index[-1].date()})")
print(f"현재 지수 {fg.iloc[-1]} ({fg.index[-1].date()})")
