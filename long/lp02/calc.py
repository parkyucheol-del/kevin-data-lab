"""LP02 추가 계산: 네 가지 매수 방법을 같은 자로 비교 + 민감도 + 오늘 상태.
기본 숫자는 research/{btc-200d-rule,dca-vs-lump,btc-fear-greed,btc-halving}/calc.py. 실행: python3 long/lp02/calc.py"""
import sys, os; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "research", "_lib"); sys.path.insert(0, R)
import numpy as np, pandas as pd, prices as P
px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")
fg = P.cache("fng", P.fear_greed); fg.index = fg.index.normalize(); fg = fg[~fg.index.duplicated()]
r = px.pct_change().fillna(0)
def rule(n=200, wd=0, cost=0.0):
    ma = px.rolling(n).mean(); sig = (px > ma).astype(float)
    pos = sig.where(sig.index.weekday == wd).ffill().shift(1).fillna(0) if wd is not None else sig.shift(1).fillna(0)
    pos[ma.isna().shift(1, fill_value=True)] = 0
    return pos, pos * r - pos.diff().abs().fillna(0) * cost
def mdd(x): e = (1 + x).cumprod(); return (e / e.cummax() - 1).min()
def tot(x): return (1 + x).prod() - 1
print("== 연도별 보유 vs 규칙(월요일, 200일, 비용 0 / 0.25%)")
_, a = rule(); _, b = rule(cost=.0025); pos, _ = rule()
for y in range(2016, 2027): print(y, f"보유 {tot(r[str(y)]):+.1%} 규칙 {tot(a[str(y)]):+.1%} 비용 {tot(b[str(y)]):+.1%} 전환 {int((pos[str(y)].diff().abs()>0).sum())}")
print("== 요일 민감도 (2022년, 2018~ 배수·MDD)")
for wd in [0,1,2,3,4,5,6,None]:
    _, x = rule(wd=wd); print("매일" if wd is None else "월화수목금토일"[wd], f"2022 {tot(x['2022']):+.1%} | 2018 {tot(x['2018']):+.1%} | 2018~ {1+tot(x['2018-01-01':]):.2f}배 MDD {mdd(x['2018-01-01':]):.0%}")
print("== 일수 민감도")
for n in [100,150,180,200,220,250]:
    _, x = rule(n); print(n, f"2022 {tot(x['2022']):+.1%} | 2018~ {1+tot(x['2018-01-01':]):.2f}배 MDD {mdd(x['2018-01-01':]):.0%}")
print("보유 2018~", f"{1+tot(r['2018-01-01':]):.2f}배 MDD {mdd(r['2018-01-01':]):.0%}")
for n0 in ("2018-01-01",):
    for nm, x in (("보유", r), ("규칙", a)):
        e = (1 + x[n0:]).cumprod(); dd = e / e.cummax() - 1; t = dd.idxmin(); print(nm, "최대낙폭", e[:t].idxmax().date(), "→", t.date(), f"{dd.min():.1%}")
print("== 규칙 거래 승패 (2018~)")
p = pos["2018-01-01":]; ent = p.index[(p.diff() > 0)]; w = []
for t in ent:
    ex = p[t:][p[t:] == 0]; e = ex.index[0] if len(ex) else p.index[-1]; seg = r[t:e]; seg = seg[p[t:e] > 0]; w.append((t.date(), tot(seg)))
print(len(w), "번 진입, 이익", sum(x > 0 for _, x in w), [(str(d), f"{x:+.0%}") for d, x in w])
ma = px.rolling(200).mean(); f = px.shift(-365) / px - 1; ab = px > ma
print("== 1년 뒤 중앙값·플러스비율 (2018-02~)")
D = pd.DataFrame({"p": px, "f": f, "fg": fg, "ab": ab, "ma": ma}).dropna()
def s(m, l):
    d = D[m]; ep = (d.index.to_series().diff().dt.days > 30).sum() + 1; print(l, len(d), "일", f"중앙값 {d.f.median():+.1%} 플러스 {(d.f>0).mean():.0%} 덩어리 {ep}")
s(D.fg > -1, "아무 날"); s(D.ab, "200일선 위"); s(~D.ab, "200일선 아래"); ef = D.fg <= 20
s(ef, "극단공포"); s(ef & ~D.ab, "극단공포&아래"); s(ef & D.ab, "극단공포&위")
A = pd.DataFrame({"fg": fg, "ab": ab, "ma": ma}).dropna(); e = A[A.fg <= 20]; print("극단공포 중 200일선 아래 비율", f"{(~e.ab).mean():.0%} ({(~e.ab).sum()}/{len(e)})")
print("== 극단공포에 산 결과, 시작 해별 1년 뒤 중앙값"); print(D[ef].groupby(D[ef].index.year).f.agg(["count", "median"]))
print("== 반감기 고점 뒤")
for h in ["2016-07-09", "2020-05-11", "2024-04-20"]:
    t = pd.Timestamp(h); seg = px[t:t + pd.Timedelta(days=730)]; k = seg.idxmax(); after = px[k:k + pd.Timedelta(days=730)]
    t18 = t + pd.Timedelta(days=540); g = px.asof(t18 + pd.Timedelta(days=365)) / px.asof(t18) - 1 if t18 + pd.Timedelta(days=365) <= px.index[-1] else np.nan
    t1 = t + pd.Timedelta(days=365); t2 = t1 + pd.Timedelta(days=365)
    print(h, "고점", k.date(), f"{(k-t).days}일 | 고점 뒤 최저 {after.min()/px[k]-1:.0%} {after.idxmin().date()} | 540일째 사서 1년 {g:+.0%} | 1년째 사서 다음 1년 {px.asof(t2)/px.asof(t1)-1:+.0%}")
s1 = (px.shift(-365) / px)["2015-07":].dropna(); print("아무 날 1년 뒤 (2015-07~): 중앙값", f"{s1.median():.2f}배, 플러스 {(s1>1).mean():.0%}, n={len(s1)}")
print("다음 반감기까지: 직전 2024-04-20 이후", (px.index[-1] - pd.Timestamp("2024-04-20")).days, "일")
print("== 오늘", px.index[-1].date(), f"{px.iloc[-1]:,.0f} 200일선 {ma.iloc[-1]:,.0f} {px.iloc[-1]/ma.iloc[-1]-1:.1%} 공포 {fg.iloc[-1]} {fg.index[-1].date()} 고점대비 {px.iloc[-1]/px.max()-1:.0%}")
print("규칙 현금 시작:", pos[pos.diff() < 0].index[-1].date(), "그 뒤 가격", f"{px.iloc[-1]/px[pos[pos.diff()<0].index[-1]]-1:+.0%}")
q = a["2018-01-01":]; h = r["2018-01-01":]
E = pd.DataFrame({"h": (1 + h).cumprod(), "r": (1 + q).cumprod()}).resample("MS").first(); E.loc[px.index[-1]] = [(1 + h).prod(), (1 + q).prod()]
