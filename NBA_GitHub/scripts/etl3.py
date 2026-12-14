import pandas as pd,numpy as np,pickle,re
from cfg import *
exec(open("etl2.py").read().split("# ---------- 1)")[0].split("U=")[0]) if False else None
d=pickle.load(open(TMP/"stage2.pkl","rb")); J=d["J"]; T=d["T"]; lastRS=d["lastRS"]
cal=pd.read_csv(ARCH/"calendrier_pdf_2026-27.csv",parse_dates=["Date","Paris"],keep_default_na=False,dtype=str).assign(); cal["Date"]=pd.to_datetime(cal.Date); cal["Paris"]=pd.to_datetime(cal.Paris); cal["Neutre"]=cal.Neutre=="True"
OWN=["FGM","FGA","3PM","3PA","FTM","FTA","ORB","DRB","REB","AST","STL","BLK","TOV"]
# ---- équipe-match saison régulière (résultats CSV)
mp={"points":"PTS","field_goals_made":"FGM","field_goal_attempts":"FGA","three_point_makes":"3PM","three_point_attempts":"3PA","free_throws_made":"FTM","free_throw_attempts":"FTA","offensive_rebounds":"ORB","defensive_rebounds":"DRB","rebounds":"REB","assists":"AST","steals":"STL","blocks":"BLK","turnovers":"TOV"}
R=T.rename(columns={**mp,"season":"saison","team":"equipe","game_date":"date","opponent":"adv","result":"res"})
R["lieu"]=np.where(R.home,"Domicile","Extérieur"); R["competition"]="Saison régulière"; R["source"]="Résultats équipes (CSV)"
R["ORtg_est"]=R.off_rating_est; R["DRtg_est"]=R.def_rating_est
cols=["saison","competition","date","equipe","adv","lieu","res"]+["PTS"]+OWN
R=R[cols+["ORtg_est","DRtg_est","source"]].copy()
# ---- équipe-match playoffs : agrégation des logs joueurs (dérivé)
po=J[J.competition=="Playoffs"]
agg=po.groupby(["saison","date","equipe","adv"],as_index=False)[["PTS"]+OWN].sum()
agg["competition"]="Playoffs"; agg["lieu"]="Non disponible"; agg["source"]="Agrégé des logs joueurs (dérivé)"
agg["ORtg_est"]=np.nan; agg["DRtg_est"]=np.nan
opp=agg[["saison","date","equipe","PTS"]].rename(columns={"equipe":"adv","PTS":"PTSa"})
agg=agg.merge(opp,on=["saison","date","adv"],how="left"); agg["res"]=np.where(agg.PTS>agg.PTSa,"W","L")
agg=agg.drop(columns="PTSa")
TG=pd.concat([R,agg[cols+["ORtg_est","DRtg_est","source"]]],ignore_index=True)
# stats concédées = stats de l'adversaire dans le même match
o=TG[["saison","date","equipe","PTS"]+OWN].rename(columns={"equipe":"adv",**{c:c+"_c" for c in ["PTS"]+OWN}})
TG=TG.merge(o,on=["saison","date","adv"],how="left")
print("équipe-matchs:",len(TG),"| sans adversaire retrouvé:",TG.PTS_c.isna().sum())
# neutre (calendrier 2026-27)
neu=cal[cal.Neutre&(cal.Date<=T[T.season=="2026-27"].game_date.max())]
for _,r in neu.iterrows():
    for t in (r.Ext,r.Dom):
        TG.loc[(TG.saison=="2026-27")&(TG.date==r.Date)&(TG.equipe==t),"lieu"]="Neutre"
        J.loc[(J.saison=="2026-27")&(J.date==r.Date)&(J.equipe==t),"lieu"]="Neutre"
# ---- validation de l'agrégation joueurs vs résultats officiels (saison régulière)
rs=J[J.competition=="Saison régulière"].groupby(["saison","date","equipe"],as_index=False)[["PTS","REB","AST","3PM"]].sum()
v=R.merge(rs,on=["saison","date","equipe"],suffixes=("","_j"))
print("Validation agrégat joueurs vs officiel (RS, %d équipe-matchs): PTS exact %.1f%% | REB %.1f%% | AST %.1f%% | 3PM %.1f%%"%(len(v),100*(v.PTS==v.PTS_j).mean(),100*(v.REB==v.REB_j).mean(),100*(v.AST==v.AST_j).mean(),100*(v["3PM"]==v["3PM_j"]).mean()))
print("écart PTS moyen absolu:",(v.PTS-v.PTS_j).abs().mean().round(3),"| max:",(v.PTS-v.PTS_j).abs().max())
# ---- statistiques combinées équipe (propre / concédé)
for suf in ("","_c"):
    TG["PR"+suf]=TG["PTS"+suf]+TG["REB"+suf]; TG["PA"+suf]=TG["PTS"+suf]+TG["AST"+suf]
    TG["RA"+suf]=TG["REB"+suf]+TG["AST"+suf]; TG["PRA"+suf]=TG["PTS"+suf]+TG["REB"+suf]+TG["AST"+suf]
# ---- classement défensif AVANT match (sans fuite) : 1 = concède le moins
RANKST=["PTS","REB","ORB","DRB","AST","STL","BLK","TOV","3PM","PR","PA","RA","PRA"]
TG=TG.sort_values(["saison","competition","equipe","date"]).reset_index(drop=True)
for s in RANKST: TG["Rang_"+s]=""
MINN=5
for (sa,co),g in TG.groupby(["saison","competition"]):
    dates=sorted(g.date.unique()); teams=sorted(g.equipe.unique())
    for s in RANKST:
        piv=g.pivot(index="date",columns="equipe",values=s+"_c")           # concédé par match
        # cumul AVANT la date : somme/effectif des matchs strictement antérieurs
        cs=piv.fillna(0).cumsum().shift(1); cn=piv.notna().astype(int).cumsum().shift(1)
        avg=(cs/cn.where(cn>0)).where(cn>=MINN)
        rk=avg.rank(axis=1,method="min"); nel=avg.notna().sum(axis=1)
        for dt in dates:
            for t in piv.columns[piv.loc[dt].notna()]:
                r=rk.loc[dt,t]
                if pd.notna(r):
                    n=int(nel.loc[dt]); third=n/3
                    cl="Top défense" if r<=third else ("Défense moyenne" if r<=2*third else "Défense faible")
                    idx=g.index[(g.date==dt)&(g.equipe==t)]
                    TG.loc[idx,"Rang_"+s]=f"{cl} ({int(r)}/{n})"
print("Exemple rangs:",TG[TG.saison=="2026-27"].tail(3)[["date","equipe","Rang_PTS","Rang_REB","Rang_PRA"]].to_string())
print("Part de lignes avec rang PTS:",(TG.Rang_PTS!="").mean().round(3))
# ---- référentiel des matchs
TG["_pair"]=TG.apply(lambda r:"-".join(sorted([r.equipe,r.adv])),axis=1)
M=[]
for (sa,dt,pair),g in TG.groupby(["saison","date","_pair"]):
    if len(g)==2: 
        a,b=g.iloc[0],g.iloc[1]
        if a.lieu=="Domicile": dom,ext,sd,se=a,b,a.PTS,b.PTS
        elif b.lieu=="Domicile": dom,ext,sd,se=b,a,b.PTS,a.PTS
        else: dom,ext,sd,se=None,None,None,None
        if dom is None:
            M.append(dict(saison=sa,date=dt,competition=a.competition,dom="",ext="",eqA=a.equipe,eqB=b.equipe,sA=a.PTS,sB=b.PTS,lieu=a.lieu,source=a.source))
        else:
            M.append(dict(saison=sa,date=dt,competition=a.competition,dom=dom.equipe,ext=ext.equipe,eqA=dom.equipe,eqB=ext.equipe,sA=sd,sB=se,lieu="Neutre" if a.lieu=="Neutre" else "",source=a.source))
    else: print("match incomplet",sa,dt,pair,len(g))
M=pd.DataFrame(M)
print("matchs passés:",len(M),M.groupby(["saison","competition"]).size().to_dict())
pickle.dump(dict(J=J,TG=TG.drop(columns="_pair"),M=M,cal=cal,RANKST=RANKST),open(TMP/"stage3.pkl","wb"))
