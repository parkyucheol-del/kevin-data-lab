"""적립식(12개월 나눠 사기) vs 한 번에(몰빵) — 미국 주식시장 전체와 비트코인.
방법: 같은 돈(12단위)을 ① 첫 달에 전부 투자 ② 매달 1단위씩 12개월에 나눠 투자(아직 안 산 돈은 현금 = 미국 단기국채 금리).
12개월째 끝에서 두 방법의 평가액 비교. 그 뒤는 둘 다 전부 투자된 상태라 비율이 그대로 유지되므로 이 시점 비교 = 이후 비교.
시작 달을 한 달씩 옮겨 가며 전부 계산(겹치는 구간). 수수료·세금 미반영.
데이터: Ken French 월별 미국 주식시장(Mkt-RF+RF, 배당 포함, 현금 = RF) 1926-07~최신,
        Coinbase BTC-USD 일봉 → 월말 종가 2015-07~최신 완결 월, 비트코인 현금 = FRED TB3MS(3개월 국채)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P

N = 12


def compare(r, rf, label):
    r, rf = r.values, rf.values; idx = r.__len__()
    rows = []
    for s in range(0, idx - N + 1):
        rr, cc = r[s:s + N], rf[s:s + N]
        ls = N * np.prod(1 + rr)
        dca = sum(np.prod(1 + cc[:k]) * np.prod(1 + rr[k:]) for k in range(N))
        rows.append((s, ls / N - 1, dca / N - 1))
    return rows


def report(label, dates, rows):
    D = pd.DataFrame(rows, columns=["s", "ls", "dca"]); D["start"] = [dates[i] for i in D.s]; D = D.set_index("start")
    D["diff"] = D.ls - D.dca; win = (D["diff"] > 0).mean()
    print(f"\n[{label}] 시작 달 {D.index[0]:%Y-%m}~{D.index[-1]:%Y-%m}, {len(D)}번")
    print(f"  몰빵이 이긴 비율 {win:.0%} ({(D['diff']>0).sum()}번) / 적립식 {1-win:.0%}")
    print(f"  12개월 뒤 평균 수익: 몰빵 {D.ls.mean():+.1%}, 적립식 {D.dca.mean():+.1%}, 평균 차이 {D['diff'].mean():+.1%}p, 중앙값 차이 {D['diff'].median():+.1%}p")
    print(f"  최악의 12개월: 몰빵 {D.ls.min():+.1%} ({D.ls.idxmin():%Y-%m} 시작), 적립식 {D.dca.min():+.1%} ({D.dca.idxmin():%Y-%m} 시작)")
    print(f"  손실 난 비율: 몰빵 {(D.ls<0).mean():.0%}, 적립식 {(D.dca<0).mean():.0%}")
    print(f"  적립식이 가장 크게 이긴 때 {D['diff'].idxmin():%Y-%m} ({-D['diff'].min():+.1%}p), 몰빵이 가장 크게 이긴 때 {D['diff'].idxmax():%Y-%m} ({D['diff'].max():+.1%}p)")
    return D


F = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip") / 100
m, rf = F["Mkt-RF"] + F["RF"], F["RF"]
print("Ken French 마지막 달:", F.index[-1].strftime("%Y-%m"))
D = report("미국 주식 전체", m.index, compare(m, rf, "us"))
for a, b in [("1926", "1999"), ("2000", "2100"), ("2015", "2100")]:
    d = D.loc[a:b]; print(f"  {a}~: 몰빵 승 {(d['diff']>0).mean():.0%} ({len(d)}번), 평균 차이 {d['diff'].mean():+.1%}p, "
                          f"손실 비율 몰빵 {(d.ls<0).mean():.0%} / 적립 {(d.dca<0).mean():.0%}")
for y in ["2007-10", "2008-01", "2021-12"]:
    if y in D.index.strftime("%Y-%m"):
        x = D.loc[y].iloc[0]; print(f"  {y} 시작: 몰빵 {x.ls:+.1%} / 적립식 {x.dca:+.1%}")

btc = P.cache("btc", P.coinbase_daily, "BTC-USD")
mc = btc.resample("ME").last()
last_full = (pd.Timestamp.now("UTC").tz_localize(None).normalize() - pd.offsets.MonthBegin(1)) - pd.Timedelta(days=1)
mc = mc[mc.index <= last_full]
br = mc.pct_change().dropna()  # 2015-08 ~
tb = P.fred("TB3MS") / 100 / 12; tb.index = tb.index + pd.offsets.MonthEnd(0)
brf = tb.reindex(br.index).ffill()
print("\n비트코인 월 수익 기간:", br.index[0].strftime("%Y-%m"), "~", br.index[-1].strftime("%Y-%m"))
B = report("비트코인", br.index, compare(br, brf, "btc"))
for a, b in [("2015", "2100"), ("2020", "2100"), ("2022", "2100")]:
    d = B.loc[a:b]; print(f"  {a}~: 몰빵 승 {(d['diff']>0).mean():.0%} ({len(d)}번), 평균 차이 {d['diff'].mean():+.1%}p")
for y in ["2017-12", "2021-11", "2018-01"]:
    x = B.loc[y].iloc[0]; print(f"  {y} 시작: 몰빵 {x.ls:+.1%} / 적립식 {x.dca:+.1%}")
