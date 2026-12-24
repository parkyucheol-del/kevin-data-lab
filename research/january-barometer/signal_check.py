import sys, os; sys.path.insert(0, "/home/claude/kevin-data-lab/research/_lib")
import pandas as pd, prices as P
F = P.cache("ff3m", P.ken_french_table, "F-F_Research_Data_Factors_CSV.zip") / 100
m = F["Mkt-RF"] + F["RF"]; rf=F["RF"]
print("last month", m.index[-1])
rows=[]
for y in range(1927, 2026):
    s=m[str(y)]; r=rf[str(y)]
    if len(s)<12: continue
    rows.append(dict(y=y,jan=s.iloc[0],rest=(1+s.iloc[1:]).prod()-1,restrf=(1+r.iloc[1:]).prod()-1,full=(1+s).prod()-1))
D=pd.DataFrame(rows).set_index("y")
up,dn=D[D.jan>0],D[D.jan<=0]
print(len(up),(up.rest>0).sum(),len(dn),(dn.rest>0).sum(), (dn.full>0).sum())
print("hit counts", ((D.jan>0)==(D.full>0)).sum(), (D.full>0).sum(), len(D))
# strategy: if Jan<=0, hold T-bills Feb-Dec else stock
hold=(1+D.full).prod()
strat=(1+D.jan).mul(1+D.restrf.where(D.jan<=0, D.rest)).prod()
print("hold x",hold,"signal x",strat)
d2=D.loc[2000:]; print("2000~ hold",(1+d2.full).prod(),"signal",((1+d2.jan)*(1+d2.restrf.where(d2.jan<=0,d2.rest))).prod())
print(D.loc[[2009,2003,1935,2022,2025,2024,2023]])
