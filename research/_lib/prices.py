"""연구 calc.py들이 같이 쓰는 원본 데이터 받기. 전부 공개 출처, 키 불필요.
- coinbase_daily: Coinbase Exchange 공개 일봉 (UTC 종가)
- fear_greed: alternative.me Crypto Fear & Greed (2018-02~)
- shiller_monthly: Shiller S&P500 월간 (datahub 미러, 1871~)
- ken_french: Ken French Data Library CSV(zip)
- fred: FRED 시리즈 (주가지수 시리즈는 이 환경에서 403이라 쓰지 않음)
Coin Metrics community 데이터는 비상업 라이선스라 여기서 쓰지 않는다."""
import io, json, time, zipfile, subprocess, datetime as dt
import pandas as pd


def _get(url, tries=4):
    for k in range(tries):
        r = subprocess.run(["curl", "-s", "-f", "-L", "-m", "120", url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout
        time.sleep(2 + 3 * k)
    raise RuntimeError(f"download failed: {url}")


def coinbase_daily(product="BTC-USD", start="2015-07-20"):
    out, t = [], pd.Timestamp(start)
    end_all = pd.Timestamp(dt.datetime.utcnow().date())
    while t < end_all:
        e = min(t + pd.Timedelta(days=299), end_all)
        out += json.loads(_get(f"https://api.exchange.coinbase.com/products/{product}/candles?granularity=86400"
                               f"&start={t:%Y-%m-%dT00:00:00Z}&end={e:%Y-%m-%dT00:00:00Z}"))
        t = e + pd.Timedelta(days=1); time.sleep(0.35)
    df = pd.DataFrame(out, columns=["t", "low", "high", "open", "close", "vol"]).drop_duplicates("t")
    s = pd.Series(df.close.values, index=pd.to_datetime(df.t, unit="s"), name=product).sort_index()
    return s[~s.index.duplicated()]


def fear_greed():
    d = json.loads(_get("https://api.alternative.me/fng/?limit=0&format=json"))["data"]
    s = pd.Series({pd.to_datetime(int(x["timestamp"]), unit="s"): int(x["value"]) for x in d}, name="fng")
    return s.sort_index()


def shiller_monthly():
    df = pd.read_csv(io.BytesIO(_get("https://datahub.io/core/s-and-p-500/r/data.csv")), parse_dates=["Date"])
    return df.set_index("Date")


def ken_french(zipname):
    z = zipfile.ZipFile(io.BytesIO(_get(f"https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{zipname}")))
    return z.read(z.namelist()[0]).decode("latin-1")


def ken_french_table(zipname, header_contains=None):
    """첫 표(또는 header_contains가 들어간 줄 다음 표)를 DataFrame으로. 값은 % 단위 그대로."""
    lines = ken_french(zipname).splitlines()
    i = 0
    if header_contains:
        i = next(k for k, l in enumerate(lines) if header_contains in l)
    while not (lines[i].startswith(",") or lines[i].lower().startswith(" ,")):
        i += 1
    cols = [c.strip() for c in lines[i].split(",")[1:]]
    rows = []
    for l in lines[i + 1:]:
        p = [x.strip() for x in l.split(",")]
        if len(p) < 2 or not p[0].isdigit():
            break
        rows.append([p[0]] + [float(x) for x in p[1:]])
    df = pd.DataFrame(rows, columns=["d"] + cols)
    fmt = "%Y%m%d" if len(df.d.iloc[0]) == 8 else "%Y%m"
    df["d"] = pd.to_datetime(df.d, format=fmt)
    return df.set_index("d")


def fred(sid):
    df = pd.read_csv(io.BytesIO(_get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}")))
    df.columns = ["d", "v"]
    s = pd.to_numeric(df.v, errors="coerce"); s.index = pd.to_datetime(df.d)
    return s.dropna()


def cache(name, fn, *a, **k):
    """같은 실행 안에서 반복 다운로드를 피하는 간단한 파일 캐시 (/tmp)."""
    import os, pickle
    p = f"/tmp/kdl_{name}.pkl"
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < 6 * 3600:
        return pickle.load(open(p, "rb"))
    v = fn(*a, **k); pickle.dump(v, open(p, "wb")); return v
