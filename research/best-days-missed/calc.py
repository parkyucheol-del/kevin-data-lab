"""오르는 날 10일만 놓쳐도 수익이 반토막? — 미국 주식시장 전체 일별 총수익(Ken French Mkt-RF+RF).
최고의 N일을 빼면(그날 현금 수익 0 가정), 최악의 N일을 빼면, 둘 다 빼면. 비용·세금 미반영."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
ff = P.cache("ffd", P.ken_french_table, "F-F_Research_Data_Factors_daily_CSV.zip")
r = (ff["Mkt-RF"] + ff["RF"]) / 100
def grow(x): return (1 + x).prod()
def run(a, b, lab):
    d = r.loc[a:b]; y = len(d) / 252
    hold = grow(d)
    best = d.sort_values(ascending=False); worst = d.sort_values()
    print(f"== {lab} {d.index[0]:%Y-%m-%d}~{d.index[-1]:%Y-%m-%d} ({len(d)}거래일, {y:.1f}년)")
    print(f"보유: 1달러→{hold:.2f} (총 {hold-1:+.0%}, 연 {hold**(1/y)-1:+.1%})")
    for n in [5, 10, 20, 30]:
        m = grow(d.drop(best.index[:n])); print(f"최고 {n}일 뺌: {m:.2f} (총 {m-1:+.0%}, 연 {m**(1/y)-1:+.1%}) = 보유 대비 {m/hold:.0%}")
    for n in [10, 20]:
        m = grow(d.drop(worst.index[:n])); print(f"최악 {n}일 뺌: {m:.2f} (총 {m-1:+.0%}, 연 {m**(1/y)-1:+.1%})")
        m = grow(d.drop(best.index[:n].union(worst.index[:n]))); print(f"최고·최악 {n}일 둘 다 뺌: {m:.2f} (총 {m-1:+.0%}, 연 {m**(1/y)-1:+.1%})")
    b10 = best.index[:10]; w10 = worst.index[:10]
    near = sum(any(abs((bd - wd).days) <= 14 for wd in worst.index[:20]) for bd in b10)
    print(f"최고 10일 중 최악 20일과 2주 안에 붙어 있던 날: {near}/10")
    ma = (1 + r).cumprod().rolling(200).mean(); lvl = (1 + r).cumprod()
    below = sum(bool(lvl.loc[bd] < ma.loc[bd]) for bd in b10)
    print(f"최고 10일 중 200일 평균 아래(하락장)에서 나온 날: {below}/10")
    print("최고 10일:", ", ".join(f"{x:%Y-%m-%d} {d[x]:+.1%}" for x in b10))
    print("최악 10일:", ", ".join(f"{x:%Y-%m-%d} {d[x]:+.1%}" for x in w10))
last = r.index[-1]
run(last - pd.DateOffset(years=10) + pd.Timedelta(days=1), last, "최근 10년")
run("2006-01-01", last, "최근 20년")
run("1927-01-01", last, "전체")
