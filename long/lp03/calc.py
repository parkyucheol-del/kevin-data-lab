"""LP03 계산: 비트코인 급락 + 금리 인상 공포, 지금 같은 장에서 데이터가 말하는 것.
코인 = 하루 -10% 넘게 빠진 날 뒤 1·7·30일, 과거 하락장 낙폭·기간. 주식 = 금리 인상 시작 후 1년, 10개월선 규칙.
실행: python3 long/lp03/calc.py"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "research", "_lib"))
import numpy as np, pandas as pd, prices as P
px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")
today = pd.Timestamp.now("UTC").tz_localize(None).normalize(); px = px[px.index < today]  # 오늘(미완결) 봉 제외
r = px.pct_change(); ma = px.rolling(200).mean(); below = px < ma
print("BTC", px.index[0].date(), "~", px.index[-1].date(), f"{px.iloc[-1]:,.0f} 고점대비 {px.iloc[-1]/px.max()-1:.1%} (고점 {px.idxmax().date()} {px.max():,.0f}) 200일선 대비 {px.iloc[-1]/ma.iloc[-1]-1:.1%}")
big = r <= -.10; print("== 1. 하루 -10% 이상 하락일", int(big.sum()), "일 / 전체", len(r.dropna()), "| 해별", big.groupby(big.index.year).sum().to_dict())
def st(f, l): return f"{l} n={len(f)} 플러스 {(f>0).mean():.1%} 중앙값 {f.median():+.1%} 평균 {f.mean():+.1%} 하위10% {f.quantile(.1):+.1%} 상위10% {f.quantile(.9):+.1%} 최악 {f.min():+.1%} 최고 {f.max():+.1%}"
T = pd.DataFrame({"r": r[big], "below200": below[big]})
for n in (1, 7, 30, 90, 365):
    f = px.shift(-n) / px - 1; T[n] = f[big]
    print(f"-- {n}일 뒤"); print("  ", st(f[big].dropna(), "급락일")); print("  ", st(f.dropna(), "아무 날"))
    if n <= 365:
        k = f[big & below].dropna(); u = f[big & ~below & ma.notna()].dropna(); print("  ", st(k, "급락&200일선 아래")); print("  ", st(u, "급락&200일선 위"))
        g = big[big].index.to_series(); first = g[g.diff().dt.days.fillna(999) > 30].index; print("  ", st(f[first].dropna(), "30일 안 첫 급락만"))
        for th in (.08, .12, .15): print("  ", st(f[r <= -th].dropna(), f"기준 -{th:.0%}"))
print(T.map(lambda x: f"{x:+.1%}" if isinstance(x, float) else x).to_string())
low30 = pd.Series({t: px[t:t + pd.Timedelta(days=30)].min() / px[t] - 1 for t in big[big].index if t + pd.Timedelta(days=30) <= px.index[-1]})
print("급락일 종가에 산 뒤 30일 안 추가 하락(종가 최저)", f"중앙값 {low30.median():+.1%}, 더 내려간 비율 {(low30<0).mean():.0%}, -10% 이상 더 빠진 비율 {(low30<=-.1).mean():.0%}")
print("== 2. 하락장")
C = {}
for a, b in [("2017-06-01", "2018-06-01"), ("2021-06-01", "2022-01-01"), ("2025-06-01", "2026-01-01")]:
    pk = px[a:b].idxmax(); p0 = px[pk]; aft = px[pk:]; nx = aft[aft > p0]; seg = aft[:nx.index[0]] if len(nx) else aft; tr = seg.idxmin(); C[pk.year] = pk
    d = (px.index[-1] - px['2025'].idxmax()).days
    print(pk.date(), f"{p0:,.0f} → {tr.date()} {seg.min():,.0f} {seg.min()/p0-1:.1%} {(tr-pk).days}일 | 회복 {nx.index[0].date() if len(nx) else '-'} 저점부터 {(nx.index[0]-tr).days if len(nx) else '-'}일 고점부터 {(nx.index[0]-pk).days if len(nx) else '-'}일 | 같은 {d}일째 {px.asof(pk+pd.Timedelta(days=d))/p0-1:+.1%} 그날부터 1년 뒤 {(px.asof(pk+pd.Timedelta(days=d+365))/px.asof(pk+pd.Timedelta(days=d))-1) if pk.year<2025 else float('nan'):+.0%}")
    b2 = big[pk:tr]; print("   이 하락장 속 -10% 급락일", int(b2.sum()), [str(x.date()) for x in b2[b2].index], "첫 급락일 이후 저점까지", f"{seg.min()/px[b2[b2].index[0]]-1:+.0%}" if b2.sum() else "")
    if len(nx) or True:
        s = pd.Series({k: px.asof(pk + pd.Timedelta(days=k)) / p0 * 100 for k in range(0, min((px.index[-1] - pk).days, 1100) + 1, 10)}); C[str(pk.year)] = s
W = pd.DataFrame({k: v for k, v in C.items() if isinstance(k, str)}); W.round(2).to_csv(os.path.join(HERE, "bear_paths.csv"))
big3 = [t for t in big[big].index]; print("2026년 12월 3·4일 뒤:", {n: f"{px.asof(pd.Timestamp('2026-12-04')+pd.Timedelta(days=n))/px['2026-12-04']-1:+.1%}" for n in (1, 7, 25)}, "이틀 합", f"{px['2026-12-04']/px['2026-12-02']-1:+.1%}", "3일 합", f"{px['2026-12-05']/px['2026-12-02']-1:+.1%}")
print("== 3. 금리 인상 시작 후 1년")
up1, up2 = P.cache("dfedtar", P.fred, "DFEDTAR"), P.cache("dfedtaru", P.fred, "DFEDTARU"); ff = P.cache("fedfunds", P.fred, "FEDFUNDS")
tgt = pd.concat([up1[:"2008-12-15"], up2]); ch = tgt.diff(); inc = ch[ch > 0]; inc = inc["1994":]
starts = [t for t in inc.index if not len(inc[t - pd.Timedelta(days=365):t - pd.Timedelta(days=1)])]
D = P.cache("ff3d", P.ken_french_table, "F-F_Research_Data_Factors_daily_CSV.zip") / 100; m = D["Mkt-RF"] + D["RF"]; E = (1 + m).cumprod()
sp = P.cache("shiller", P.shiller_monthly); p = sp.SP500.astype(float); dv = sp.Dividend.replace(0, np.nan).astype(float).ffill(); tr = (p + dv / 12) / p.shift(1) - 1; TR = (1 + tr.fillna(0)).cumprod()
def one(t):
    i = E.index.searchsorted(t); e = E.iloc[i - 1:i - 1 + 253]; mo = pd.Timestamp(t.year, t.month, 1); m1 = mo + pd.DateOffset(years=1)
    return dict(kf1y=e.iloc[-1] / e.iloc[0] - 1 if len(e) == 253 else np.nan, low=(e / e.iloc[0] - 1).min(), kf6m=e.iloc[126] / e.iloc[0] - 1 if len(e) > 126 else np.nan, sp1y=TR[m1] / TR[mo] - 1 if m1 in TR.index else np.nan, splow=(TR[mo:m1] / TR[mo] - 1).min(), spnow=TR.iloc[-1] / TR[mo] - 1, btc1y=px.asof(t + pd.Timedelta(days=365)) / px.asof(t) - 1 if t > px.index[0] and t + pd.Timedelta(days=365) <= px.index[-1] else np.nan)
S = pd.DataFrame({t.date(): one(t) for t in starts}).T; S["hikes_1y"] = [int(((inc.index >= t) & (inc.index <= t + pd.Timedelta(days=365))).sum()) for t in starts]; S["bp_1y"] = [inc[t:t + pd.Timedelta(days=365)].sum() for t in starts]; print(S.round(3).to_string())
a1 = (E.shift(-252) / E - 1)["1994":].dropna(); aS = (TR.shift(-12) / TR - 1)["1994":].dropna(); print("아무 날 1994~: KF 중앙값", f"{a1.median():+.1%} 플러스 {(a1>0).mean():.0%} | S&P 월 중앙값 {aS.median():+.1%} 평균 {aS.mean():+.1%} 플러스 {(aS>0).mean():.0%}", "| 인상 S&P 중앙값", f"{S.sp1y.median():+.1%} 평균 {S.sp1y.mean():+.1%}")
print("-- 더 길게: 월 실효금리(FEDFUNDS, 1954~)가 최근 12개월 최저보다 처음으로 0.5%p 이상 오른 달 (직전 24개월엔 없던 것)")
hi = ff - ff.rolling(12).min() >= .5; ev = [t for t in hi[hi].index if not hi[t - pd.DateOffset(months=18):t - pd.DateOffset(months=1)].any() and t >= pd.Timestamp("1955-01-01")]
L = pd.DataFrame({t.date(): dict(sp1y=TR.get(t + pd.DateOffset(years=1), np.nan) / TR[t] - 1) for t in ev}).T; print(L.round(3).T.to_string()); x = L.sp1y.dropna(); aL = (TR.shift(-12) / TR - 1)["1955":].dropna(); print(f"플러스 {(x>0).sum()}/{len(x)} 중앙값 {x.median():+.1%} | 아무 달 1955~ 플러스 {(aL>0).mean():.0%} 중앙값 {aL.median():+.1%}")
print("== 4. 10개월선")
tb = (P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip") / 100)["RF"].reindex(tr.index).ffill()
sig = (p > p.rolling(10).mean()).shift(1); q = pd.DataFrame({"tr": tr, "tb": tb, "s": sig}).dropna(); q["rule"] = np.where(q.s.astype(bool), q.tr, q.tb)
def pf(z): e = (1 + z).cumprod(); return f"{e.iloc[-1]:.1f}배 연 {e.iloc[-1]**(12/len(z))-1:+.1%} MDD {(e/e.cummax()-1).min():.1%}"
for a in ("1927", "1990", "1994", "2010"): print(a, "보유", pf(q[a:].tr), "| 규칙", pf(q[a:].rule), "| 전환", int(q[a:].s.astype(int).diff().abs().sum()))
for l, a, b in [("닷컴", "2000-09", "2002-09"), ("금융위기", "2007-10", "2009-02"), ("코로나", "2020-02", "2020-03"), ("2022", "2022-01", "2022-09")]:
    d = q[a:b]; print(l, f"보유 {(1+d.tr).prod()-1:+.1%} 규칙 {(1+d.rule).prod()-1:+.1%}")
print("인상 시작 달 뒤 12개월, 보유 vs 규칙:")
for t in starts:
    mo = pd.Timestamp(t.year, t.month, 1); d = q[mo + pd.DateOffset(months=1):mo + pd.DateOffset(months=12)]; print(" ", mo.date(), len(d), f"보유 {(1+d.tr).prod()-1:+.1%} 규칙 {(1+d.rule).prod()-1:+.1%} | 현금 {int((~d.s.astype(bool)).sum())}개월 | 최저 보유 {((1+d.tr).cumprod()-1).min():+.1%} 규칙 {((1+d.rule).cumprod()-1).min():+.1%}")
n10 = p.rolling(10).mean(); print("최근", [(str(t.date()), round(p[t]), round(n10[t]), f"{p[t]/n10[t]-1:+.1%}") for t in p.index[-14:]])
sg = (p > n10); chg = sg["1994":].astype(int).diff(); dn = chg[chg == -1].index; fut = pd.Series({t: TR.get(t + pd.DateOffset(months=12), np.nan) / TR[t] - 1 for t in dn}).dropna(); print("1994~ 10개월선 아래로 깨진 뒤 12개월: n", len(fut), f"플러스 {(fut>0).mean():.0%} 중앙값 {fut.median():+.1%}")
Y = q.groupby(q.index.year)[["tr", "rule"]].apply(lambda g: (1 + g).prod() - 1).loc[1994:]; print("1994~ 해별 규칙 승/무/패", int((Y.rule > Y.tr + 1e-9).sum()), int(((Y.rule - Y.tr).abs() < 1e-9).sum()), int((Y.rule < Y.tr - 1e-9).sum()))

print("== 5. 물가와 속도: 인상 시작 때 CPI 전년비")
cpi = P.cache("cpi", P.fred, "CPIAUCSL"); yoy = cpi / cpi.shift(freq=pd.DateOffset(years=1)).reindex(cpi.index) - 1; print("최근", yoy.dropna().tail(6).round(4).to_dict())
for t in starts:
    k = yoy[:t - pd.Timedelta(days=20)].dropna(); print(t.date(), f"직전 발표 CPI {k.iloc[-1]:+.1%} ({k.index[-1].date()}) 첫해 인상 {S.bp_1y[t.date()]:.2f}%p {S.hikes_1y[t.date()]}번 S&P {S.sp1y[t.date()]:+.1%}")
print("== 6. 1954~ 전체: 실효금리 지그재그(되돌림 1%p) 저점 달 = 인상 시작으로 보고 1년 뒤 S&P (배당 포함)")
for thr in (1.0, 1.5, 2.0):
    lo_i = hi_i = ff.index[0]; d = 0; tro = []
    for t, v in ff.items():
        if d <= 0:
            if v < ff[lo_i]: lo_i = t
            if v >= ff[lo_i] + thr: tro.append(lo_i); d = 1; hi_i = t
        else:
            if v > ff[hi_i]: hi_i = t
            if v <= ff[hi_i] - thr: d = -1; lo_i = t
    z = pd.Series({t: TR.get(t + pd.DateOffset(years=1), np.nan) / TR[t] - 1 for t in tro}).dropna(); print(f"{thr}%p: 플러스 {(z>0).sum()}/{len(z)} 중앙값 {z.median():+.1%}", {str(t.date())[:7]: f"{v:+.0%}" for t, v in z.items()})
print("== 7. 하락장 같은 날짜 비교"); print(W.loc[[360, 420, 440]].round(1).to_string()); print("고점 뒤 365일 안에 저점?", "2018: 364일, 2022: 378일, 이번: 425일(12/29까지)")
print("급락일 32/40:", int((low30 < 0).sum()), len(low30), "| -10% 추가", int((low30 <= -.1).sum()), "| 30일 뒤 플러스", int((T[30].dropna() > 0).sum()), "| 아무 날에 사도 30일 안에 더 빠진 비율", end=" ")
al = pd.Series({t: px[t:t + pd.Timedelta(days=30)].min() / px[t] - 1 for t in px.index[:-30]}); print(f"{(al<0).mean():.0%} -10% 이상 {(al<=-.1).mean():.0%} 중앙값 {al.median():+.1%}")
gg = pd.DataFrame({"l": low30}); g0 = gg.index.to_series(); gf = low30[g0.diff().dt.days.fillna(999) > 30]; print("첫 급락만:", f"{(gf<0).mean():.0%} n={len(gf)} 중앙값 {gf.median():+.1%}")
c5 = below[big].reindex(low30.index); print("200일선 아래 급락:", f"{(low30[c5]<0).mean():.0%} n={int(c5.sum())} 중앙값 {low30[c5].median():+.1%}")
print("== 8. 예전 손실 난 인상 시작 때 물가:", {t: f"{yoy[t].iloc[0]:.1%}" for t in ("1961-07", "1974-02", "1977-01", "1981-03")})
bb = T[30].dropna(); bb = bb[(bb.index > "2017-12-16") & (bb.index <= "2018-12-15") | (bb.index > "2021-11-08") & (bb.index <= "2022-11-21")]; print("2018·2022 하락장 속 급락일 30일 뒤 플러스", int((bb > 0).sum()), "/", len(bb), f"중앙값 {bb.median():+.1%}")
print("== 9. 1954~ 합본: 1994년 전은 실효금리 저점(되돌림 1%p) 15번 안팎 + 1994년부터는 목표금리 첫 인상 6번")
lo_i = hi_i = ff.index[0]; d = 0; tro = []
for t, v in ff.items():
    if d <= 0:
        if v < ff[lo_i]: lo_i = t
        if v >= ff[lo_i] + 1: tro.append(lo_i); d = 1; hi_i = t
    else:
        if v > ff[hi_i]: hi_i = t
        if v <= ff[hi_i] - 1: d = -1; lo_i = t
U = [t for t in tro if t < pd.Timestamp("1992-01-01")] + [pd.Timestamp(t.year, t.month, 1) for t in starts[:-1]]
u = pd.DataFrame({t: dict(sp=TR[t + pd.DateOffset(years=1)] / TR[t] - 1, cpi=yoy.dropna()[:t - pd.Timedelta(days=1)].iloc[-1]) for t in U}).T; print(u.round(3).T.to_string())
print("플러스", int((u.sp > 0).sum()), "/", len(u), "중앙값", f"{u.sp.median():+.1%}")
for c in (.04, .05, .06): h = u[u.cpi >= c]; l = u[u.cpi < c]; print(f"물가 {c:.0%} 이상 {(h.sp>0).sum()}/{len(h)} 중앙값 {h.sp.median():+.1%} | 미만 {(l.sp>0).sum()}/{len(l)} 중앙값 {l.sp.median():+.1%}")
