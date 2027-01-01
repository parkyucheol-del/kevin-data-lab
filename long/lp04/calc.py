"""LP04 계산: 데이터로 살아남은 규칙 3개와 그 대가. 실행: python3 long/lp04/calc.py
기본 숫자는 research/{btc-200d-rule,sp500-10m-rule,btc-halving,dca-vs-lump,btc-fear-greed}/calc.py. 비트코인은 2026-12-31 종가까지."""
import sys, os, csv; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..", "..", "research", "_lib"))
import numpy as np, pandas as pd, prices as P
px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")[:"2026-12-31"]; r = px.pct_change().fillna(0); ma = px.rolling(200).mean()
pos = (px > ma).astype(float); pos = pos.where(pos.index.weekday == 0).ffill().shift(1).fillna(0); pos[ma.isna().shift(1, fill_value=True)] = 0
tot = lambda x: (1 + x).prod() - 1
def mdd(x): e = np.concatenate([[1], np.cumprod(1 + np.asarray(x))]); return (e / np.maximum.accumulate(e) - 1).min()
S = "2018-01-01"; h, p = r[S:], pos[S:]; q = h * p; qc = q - p.diff().abs().fillna(0) * .0025; yrs = len(h) / 365.25
print("== 1. 비트코인 200일선 2018-01-01 ~", px.index[-1].date(), "빠진 날", (px.index[-1] - px.index[0]).days + 1 - len(px))
for n, x in (("보유", h), ("규칙", q), ("규칙 비용0.25%", qc)): print(n, f"{1+tot(x):.2f}배 연 {(1+tot(x))**(1/yrs)-1:+.1%} MDD {mdd(x):.1%}")
w = 0
for y in range(2018, 2027):
    a, b = tot(h[str(y)]), tot(q[str(y)]); w += b > a; print(y, f"보유 {a:+.1%} 규칙 {b:+.1%} {'승' if b > a else '패'}")
print("규칙이 이긴 해", w, "/ 9")
tr = []; ent = list(p.index[p.diff() > 0]) + ([p.index[0]] if p.iloc[0] else [])
for t in sorted(ent):
    ex = p[t:][p[t:] == 0]; e = ex.index[0] if len(ex) else None; seg = q[t:e] if e is not None else q[t:]; tr.append((t.date(), None if e is None else e.date(), tot(seg)))
print("거래", len(tr), "이익", sum(x > 0 for *_, x in tr), [(str(a), str(b), f"{x:+.1%}") for a, b, x in tr])
best = max(tr, key=lambda z: z[2]); print("가장 큰 거래", best, "빼면", f"{(1+tot(q))/(1+best[2]):.2f}배", "| 곱 확인", f"{np.prod([1+x for *_, x in tr]):.2f}")
print("보유에서도 같은 기간 빼면", f"{(1+tot(h))/(1+best[2]):.2f}배")
print("이익 거래 평균", f"{np.mean([x for *_, x in tr if x>0]):+.0%} 손실 거래 평균 {np.mean([x for *_, x in tr if x<=0]):+.0%} 손실 범위 {min(x for *_, x in tr):+.0%}")
rng = np.random.default_rng(4)
def luck(ret, cash, sig, name, years):
    """규칙의 보유/현금 순서는 그대로 두고 시작점만 통째로 밀어 본다(순환 이동, 가능한 모든 이동). 시점이 의미 없다면 진짜 규칙도 그 사이 평범한 자리에 있어야 한다."""
    ret, cash, sig = map(np.asarray, (ret, cash, sig)); n = len(ret); real = np.where(sig > 0, ret, cash); R = 1 + tot(real); M = mdd(real); A = []; B = []
    for k in range(1, n):
        x = np.where(np.roll(sig, k) > 0, ret, cash); A.append(1 + tot(x)); B.append(mdd(x))
    A, B = np.array(A), np.array(B); print(name, f"이동 {len(A)}개 | 진짜 {R:.2f}배 MDD {M:.1%} | 무작위 중앙값 {np.median(A):.2f}배 MDD {np.median(B):.1%} | 수익이 진짜보다 좋은 비율 {(A>=R).mean():.1%} | 낙폭이 진짜보다 얕은 비율 {(B>=M).mean():.1%}")
print(f"오늘 {px.index[-1].date()} 종가 {px.iloc[-1]:,.0f} 200일선 {ma.iloc[-1]:,.0f} {px.iloc[-1]/ma.iloc[-1]-1:+.1%} 고점대비 {px.iloc[-1]/px.max()-1:+.1%}")
print("== 2. 운 검사"); luck(h, h * 0, p, "비트코인 2018~", yrs); luck(r["2016-03-01":], r["2016-03-01":] * 0, pos["2016-03-01":], "비트코인 2016-03~(민감도)", 0)
sp = P.cache("shiller", P.shiller_monthly); s = sp.SP500.astype(float); dv = sp.Dividend.astype(float).ffill()
tb = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip")["RF"] / 100
d = pd.DataFrame({"tr": (s + dv / 12) / s.shift(1) - 1, "sig": (s > s.rolling(10).mean()).shift(1)}).dropna(); d["tb"] = tb.reindex(d.index).ffill(); d = d.dropna(); d["rule"] = np.where(d.sig.astype(bool), d.tr, d.tb)
for a in ("1927", "1990"):
    z = d[a:"2026-12"]; luck(z.tr, z.tb, z.sig.astype(float), f"S&P {a}~", 0)
print("== 3. S&P 10개월선")
for a in ("1927", "1990", "2010"):
    z = d[a:"2026-12"]; n = len(z) / 12; print(a, len(z), *(f"{k} {1+tot(z[c]):.2f}배 연 {(1+tot(z[c]))**(1/n)-1:+.1%} MDD {mdd(z[c]):.1%} |" for k, c in (("보유", "tr"), ("규칙", "rule"))), "현금 비율", f"{1-z.sig.mean():.0%}")
z = d["1990":"2026-12"]; Y = z.groupby(z.index.year)[["tr", "rule"]].apply(lambda g: pd.Series({"h": tot(g.tr), "r": tot(g.rule)})); df = Y.r - Y.h
print("해별 1990~: 승", (df > .0005).sum(), "무", (df.abs() <= .0005).sum(), "패", (df < -.0005).sum(), "/", len(Y)); print("이긴 해", [(y, f"{Y.h[y]:+.0%}→{Y.r[y]:+.0%}") for y in Y.index[df > .0005]]); print("진 해", [(y, f"{Y.h[y]:+.0%}→{Y.r[y]:+.0%}") for y in Y.index[df < -.0005]])
g = z.sig.astype(int); st = z.index[(g.diff() > 0)]; T = []
for t in ([z.index[0]] if g.iloc[0] else []) + list(st):
    e = g[t:][g[t:] == 0]; T.append(tot(z.tr[t:e.index[0]][:-1]) if len(e) else tot(z.tr[t:]))
print("보유 구간", len(T), "이익", sum(x > 0 for x in T)); ex = z.index[g.diff() < 0]; C = []
for t in ex:
    e = g[t:][g[t:] == 1]; m = z[t:e.index[0]][:-1] if len(e) else z[t:]; C.append((str(t.date())[:7], len(m), tot(m.tr), tot(m.rule)))
print("현금 구간", len(C), "현금이 나았던 것", sum(c > a for *_, a, c in C)); print([(t, n, f"{a:+.0%}") for t, n, a, c in C])
with open(os.path.join(D, "sp_dd.csv"), "w", newline="") as f:
    o = csv.writer(f); o.writerow(["month", "hold", "rule"]); eh = np.cumprod(1 + z.tr); er = np.cumprod(1 + z.rule)
    for m, a, b in zip(z.index, eh / np.maximum.accumulate(eh) * 100, er / np.maximum.accumulate(er) * 100): o.writerow([m.strftime("%Y-%m"), round(a, 1), round(b, 1)])
print("최근", s.index[-1].date(), f"{s.iloc[-1]:,.0f} 10개월 평균 {s.rolling(10).mean().iloc[-1]:,.0f} {s.iloc[-1]/s.rolling(10).mean().iloc[-1]-1:+.1%}")
print("== 4. 반감기"); f = (px.shift(-365) / px).dropna(); up = (f > 1).mean(); print(f"아무 날 1년 뒤 플러스 {up:.1%} (n={len(f)}) → 세 번 연속 {up**3:.1%} | 중앙값 {f.median():.2f}배")
H = [f.asof(pd.Timestamp(t)) for t in ("2016-07-09", "2020-05-11", "2024-04-20")]; print("반감기 1년", [f"{x:.2f}" for x in H], "| 아무 날보다 높은 순위", [f"{(f<x).mean():.0%}" for x in H])
mx = f.index; span = [(pd.Timestamp("2020-05-11") - pd.Timestamp("2016-07-09")).days, (pd.Timestamp("2024-04-20") - pd.Timestamp("2020-05-11")).days]
ok = [all(f.get(t + pd.Timedelta(days=k), np.nan) > 1 for k in (0, span[0], sum(span))) for t in mx if t + pd.Timedelta(days=sum(span)) <= mx[-1]]; print("같은 4년 간격으로 다른 날 셋을 골랐을 때 셋 다 오른 비율", f"{np.mean(ok):.0%} ({len(ok)}가지)")
