"""고점 대비 -90% 떨어진 코인을 사면? (EP1) 망한 코인 포함 전체 코인으로 검증.
⚠ 데이터: Coin Metrics community API(비상업 라이선스 CC BY-NC). 이 스크립트는 개인 연구용으로 원본을 받아 /tmp에만 저장하고,
   원본은 저장소에 올리지 않는다. 죽은 코인까지 있는 다른 무료·상업 허용 출처를 아직 못 찾아서 거래소 시세로 대체 불가.
규칙: 상장 180일 뒤부터, 고점 대비 -90%(-95%, -97.5%)에 처음 닿은 날 매수. 데이터가 끊긴 코인(30일 넘게 갱신 없음)은 0으로 처리.
실행: python3 calc.py  (첫 실행은 코인 수백 개를 받느라 수십 분)"""
import json, urllib.request, time, os, re, glob
import numpy as np, pandas as pd
OUT = "/tmp/kdl_cm_all"; os.makedirs(OUT, exist_ok=True)
CAT = "https://community-api.coinmetrics.io/v4/catalog-v2/asset-metrics?metrics=PriceUSD&page_size=10000"
cat = [x["asset"] for x in json.load(urllib.request.urlopen(CAT, timeout=60))["data"]]
STABLE = set("usdt usdc dai busd tusd usdp gusd fdusd pyusd usde usds frax lusd susd crvusd gho eurc eurt ageur cusd usdd ust ustc bfusd frxusd usd1 rlusd usdg usdy usdx dola mim fei paxg xaut".split())
WRAP = set("wbtc cbbtc fbtc tbtc weth steth wsteth reth cbeth eeth ethx frxeth bnsol jitosol msol wbeth avaxc avaxp".split())
assets = [a for a in cat if "_" not in a and "." not in a and a not in STABLE and a not in WRAP and not re.fullmatch(r"[a-z]{1,5}x", a) or a in ("btc",)]
assets = [a for a in assets if not re.fullmatch(r"[a-z]{1,5}x", a) or a in ("ftx",)]
print(len(assets))
out = OUT
todo = [a for a in assets if not os.path.exists(f"{out}/{a}.json")]
B = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?metrics=PriceUSD&frequency=1d&page_size=10000&start_time=2013-01-01&assets="
for i in range(0, len(todo), 25):
    grp = todo[i:i+25]; url = B + ",".join(grp); rows = []
    while url:
        for k in range(4):
            try:
                d = json.load(urllib.request.urlopen(url, timeout=60)); break
            except Exception as e:
                time.sleep(3 + 3*k)
        else:
            d = {"data": []}
        rows += d.get("data", []); url = d.get("next_page_url"); time.sleep(0.7)
    by = {a: [] for a in grp}
    for r in rows:
        if r.get("PriceUSD"): by[r["asset"]].append((r["time"][:10], float(r["PriceUSD"])))
    for a, v in by.items(): json.dump(v, open(f"{out}/{a}.json", "w"))
    print(i + len(grp), "/", len(todo), flush=True)

# ---- 사다리(-90/-95/-97.5%) 검증 ----
D = OUT; END = None
S = {}
for f in glob.glob(f"{D}/*.json"):
    v = json.load(open(f))
    if len(v) >= 365:
        s = pd.Series({pd.Timestamp(a): p for a, p in v}).sort_index(); s = s[s > 0]
        if len(s) >= 365: S[os.path.basename(f)[:-5]] = s
btc = S["btc"]; LAST = max(s.index[-1] for s in S.values())
LEVELS = [(-0.90, 2), (-0.95, 5), (-0.975, 10)]
ev = []
for a, s in S.items():
    if a == "btc": continue
    ath = s.cummax(); dd = s / ath - 1; ma = s.rolling(200, min_periods=200).mean()
    for lvl, units in LEVELS:
        hit = dd[(dd <= lvl) & (s.index >= s.index[0] + pd.Timedelta(days=180))]
        if hit.empty: continue
        t = hit.index[0]; p0 = s.loc[t]
        def fwd(days):
            t2 = t + pd.Timedelta(days=days)
            if t2 > LAST: return np.nan
            seg = s.loc[:t2]; return seg.iloc[-1] / p0       # 데이터가 끊긴 코인은 마지막 가격(사실상 사망)
        dead = s.index[-1] < LAST - pd.Timedelta(days=30)
        now = s.iloc[-1] / p0 * (0.0 if dead else 1.0)       # 데이터가 끊긴 코인은 0으로 처리
        mx3 = s.loc[t:t + pd.Timedelta(days=1095)].max() / p0
        b2 = btc.loc[:t + pd.Timedelta(days=730)].iloc[-1] / btc.loc[:t].iloc[-1] if t + pd.Timedelta(days=730) <= LAST else np.nan
        ev.append(dict(coin=a, lvl=lvl, units=units, date=t, year=t.year, x1=fwd(365), x2=fwd(730), x3=fwd(1095),
                       now=now, max3=mx3, dead=dead, btc2=b2))
E = pd.DataFrame(ev); print(f"코인 {len(S)}개 중 이벤트 {len(E)}건, 해당 코인 {E.coin.nunique()}개, 데이터 끊긴(사망) 코인 {E[E.dead].coin.nunique()}개\n")
def summ(g, col):
    x = g[col].dropna()
    if len(x) == 0: return "-"
    w = g.loc[x.index, "units"]
    return (f"n={len(x):4d} 중앙값 {x.median():5.2f}배  손실비율 {(x<1).mean():4.0%}  10배이상 {(x>=10).mean():4.1%}  "
            f"균등투자 합계 {x.mean():5.2f}배  사다리가중 {np.average(x, weights=w):5.2f}배")
for lvl, _ in LEVELS:
    g = E[E.lvl == lvl]; print(f"[고점 대비 {lvl:.1%}에 매수]")
    for c, lab in (("x1","1년 뒤"),("x2","2년 뒤"),("x3","3년 뒤"),("now","현재(사망=0)")): print(f"  {lab:10s} {summ(g, c)}")
    print(f"  3년 안 최고점까지 갔다면: 중앙값 {g.max3.median():.2f}배, 2배 이상 간 비율 {(g.max3>=2).mean():.0%}")
    print(f"  같은 날 BTC를 샀다면 2년 뒤 중앙값 {g.btc2.median():.2f}배\n")
print("[매수 시점(연도)별 2년 뒤 — -90% 이벤트]")
g = E[E.lvl == -0.90]
for y, gg in g.groupby("year"):
    x = gg.x2.dropna()
    if len(x) >= 5: print(f"  {y}: n={len(x):3d} 중앙값 {x.median():.2f}배 평균 {x.mean():5.2f}배 손실 {(x<1).mean():.0%}  (BTC 같은기간 {gg.btc2.median():.2f}배)")
# 사다리 전체: 코인별로 2/5/10 투입 → 현재 가치
tot_in = E.units.sum(); tot_now = (E.units * E.now).sum()
print(f"\n사다리 전체(모든 코인, 사망=0): 투입 {tot_in:.0f} → 현재 {tot_now:.0f} ({tot_now/tot_in:.2f}배)")
top = (E.units * E.now).groupby(E.coin).sum().sort_values(ascending=False)
print(f"현재 가치의 {top.head(10).sum()/tot_now:.0%}가 상위 10개 코인에서 나옴: " + ", ".join(f"{k}" for k in top.head(10).index))

# ---- 언제 사느냐(즉시 vs BTC 200일선 위) ----
bma = btc.rolling(200).mean(); bon = btc > bma
def entries(rule):
    out = []
    for a, s in S.items():
        if a == "btc": continue
        dd = s / s.cummax() - 1; ma = s.rolling(200, min_periods=200).mean()
        hit = dd[(dd <= -0.90) & (s.index >= s.index[0] + pd.Timedelta(days=180))]
        if hit.empty: continue
        t0 = hit.index[0]; seg = s.loc[t0:t0 + pd.Timedelta(days=730)]
        if rule == "즉시": cand = list(seg.index[:1])
        elif rule == "BTC 200일선 위일 때": cand = [t for t in seg.index if bon.get(t, False)][:1]
        else: cand = [t for t in seg.index if bon.get(t, False) and s.loc[t] > ma.loc[t]][:1]
        if not cand: continue
        t = cand[0]; p0 = s.loc[t]; t2 = t + pd.Timedelta(days=730)
        if t2 > LAST: continue
        x = s.loc[:t2].iloc[-1] / p0
        if s.index[-1] < t2: x = 0.0
        bx = btc.loc[:t2].iloc[-1] / btc.loc[:t].iloc[-1]
        out.append((a, t, x, bx))
    return pd.DataFrame(out, columns=["coin", "date", "x2", "btc2"])
print("고점 대비 -90% 도달 후 언제 사느냐 → 2년 뒤 (데이터 끊기면 0)")
for r in ("즉시", "BTC 200일선 위일 때", "BTC와 그 코인 모두 200일선 위일 때"):
    g = entries(r); x = g.x2; trim = x[x <= x.quantile(0.99)].mean()
    print(f"  {r:22s} n={len(g):3d} 중앙값 {x.median():.2f}배  손실 {(x<1).mean():.0%}  평균 {x.mean():5.2f}배  상위1%제외 평균 {trim:.2f}배  | 같은 날 BTC 중앙값 {g.btc2.median():.2f}배")
