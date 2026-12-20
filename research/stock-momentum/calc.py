"""지난 1년 많이 오른 주식이 계속 오를까? Ken French 10 Prior(12-2) 포트폴리오(가치가중 월간, 1927~).
상위 10%(Hi PRIOR) vs 하위 10% vs 시장(Mkt-RF+RF). 거래비용 미반영(실제로는 회전율이 높아 비용 큼)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
M = P.cache("ff_mom10", P.ken_french_table, "10_Portfolios_Prior_12_2_CSV.zip").replace([-99.99, -999], np.nan) / 100
F = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip") / 100
mkt = (F["Mkt-RF"] + F["RF"]).reindex(M.index)
hi, lo = M["Hi PRIOR"], M["Lo PRIOR"]
ann = lambda s: (1 + s).prod() ** (12 / len(s)) - 1
mdd = lambda s: ((1 + s).cumprod() / (1 + s).cumprod().cummax() - 1).min()
for a, b in [("1927", "2026"), ("1927", "1999"), ("2000", "2013"), ("2014", "2026")]:
    print(f"{a}~{b}: 상위10% {ann(hi[a:b]):+.1%}(MDD {mdd(hi[a:b]):.0%}) / 시장 {ann(mkt[a:b]):+.1%}(MDD {mdd(mkt[a:b]):.0%}) / 하위10% {ann(lo[a:b]):+.1%}")
for y in (1932, 1933, 2009, 2021, 2022):
    s = str(y); print(f"{y}년: 상위10% {(1+hi[s]).prod()-1:+.0%} / 시장 {(1+mkt[s]).prod()-1:+.0%} / 하위10% {(1+lo[s]).prod()-1:+.0%}")
yr = (1 + hi).groupby(hi.index.year).prod() - (1 + mkt).groupby(mkt.index.year).prod()
print(f"상위10%가 시장을 이긴 해 {(yr>0).mean():.0%} ({len(yr)}년), 데이터 끝 {M.index[-1]:%Y-%m}")
