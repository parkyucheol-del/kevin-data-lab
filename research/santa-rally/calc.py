"""산타 랠리, 진짜 있나? 12월 마지막 5거래일 + 다음 해 1월 첫 2거래일(7거래일) 미국 주식시장 수익률.
데이터: Ken French 일별 시장 수익률(Mkt-RF + RF = 미국 주식시장 전체, 가치가중, 배당 포함) 1926-07~ (몇 달 늦게 갱신).
S&P500 일별은 이 환경에서 받을 수 없어 '미국 주식시장 전체'로 계산. 비교 대상: 같은 해의 아무 7거래일 구간(전체 겹치는 창).
추가: '산타가 안 오면 다음 해가 나쁘다'는 속설 — 산타 구간 수익이 마이너스였던 해의 다음 해(1~12월) 수익."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
d = P.cache("ffd", P.ken_french_table, "F-F_Research_Data_Factors_daily_CSV.zip")
r = (d["Mkt-RF"] + d["RF"]) / 100
rows = []
for y in range(1926, r.index[-1].year):
    dec = r[f"{y}-12"]; jan = r[f"{y+1}-01"]
    if len(dec) < 5 or len(jan) < 2: continue
    w = pd.concat([dec.iloc[-5:], jan.iloc[:2]])
    nxt = r[str(y + 1)]
    rows.append({"year": y, "santa": (1 + w).prod() - 1, "start": w.index[0].date(), "end": w.index[-1].date(),
                 "next_year": (1 + nxt).prod() - 1 if len(nxt) > 240 else np.nan})
S = pd.DataFrame(rows).set_index("year")
roll7 = (1 + r).rolling(7).apply(np.prod, raw=True) - 1
base = roll7[r.index >= "1926-12-01"]
def show(lab, s, b):
    print(f"{lab}: n={len(s)}, 산타 구간 평균 {s.mean():+.2%}, 중앙값 {s.median():+.2%}, 플러스 비율 {(s>0).mean():.0%} | 아무 7거래일 평균 {b.mean():+.2%}, 플러스 비율 {(b>0).mean():.0%}")
show("1926~", S.santa, base)
for a, b in [(1926, 1969), (1970, 1999), (2000, 2025), (2010, 2025)]:
    s = S.santa.loc[a:b]; bb = base[f"{a}":f"{b+1}-01"]
    show(f"{a}~{b}", s, bb)
print("\n최근 15번:")
for y, row in S.tail(15).iterrows():
    print(f"  {y}-12→{y+1}-01 ({row.start}~{row.end}): {row.santa:+.2%}")
neg = S[S.santa <= 0].next_year.dropna(); pos = S[S.santa > 0].next_year.dropna()
print(f"\n산타 구간 마이너스였던 해 {len(neg)}번 → 다음 해 평균 {neg.mean():+.1%}, 중앙값 {neg.median():+.1%}, 다음 해 마이너스 비율 {(neg<0).mean():.0%}")
print(f"산타 구간 플러스였던 해 {len(pos)}번 → 다음 해 평균 {pos.mean():+.1%}, 중앙값 {pos.median():+.1%}, 다음 해 마이너스 비율 {(pos<0).mean():.0%}")
# 산타 7일 연환산이 아니라 '1년에 한 번 7일'이라 금액 효과: 1만 달러로 매년 산타 구간만 투자했다면
print(f"\n매년 산타 7거래일만 투자(나머지 현금 0%): 1926~ 누적 {(1+S.santa).prod():.1f}배 / 같은 기간 계속 보유 {(1+r['1926-12-20':]).prod():,.0f}배")
print(f"데이터 끝: {r.index[-1].date()}")
