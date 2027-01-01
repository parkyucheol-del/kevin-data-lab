"""장단기 금리가 뒤집히면 경기침체·폭락이 온다? — FRED T10Y2Y(10년-2년, 1976~), USREC(침체 월), Shiller S&P 월간 총수익.
역전 시작 = 월평균 금리차가 0 아래로 내려간 첫 달(그 전 12개월은 0 이상). 그 뒤 1·2년 S&P 총수익, 2년 안 침체 여부."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
sp_ = P.cache("t10y2y", P.fred, "T10Y2Y").resample("MS").mean()
rec = P.cache("usrec", P.fred, "USREC").resample("MS").max()
sh = P.cache("shiller", P.shiller_monthly)
px = sh.SP500.astype(float); dv = sh.Dividend.astype(float).ffill()
idx = ((px + dv / 12) / px.shift(1)).fillna(1.0).cumprod(); idx.index = idx.index.to_period("M").to_timestamp()
starts = [t for i, t in enumerate(sp_.index) if i >= 12 and sp_.iloc[i] < 0 and (sp_.iloc[i-12:i] >= 0).all()]
rows = []
for t in starts:
    r1 = idx.shift(-12).get(t) / idx.get(t) - 1 if t in idx.index else np.nan
    r2 = idx.shift(-24).get(t) / idx.get(t) - 1 if t in idx.index else np.nan
    w = rec.loc[t:t + pd.DateOffset(months=24)]
    first = w[w > 0].index.min()
    lo = (idx.loc[t:t + pd.DateOffset(months=24)] / idx.get(t)).min() - 1 if t in idx.index else np.nan
    rows.append((t, r1, r2, first, lo))
    print(f"역전 {t:%Y-%m}: 1년 뒤 {r1:+.0%} 2년 뒤 {r2:+.0%} | 2년 안 최대 하락 {lo:+.0%} | 침체 시작 {'없음(2년 안)' if pd.isna(first) else f'{first:%Y-%m} ({(first.year-t.year)*12+first.month-t.month}개월 뒤)'}")
d = pd.DataFrame(rows, columns=["t", "r1", "r2", "rec", "lo"])
print(f"역전 {len(d)}번: 1년 뒤 마이너스 {(d.r1<0).sum()}/{d.r1.notna().sum()}, 2년 뒤 마이너스 {(d.r2<0).sum()}/{d.r2.notna().sum()}, 2년 안 침체 {d.rec.notna().sum()}/{len(d)}")
allr1 = idx.shift(-12) / idx - 1
print(f"비교: 1976~ 아무 달 1년 뒤 마이너스 비율 {(allr1.loc['1976':].dropna()<0).mean():.0%}, 평균 {allr1.loc['1976':].mean():+.1%}")
print(f"최근 금리차 {sp_.index[-1]:%Y-%m}: {sp_.iloc[-1]:+.2f}%p")
