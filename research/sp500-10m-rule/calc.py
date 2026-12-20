"""S&P500 10개월 이동평균 규칙: 월말 지수가 10개월 평균 위면 다음 달 보유(배당 포함), 아래면 3개월 국채.
데이터: Shiller S&P500 월간(datahub, 월평균 가격·배당) + Ken French RF(1개월 국채, 1926~). 월평균 가격이라 실제 월말 종가와 조금 다름."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
sp = P.cache("shiller", P.shiller_monthly)
px = sp.SP500.astype(float); dv = sp.Dividend.astype(float).ffill()
tr = (px + dv / 12) / px.shift(1) - 1                         # 월 총수익
tb = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip")["RF"] / 100
sig = (px > px.rolling(10).mean()).shift(1)                    # 지난달 말 정보로 이번 달 결정
df = pd.DataFrame({"tr": tr, "tb": tb.reindex(tr.index).ffill(), "sig": sig}).dropna()
df["rule"] = np.where(df.sig.astype(bool), df.tr, df.tb)
def st(r):
    eq = (1 + r).cumprod(); y = len(r) / 12
    return f"연 {eq.iloc[-1]**(1/y)-1:+.1%}, MDD {(eq/eq.cummax()-1).min():.0%}"
for a in ["1927", "1955", "1990", "2010"]:
    d = df.loc[a:]
    print(f"{a}~{d.index[-1]:%Y-%m}: 보유 {st(d.tr)} | 규칙 {st(d.rule)} | 투자 {d.sig.mean():.0%} | 전환 {int(d.sig.astype(int).diff().abs().sum())}회")
for lab, a, b in [("닷컴 2000-09~2002-09", "2000-09", "2002-09"), ("금융위기 2007-10~2009-02", "2007-10", "2009-02"), ("코로나 2020-02~2020-03", "2020-02", "2020-03"), ("2022 하락 2022-01~2022-09", "2022-01", "2022-09")]:
    d = df.loc[a:b]; print(f"{lab}: 보유 {(1+d.tr).prod()-1:+.0%} / 규칙 {(1+d.rule).prod()-1:+.0%}")
for lab, a, b in [("급반등 2009-03~2009-12", "2009-03", "2009-12"), ("급반등 2020-04~2020-12", "2020-04", "2020-12")]:
    d = df.loc[a:b]; print(f"{lab}: 보유 {(1+d.tr).prod()-1:+.0%} / 규칙 {(1+d.rule).prod()-1:+.0%}")
print(f"최근 {px.index[-1]:%Y-%m}: 지수 {px.iloc[-1]:,.0f}, 10개월 평균 {px.rolling(10).mean().iloc[-1]:,.0f} ({px.iloc[-1]/px.rolling(10).mean().iloc[-1]-1:+.1%})")
