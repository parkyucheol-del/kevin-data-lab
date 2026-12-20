"""'비트코인 다음 달 범위' 예측은 맞을까? 지난 365일 일별 변동성으로 만든 80% 가격 범위가 실제로 몇 % 맞았나,
그리고 '오를까?'는 그냥 기준선(과거 상승 비율)보다 잘 맞힐 수 있나.
범위: 로그수익률 표준편차 × √h, 중앙 0, 10%~90% 분위(정규 가정 z=1.2816). 매일 갱신, 겹치는 표본.
데이터: Coinbase BTC-USD 일봉(2015-07~), 평가는 2017-01부터."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
import numpy as np, pandas as pd, prices as P
px = P.cache("cb_BTC-USD", P.coinbase_daily, "BTC-USD")
lr = np.log(px).diff(); vol = lr.rolling(365).std()
for h in (30, 90, 180):
    f = np.log(px.shift(-h) / px)
    lo, hi = -1.2816 * vol * np.sqrt(h), 1.2816 * vol * np.sqrt(h)
    m = f.notna() & vol.notna() & (px.index >= "2017-01-01")
    cov = ((f > lo) & (f < hi))[m].mean()
    width = (np.exp(hi) - np.exp(lo))[m].median()
    up = (f[m] > 0)
    # '기준선' = 그 시점까지의 과거 h일 상승 비율로 확률을 말했을 때와, 항상 50%를 말했을 때 Brier 비교
    past = (np.log(px / px.shift(h)) > 0).astype(float).expanding().mean().shift(h)
    b_base = ((past[m] - up.astype(float)) ** 2).mean(); b_half = ((0.5 - up.astype(float)) ** 2).mean()
    # 단순 추세 지표(가격 > 200일선이면 상승 쪽 60%, 아니면 40%)가 기준선을 이기나
    trend = np.where(px > px.rolling(200).mean(), 0.6, 0.4)
    b_tr = ((pd.Series(trend, index=px.index)[m] - up.astype(float)) ** 2).mean()
    print(f"{h}일: 80% 범위 적중 {cov:.1%} (폭 중앙값 ×{width:.2f}) | 실제 상승 비율 {up.mean():.0%} | Brier 기준선 {b_base:.3f}, 50% {b_half:.3f}, 200일선 추세 {b_tr:.3f} (낮을수록 좋음)  n={m.sum()}")
