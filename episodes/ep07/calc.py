# EP7 레버리지 3배 장기 보유 시뮬레이션
# 데이터: Ken French F-F_Research_Data_Factors_daily (Mkt-RF + RF = 미국 주식시장 전체 일별 수익률)
# 사용: python3 calc.py <F-F_Research_Data_Factors_daily.csv 경로>
# 3배 = 매일 시장 수익률의 3배, 빌린 2배만큼 무위험금리(RF) 지급, 운용보수 연 0.9%(매일 나눠 차감)
import sys, csv, math
from datetime import date

path = sys.argv[1]
rows = []
with open(path) as f:
    for line in f:
        p = [x.strip() for x in line.split(',')]
        if len(p) == 5 and p[0].isdigit() and len(p[0]) == 8:
            d = date(int(p[0][:4]), int(p[0][4:6]), int(p[0][6:]))
            mkt = (float(p[1]) + float(p[4])) / 100
            rf = float(p[4]) / 100
            rows.append((d, mkt, rf))

FEE = 0.009 / 252
def lev(m, rf, k=3):
    r = k * m - (k - 1) * rf - (FEE if k > 1 else 0)
    return max(r, -1.0)

def path_vals(sub, k):
    v = 1.0; out = []
    for d, m, rf in sub:
        v *= 1 + lev(m, rf, k)
        out.append((d, v))
    return out

def cagr(sub, k):
    v = path_vals(sub, k)[-1][1]
    yrs = (sub[-1][0] - sub[0][0]).days / 365.25
    return (v ** (1 / yrs) - 1) if v > 0 else -1.0, v

def mdd(sub, k):
    peak = 1.0; worst = 0; wd = None
    for d, v in path_vals(sub, k):
        peak = max(peak, v)
        dd = v / peak - 1
        if dd < worst: worst, wd = dd, d
    return worst, wd

def period(a, b):
    return [r for r in rows if a <= r[0] <= b]

print('기간', rows[0][0], '~', rows[-1][0], '거래일', len(rows))
for name, a, b in [('전체', date(1926, 7, 1), date(2100, 1, 1)),
                   ('1990~', date(1990, 1, 1), date(2100, 1, 1)),
                   ('2010~', date(2010, 1, 1), date(2100, 1, 1)),
                   ('2000~2009', date(2000, 1, 1), date(2009, 12, 31)),
                   ('1929-09~1932-07', date(1929, 9, 1), date(1932, 7, 31))]:
    s = period(a, b)
    c1, v1 = cagr(s, 1); c3, v3 = cagr(s, 3)
    m1, _ = mdd(s, 1); m3, d3 = mdd(s, 3)
    print(f'{name}: 1배 연{c1*100:.1f}% (x{v1:.2f}) 최대낙폭 {m1*100:.1f}% | 3배 연{c3*100:.1f}% (x{v3:.4g}) 최대낙폭 {m3*100:.1f}% ({d3})')

# 10년 보유 구간(매월 첫 거래일 시작): 3배가 1배를 이긴 비율, 3배가 원금 손실인 비율
idx_by_month = {}
for i, (d, m, rf) in enumerate(rows):
    idx_by_month.setdefault((d.year, d.month), i)
starts = sorted(idx_by_month.values())
def roll(years):
    win = loss = loss1 = n = 0; worst3 = 9
    for i in starts:
        d0 = rows[i][0]
        try: end = date(d0.year + years, d0.month, d0.day)
        except ValueError: end = date(d0.year + years, d0.month, 28)
        if end > rows[-1][0]: break
        s = [r for r in rows[i:i + 260 * years + 30] if r[0] < end]
        v1 = path_vals(s, 1)[-1][1]; v3 = path_vals(s, 3)[-1][1]
        n += 1; win += v3 > v1; loss += v3 < 1; loss1 += v1 < 1
        worst3 = min(worst3, v3)
    print(f'{years}년 보유 {n}개 구간(매월 시작): 3배가 1배보다 많이 번 비율 {win/n*100:.0f}% · 3배 원금 손실 {loss/n*100:.0f}% · 1배 원금 손실 {loss1/n*100:.0f}% · 3배 최악 x{worst3:.3f}')
roll(10)
roll(20)

# 변동성 갉아먹기 예: 같은 시장 수익인데 3배가 3배를 못 번 해
print('연도별(시장 수익 -5~+5%인 해): 1배 vs 3배')
for y in range(1927, rows[-1][0].year):
    s = period(date(y, 1, 1), date(y, 12, 31))
    v1 = path_vals(s, 1)[-1][1] - 1; v3 = path_vals(s, 3)[-1][1] - 1
    if abs(v1) <= 0.05:
        print(f'  {y}: 1배 {v1*100:+.1f}% 3배 {v3*100:+.1f}%')
