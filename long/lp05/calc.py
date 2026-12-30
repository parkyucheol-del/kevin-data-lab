"""LP05 추가 계산: 주식, 최고가인데 지금 사도 될까? — 최고가 매수 · 떨어지길 기다리기 · CAPE · 10개월선.
기본 숫자는 research/{cape-10y,sp500-10m-rule}/calc.py. 실행: python3 long/lp05/calc.py"""
import sys, os; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "research", "_lib"); sys.path.insert(0, R)
import numpy as np, pandas as pd, prices as P
D = P.cache("ff3d", P.ken_french_table, "F-F_Research_Data_Factors_daily_CSV.zip") / 100
r = D["Mkt-RF"] + D["RF"]; rf = D["RF"]
E = (1 + r).cumprod(); C = (1 + rf).cumprod(); ath = E >= E.cummax()
print("Ken French 일별", E.index[0].date(), "~", E.index[-1].date(), len(E), "일 | 최고가인 날", int(ath.sum()), f"{ath.mean():.1%}")
A = {}
print("== 1. 최고가인 날 사기 vs 아무 날 (배당 포함 지수, 명목)")
for a in ["1926", "1950", "2000", "2010"]:
    for n, l in [(252, "1년"), (756, "3년"), (1260, "5년")]:
        f = (E.shift(-n) / E - 1)[a:].dropna(); m = ath.reindex(f.index)
        print(f"{a}~ {l}: 최고가 {m.sum()}일 중앙값 {f[m].median():+.1%} 평균 {f[m].mean():+.1%} 손실 {(f[m]<0).mean():.1%} | 아무 날 {len(f)}일 {f.median():+.1%} 평균 {f.mean():+.1%} 손실 {(f<0).mean():.1%} | 최고가 아닌 날 {f[~m].median():+.1%} 손실 {(f[~m]<0).mean():.1%}")
print("최악의 최고가 매수일:")
for n, l in [(252, "1년"), (1260, "5년")]:
    f = (E.shift(-n) / E - 1).dropna()[ath]; print(l, f.idxmin().date(), f"{f.min():+.1%}")
for t in ["1929-09-03", "2000-03-24", "2007-10-09"]:
    k = E[:t][ath[:t]].index[-1]; low = E[k:][:2520].min() / E[k] - 1; rec = E[k:][1:]; rec = rec[rec >= E[k]]
    after = E[k:][1:]; dip = after[after < E[k]*0.8]; t2 = after[dip.index[0]:]; t2 = t2[t2 >= E[k]]
    print("고점", k.date(), f"최저 {low:.0%} 회복 {t2.index[0].date()} ({(t2.index[0]-k).days/365.25:.1f}년)")
print("== 2. 떨어지길 기다리기: 최고가인 날 목돈. 바로 사기 vs 고점 대비 -x% 올 때까지 현금(단기국채)")
def wait(a, x, horizon):
    Ev, Cv = E[a:].values, C[a:].values; at = ath[a:].values; n = len(Ev); peak = E.cummax()[a:].values; dd = Ev / peak - 1
    hit = np.where(dd <= -x, np.arange(n), n + 10**9); nxt = np.minimum.accumulate(hit[::-1])[::-1]
    o = []
    for i in np.where(at)[0]:
        e = i + horizon
        if e >= n: break
        j = nxt[i]; now = Ev[e] / Ev[i]
        w = (Cv[j] / Cv[i]) * (Ev[e] / Ev[j]) if j <= e else Cv[e] / Cv[i]
        o.append((i, now, w, j - i if j <= e else np.nan, Ev[j] / Ev[i] if j < n else np.nan))
    return pd.DataFrame(o, columns=["i", "now", "w", "days", "px"])
for a in ["1926", "1950", "1990", "2010"]:
    for x in (.05, .1, .2):
        for h, l in [(252, "1년"), (1260, "5년")]:
            d = wait(a, x, h)
            print(f"{a}~ -{x:.0%} 기다리기 {l}: {len(d)}번 바로 승 {(d.now>d.w).mean():.0%} | 중앙값 바로 {d.now.median()-1:+.1%} 기다림 {d.w.median()-1:+.1%} | {l} 안에 기회 옴 {d.days.notna().mean():.0%} 대기 중앙값 {d.days.median()/21:.0f}개월 | 기회 온 경우 산 값이 처음보다 비쌈 {(d.px[d.days.notna()]>1).mean():.0%}")
pk = E.cummax(); dd = E / pk - 1
print("== 최근 상태", E.index[-1].date(), f"고점 대비 {dd.iloc[-1]:.1%}")
print("== 3. CAPE")
sp = P.cache("shiller", P.shiller_monthly); px = sp.SP500.astype(float); dv = sp.Dividend.astype(float).ffill()
cape = pd.to_numeric(sp.PE10, errors="coerce"); tr = (px + dv / 12) / px.shift(1) - 1; TR = (1 + tr.fillna(0)).cumprod()
rp = sp["Real Price"].astype(float); rd = sp["Real Dividend"].astype(float).ffill().fillna(0); RT = ((rp + rd / 12) / rp.shift(1)).fillna(1).cumprod()
F = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip") / 100; tb = F["RF"].reindex(tr.index).ffill()
print("Shiller 마지막", px.index[-1].date(), "CAPE", cape.dropna().iloc[-1], cape.dropna().index[-1].date(), "| 배당 마지막", sp.Dividend.replace(0, np.nan).last_valid_index())
f10 = (RT.shift(-120) / RT) ** .1 - 1
for a, b in [("1881", "2100"), ("1950", "2100")]:
    d = pd.DataFrame({"c": cape, "f": f10})[a:].dropna()
    for lo, hi in [(0, 15), (15, 20), (20, 25), (25, 30), (30, 35), (35, 99)]:
        s = d[(d.c >= lo) & (d.c < hi)].f; print(a, lo, hi, len(s), f"{s.median():+.1%} 마이너스 {(s<0).mean():.0%} 최소 {s.min():+.1%} 최대 {s.max():+.1%}" if len(s) else "-")
d = pd.DataFrame({"c": cape, "f": f10}).dropna(); print("35+ 달:", d[d.c >= 35].index.strftime("%Y-%m").tolist())
d30 = d[(d.c >= 30)]; print("30+ 연도별", d30.groupby(d30.index.year).f.agg(["count", "median"]).round(3).to_dict())
print("CAPE 규칙(지난달 CAPE>x면 현금) vs 보유")
def st(x): e = (1 + x).cumprod(); return e.iloc[-1], e.iloc[-1] ** (12 / len(x)) - 1, (e / e.cummax() - 1).min()
for a in ["1927", "1990", "2010"]:
    q = pd.DataFrame({"tr": tr, "tb": tb, "c": cape.shift(1)})[a:].dropna()
    print(a, "보유 %.1f배 연%+.1f%% MDD %.0f%%" % (st(q.tr)[0], st(q.tr)[1]*100, st(q.tr)[2]*100))
    for x in (25, 30, 35):
        s = pd.Series(np.where(q.c > x, q.tb, q.tr), q.index); z = st(s); print(f"  CAPE>{x} 현금: {z[0]:.1f}배 연{z[1]:+.1%} MDD {z[2]:.0%} 현금 {(q.c>x).mean():.0%}")
for x in (25, 30):
    for since in ["1990", "2009-06"]:
        c = cape[since:]; k = c[c > x].index[0]; print(f"CAPE {x} 넘은 첫 달 {since}~: {k.date()} 이후 보유 {TR.iloc[-1]/TR[k]:.2f}배 연 {(TR.iloc[-1]/TR[k])**(365.25/(TR.index[-1]-k).days)-1:+.1%} 현금 {(1+tb[k:]).prod():.2f}배")
print("2010~ CAPE>25 비율", f"{(cape['2010':]>25).mean():.0%}", "2015~", f"{(cape['2015':]>25).mean():.0%}")
print("== 4. 10개월선")
sig = (px > px.rolling(10).mean()).shift(1); q = pd.DataFrame({"tr": tr, "tb": tb, "s": sig}).dropna(); q["rule"] = np.where(q.s.astype(bool), q.tr, q.tb)
for a in ["1927", "1990", "2010"]:
    d = q[a:]; print(a, "보유 %.1f배 연%+.1f%% MDD %.0f%%" % (st(d.tr)[0], st(d.tr)[1]*100, st(d.tr)[2]*100), "규칙 %.1f배 연%+.1f%% MDD %.0f%%" % (st(d.rule)[0], st(d.rule)[1]*100, st(d.rule)[2]*100))
Y = q.groupby(q.index.year)[["tr", "rule"]].apply(lambda g: (1 + g).prod() - 1); w = Y.rule > Y.tr + 1e-9; t = (Y.rule - Y.tr).abs() < 1e-9
print("연도별 규칙 승", int(w.sum()), "무", int(t.sum()), "전체", len(Y), "| 1990~ 승", int(w.loc[1990:].sum()), "무", int(t.loc[1990:].sum()), len(Y.loc[1990:]), "| 2010~ 승", Y.loc[2010:][w.loc[2010:]].index.tolist(), "무", Y.loc[2010:][t.loc[2010:]].index.tolist(), len(Y.loc[2010:]))
print("규칙 n 민감도"); 
for n in (6, 8, 10, 12):
    s = (px > px.rolling(n).mean()).shift(1); z = pd.Series(np.where(s.astype("boolean").fillna(False).astype(bool), tr, tb), tr.index); print(n, [f"{a}: 연{st(z[a:].dropna())[1]:+.1%} MDD {st(z[a:].dropna())[2]:.0%}" for a in ("1927", "1990", "2010")])
print("최근", px.tail(3).round(0).to_dict(), f"10개월 평균 {px.rolling(10).mean().iloc[-1]:,.0f}", "최고 월평균?", px.idxmax().date())
print("10개월선 위 비율: CAPE>35일 때", f"{(px>px.rolling(10).mean())[cape>35].mean():.0%}")

print("== 5. 배당 뺀 가격 기준으로 다시 (사람들이 보는 '최고가'와 '떨어진 가격'). 일별 배당 = Shiller 배당수익률/252 로 근사")
dy = (sp.Dividend.replace(0, np.nan).astype(float).ffill() / px).reindex(E.index, method="ffill")
G = (1 + r - dy / 252).cumprod(); gp = G.cummax(); gath = G >= gp
print("가격 최고가인 날", int(gath.sum()), f"{gath.mean():.1%} / 근사 지수 최종 {G.iloc[-1]:.0f}, Shiller 가격 배수 {px['2026-10-01']/px['1926-07-01']:.0f}, 근사 {G.iloc[-1]/G.iloc[20]:.0f}")
for a in ["1926", "1950", "1990", "2010"]:
    for n, l in [(252, "1년"), (1260, "5년")]:
        f = (E.shift(-n) / E - 1)[a:].dropna(); m = gath.reindex(f.index)
        print(f"{a}~ {l}: 최고가 {m.sum()}일 중앙값 {f[m].median():+.1%} 손실 {(f[m]<0).mean():.1%} | 아무 날 {len(f)}일 {f.median():+.1%} 손실 {(f<0).mean():.1%}")
def wait2(a, x, horizon):
    Ev, Cv, Gv, gpv, at = [z[a:].values for z in (E, C, G, gp, gath)]; n = len(Ev)
    hit = np.where(Gv / gpv - 1 <= -x, np.arange(n), 10**9); nxt = np.minimum.accumulate(hit[::-1])[::-1]; o = []
    for i in np.where(at)[0]:
        e = i + horizon
        if e >= n: break
        j = nxt[i]; ok = j <= e
        o.append((Ev[e] / Ev[i], (Cv[j] / Cv[i]) * (Ev[e] / Ev[j]) if ok else Cv[e] / Cv[i], j - i if ok else np.nan, Gv[j] / Gv[i] if ok else np.nan, i))
    return pd.DataFrame(o, columns=["now", "w", "days", "px", "i"])
for a in ["1926", "1950", "1990", "2010"]:
    for x in (.05, .1, .15, .2):
        for h, l in [(252, "1년"), (1260, "5년")]:
            d = wait2(a, x, h); k = d.days.notna()
            print(f"{a}~ -{x:.0%} {l}: {len(d)}번 바로 승 {(d.now>d.w).mean():.0%} 중앙값 바로 {d.now.median()-1:+.1%} 기다림 {d.w.median()-1:+.1%} | 기회 {k.mean():.0%} 대기 {d.days.median()/21:.0f}개월 | 더 비싸게 삼(기회 온 것 중) {(d.px[k]>1).mean():.0%} (전체 중 더 싸게 산 비율 {(d.px<1).mean():.0%}) 산값 중앙값 {d.px.median()-1:+.1%}")
for t in ["1929-09-10", "2000-03-27", "2007-10-12", "2020-02-20", "2022-01-05"]:
    k = G[:t][gath[:t]].index[-1]; aft = E[k:]; g2 = G[k:]; dip = g2[g2 < G[k] * .9].index[0]
    rt = aft[dip:]; rt = rt[rt >= E[k]].index[0]; rg = g2[dip:]; rg = rg[rg >= G[k]]
    print("고점", k.date(), f"최저(가격) {g2[:rg.index[0]].min()/G[k]-1:.0%} | 배당 포함 회복 {rt.date()} {(rt-k).days/365.25:.1f}년 | 가격 회복 {rg.index[0].date()} {(rg.index[0]-k).days/365.25:.1f}년")
print("== 6. 평균 비교·민감도·CAPE 순위·그래프")
for x in (.05, .1, .15, .2):
    for a in ("1926", "1950"):
        d = wait2(a, x, 1260); print(a, f"-{x:.0%} 5년 평균 바로 {d.now.mean()-1:+.1%} 기다림 {d.w.mean()-1:+.1%} | 하위10% {d.now.quantile(.1)-1:+.1%} / {d.w.quantile(.1)-1:+.1%}")
c = cape.dropna(); print("CAPE 최고", c.idxmax().date(), f"{c.max():.1f}, 지금보다 높았던 달 {(c>c.iloc[-1]).sum()}개", c[c > c.iloc[-1]].index[0].date(), "~", c[c > c.iloc[-1]].index[-1].date(), f"장기 중앙값 {c.median():.1f}, 25 초과 비율 {(c>25).mean():.0%}")
q = pd.DataFrame({"tr": tr, "tb": tb, "c": cape.shift(1), "s": sig})["1990":].dropna()
g = pd.DataFrame({"hold": q.tr, "ma10": np.where(q.s.astype(bool), q.tr, q.tb), "cape25": np.where(q.c > 25, q.tb, q.tr)}, index=q.index)
g = (1 + g).cumprod(); print(g.tail(2)); g[g.index.month.isin([6, 12])].round(3).to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "growth.csv"))
for y in ("1990", "2000", "2010"):
    m = pd.DataFrame({"tr": tr, "tb": tb, "c": cape.shift(1)})[y:].dropna(); s = np.where(m.c > 25, m.tb, m.tr); print(y, "~ CAPE25 규칙", f"{np.prod(1+s):.1f}배 vs {np.prod(1+m.tr):.1f}배")
print("1950~ CAPE>25", [f"{np.prod(1+np.where(m.c>x, m.tb, m.tr)):.0f}" for m in [pd.DataFrame({'tr': tr, 'tb': tb, 'c': cape.shift(1)})['1950':].dropna()] for x in (25, 30, 35, 999)])
print("2000-03 이후 10년 실질", f"{(RT['2010-03-01']/RT['2000-03-01'])-1:+.0%}", "2000-03~2026-12 명목", f"{TR.iloc[-1]/TR['2000-03-01']:.1f}배")
print("== 7. 화면 숫자 소수점")
for lab, a, b in [("닷컴", "2000-09", "2002-09"), ("금융위기", "2007-10", "2009-02"), ("코로나", "2020-02", "2020-03"), ("2022", "2022-01", "2022-09")]:
    d = pd.DataFrame({"tr": tr, "tb": tb, "s": sig}).dropna()[a:b]; print(lab, f"보유 {(1+d.tr).prod()-1:+.1%} 규칙 {(1+pd.Series(np.where(d.s.astype(bool), d.tr, d.tb))).prod()-1:+.1%}")
ff = (E.shift(-1260) / E - 1).dropna(); m = gath.reindex(ff.index); bad = ff[m & (ff < 0)]; print("5년 뒤 손실 난 최고가일: 연도별", bad.groupby(bad.index.year).size().to_dict())
x35 = f10[cape >= 35].dropna(); print("CAPE 35+ 10년 뒤 마이너스", int((x35 < 0).sum()), "/", len(x35), "| 1990~ 25 초과 연속 구간", [str(t.date()) for t in cape["1990":][(cape["1990":] > 25) & ~(cape["1990":].shift(1) > 25)].index])
