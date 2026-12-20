"""최근 많이 오른 업종을 따라가면? Ken French 49개 업종(망한 회사 포함 CRSP 전체, 가치가중 월간, 1927~).
질문1: 최근 3/6/12개월 강한 업종 상위 5개를 한 달 보유(월 0.1% 비용) vs 49업종 평균 vs 하위 5개.
질문2: 직전 12개월 가장 뜨거웠던 업종 1~3위의 다음 12개월(매년 1회, 겹침 없음)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
R = P.cache("ff49", P.ken_french_table, "49_Industry_Portfolios_CSV.zip", "Average Value Weighted Returns -- Monthly")
R = R.replace([-99.99, -999], np.nan) / 100
lvl = (1 + R.fillna(0)).cumprod().where(R.notna()); avg = R.mean(axis=1)
ann = lambda s: (1 + s).prod() ** (12 / len(s)) - 1
periods = (("1927", "1999", "1927~1999"), ("2000", "2013", "2000~2013"), ("2014", "2100", f"2014~{R.index[-1]:%Y-%m}"))
for k in (3, 6, 12):
    m = (lvl / lvl.shift(k) - 1).shift(1)
    idx = [t for t in R.index[k + 1:] if m.loc[t].notna().sum() >= 30]
    top = pd.Series({t: R.loc[t, m.loc[t].dropna().nlargest(5).index].mean() for t in idx}) - 0.001
    bot = pd.Series({t: R.loc[t, m.loc[t].dropna().nsmallest(5).index].mean() for t in idx})
    for a, b, lab in periods:
        x, y, z = top.loc[a:b], bot.loc[a:b], avg.loc[idx].loc[a:b]
        print(f"{k:2d}개월 강도 {lab}: 상위5 {ann(x):+.1%} / 전체 {ann(z):+.1%} / 하위5 {ann(y):+.1%} · 상위>전체 달 {(x>z).mean():.0%}")
m12 = lvl / lvl.shift(12) - 1; f12 = lvl.shift(-12) / lvl - 1
for a, b, lab in periods:
    ex = []
    for t in m12.loc[a:b].index[::12]:
        s = m12.loc[t].dropna()
        if len(s) < 30 or f12.loc[t].isna().all(): continue
        hot = s.nlargest(3).index; ex.append(f12.loc[t, hot].mean() - f12.loc[t].mean())
    ex = pd.Series(ex)
    print(f"가장 뜨거운 업종 1~3위 다음 12개월 {lab}: 초과수익 중앙값 {ex.median():+.1%}, 시장 평균에 진 해 {(ex<0).mean():.0%} (n={len(ex)})")
