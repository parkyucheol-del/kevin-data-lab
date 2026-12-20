"""'5월에 팔고 떠나라(Sell in May)'? 11~4월 보유 vs 5~10월 보유 vs 1년 내내.
전략: 11~4월만 주식, 5~10월은 현금(무위험 금리 RF) vs 계속 보유. 미래 정보 없음, 세금·수수료 미반영(전환 1년 2번).
데이터: Ken French 월별 미국 주식시장(Mkt-RF+RF, 배당 포함) + RF(현금), 1927-01~마지막 달."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
F = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip") / 100
m = F["Mkt-RF"] + F["RF"]; rf = F["RF"]
win = m.index.month.isin([11, 12, 1, 2, 3, 4])
print(f"데이터 {m.index[0]:%Y-%m}~{m.index[-1]:%Y-%m}")
# 시즌별(11~4 = '겨울', 5~10 = '여름') 6개월 수익
rows = []
for y in range(1927, 2026):
    s = m[f"{y}-05":f"{y}-10"]
    w = m[f"{y}-11":f"{y+1}-04"]
    rows.append({"y": y, "summer": (1 + s).prod() - 1 if len(s) == 6 else np.nan,
                 "winter": (1 + w).prod() - 1 if len(w) == 6 else np.nan})
D = pd.DataFrame(rows).set_index("y")
def season(lab, d):
    print(f"{lab}: 5~10월 평균 {d.summer.mean():+.1%}(플러스 {(d.summer.dropna()>0).mean():.0%}, n={d.summer.count()}) | "
          f"11~4월 평균 {d.winter.mean():+.1%}(플러스 {(d.winter.dropna()>0).mean():.0%}, n={d.winter.count()})")
season("1927~", D)
for a, b in [(1927, 1969), (1970, 1999), (2000, 2025), (2010, 2025)]:
    season(f"{a}~{b}", D.loc[a:b])
# 전략 비교
def cagr(r): return (1 + r).prod() ** (12 / len(r)) - 1
def mdd(r):
    v = (1 + r).cumprod(); return (v / v.cummax() - 1).min()
strat = m.where(win, rf)
def comp(lab, a, b):
    r1, r2 = m[a:b], strat[a:b]
    print(f"{lab}: 계속 보유 연 {cagr(r1):+.1%}(최대낙폭 {mdd(r1):.0%}, {((1+r1).prod()):,.1f}배) | Sell in May 연 {cagr(r2):+.1%}(최대낙폭 {mdd(r2):.0%}, {((1+r2).prod()):,.1f}배)"
          f" | 전략이 이긴 해 {(pd.DataFrame({'a':r1,'b':r2}).groupby(r1.index.year).apply(lambda g: (1+g.b).prod() > (1+g.a).prod()).mean()):.0%}")
comp("1927~", "1927-01", None)
for a, b in [("1927", "1969"), ("1970", "1999"), ("2000", "2025"), ("2010", "2025")]:
    comp(f"{a}~{b}", a + "-01", b + "-12")
# 여름(5~10월)이 마이너스였던 비율과, 여름에 빠졌을 때 겨울 성적
d = D.dropna()
print(f"\n5~10월이 마이너스였던 해 {(d.summer<0).mean():.0%} ({(d.summer<0).sum()}/{len(d)})")
print("5~10월 크게 오른 해(놓친 것):", ", ".join(f"{y}({r:+.0%})" for y, r in D.summer.sort_values(ascending=False).head(5).items()))
print("5~10월 크게 빠진 해(피한 것):", ", ".join(f"{y}({r:+.0%})" for y, r in D.summer.sort_values().head(5).items()))
# 성장 곡선(연말 기준, 로그) — 영상 선 그래프용
v1 = (1 + m["1927":]).cumprod(); v2 = (1 + strat["1927":]).cumprod()
yr = pd.DataFrame({"hold": v1.groupby(v1.index.year).last(), "sim": v2.groupby(v2.index.year).last()})
print("\n연말 누적(1927-01 = 1):", "; ".join(f"{y}:{r.hold:.0f}/{r.sim:.0f}" for y, r in yr.iloc[::10].iterrows()), f"; {yr.index[-1]}:{yr.hold.iloc[-1]:.0f}/{yr.sim.iloc[-1]:.0f}")
yr.round(3).to_csv(os.path.join(os.path.dirname(__file__), "growth.csv"))
