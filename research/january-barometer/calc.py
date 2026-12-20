"""'1월이 오르면 그 해도 오른다'(1월 바로미터)? 1월 수익이 플러스/마이너스였던 해의 나머지 11개월(2~12월) 수익.
1월을 빼고 봐야 '1월이 올랐으니 1년도 올랐다'는 동어반복을 피할 수 있음.
데이터: Ken French 월별 미국 주식시장(Mkt-RF+RF, 배당 포함) 1927~2025 + Shiller S&P500 월평균 가격(가격만, 1871~2025) 교차 확인."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
F = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip") / 100
m = F["Mkt-RF"] + F["RF"]
rows = []
for y in range(1927, 2026):
    s = m[str(y)]
    if len(s) < 12: continue
    rows.append({"y": y, "jan": s.iloc[0], "rest": (1 + s.iloc[1:]).prod() - 1, "full": (1 + s).prod() - 1})
D = pd.DataFrame(rows).set_index("y")
def show(lab, d):
    up, dn = d[d.jan > 0], d[d.jan <= 0]
    print(f"{lab}: 1월 플러스 {len(up)}번 → 나머지 11개월 평균 {up.rest.mean():+.1%}, 플러스 {(up.rest>0).mean():.0%} | "
          f"1월 마이너스 {len(dn)}번 → 평균 {dn.rest.mean():+.1%}, 플러스 {(dn.rest>0).mean():.0%} | 전체 해 나머지 11개월 플러스 {(d.rest>0).mean():.0%}")
show("1927~2025", D)
for a, b in [(1927, 1972), (1973, 2025), (2000, 2025)]:
    show(f"{a}~{b}", D.loc[a:b])
# '1월이 오르면 그 해(1~12월) 오른다' 그대로의 적중률 vs 그냥 '매년 오른다'고 찍은 적중률
hit = ((D.jan > 0) == (D.full > 0)).mean(); naive = (D.full > 0).mean()
print(f"\n원래 문장대로(1월 방향 = 1년 방향) 맞힌 비율 {hit:.0%} vs 그냥 '매년 오른다'고 찍었을 때 {naive:.0%}")
hit2 = ((D.jan > 0) == (D.rest > 0)).mean(); naive2 = (D.rest > 0).mean()
print(f"1월을 뺀 나머지 11개월 기준: 1월 방향으로 맞힌 비율 {hit2:.0%} vs 매년 오른다 {naive2:.0%}")
bad = D[D.jan <= 0].sort_values("rest", ascending=False).head(5)
print("1월에 빠졌는데 나머지 11개월 크게 오른 해:", ", ".join(f"{y}({r.jan:+.0%}→{r.rest:+.0%})" for y, r in bad.iterrows()))
sp = P.cache("shiller", P.shiller_monthly).SP500.astype(float)
S = pd.DataFrame({"jan": sp.resample("YS").apply(lambda s: s.iloc[0] / s.shift(1).iloc[0] if False else np.nan)})
# Shiller 교차 확인(가격, 월평균): 1월 평균가 / 전년 12월 평균가
yrs = range(1872, 2026); rr = []
for y in yrs:
    try:
        j = sp[f"{y}-01"].iloc[0] / sp[f"{y-1}-12"].iloc[0] - 1; rest = sp[f"{y}-12"].iloc[0] / sp[f"{y}-01"].iloc[0] - 1
        rr.append((y, j, rest))
    except Exception: pass
X = pd.DataFrame(rr, columns=["y", "jan", "rest"]).set_index("y")
print(f"\n[교차 확인: Shiller S&P 월평균 가격 1872~2025] 1월 플러스 → 나머지 평균 {X[X.jan>0].rest.mean():+.1%}(플러스 {(X[X.jan>0].rest>0).mean():.0%}), 1월 마이너스 → {X[X.jan<=0].rest.mean():+.1%}(플러스 {(X[X.jan<=0].rest>0).mean():.0%})")
