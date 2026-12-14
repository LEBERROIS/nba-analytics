import pandas as pd,numpy as np,pickle,glob
from cfg import *
SEAS=["2023-24","2024-25","2025-26","2026-27"]
T=pd.concat([pd.read_csv(str(COUR if s=="2026-27" else ARCH)+f"/{s}-team-game-results.csv") for s in SEAS],ignore_index=True)
T["game_date"]=pd.to_datetime(T.game_date); T["home"]=T.home.astype(bool)
P=pd.read_csv(ARCH/"game_logs_parquet_2023-2027.csv",dtype={"game_id":str})
P["game_date"]=pd.to_datetime(P.game_date)
for c in("team","opponent"): P[c]=P[c].replace({"SAN":"SAS"})
_f27=sorted(glob.glob(str(COUR/"NBA_players_game_log_2026-27_as_of_*.csv")))[-1]; print("Fichier joueurs utilisé :",_f27)
C=pd.concat([pd.read_csv(_f27 if s=="2026-27" else str(ARCH)+f"/NBA_players_game_log_{s}_as_of_2026-11-16.csv") for s in SEAS[1:]],ignore_index=True)
C["Date"]=pd.to_datetime(C.Date)
lastRS=T.groupby("season").game_date.max()

# ---------- 1) JOUEURS-MATCHS : union CSV (référence) + parquet (compléments) ----------
c=C.rename(columns={"Date":"date","Player":"joueur","ID":"id","Team":"equipe","Opp":"adv","Pos":"poste","Season":"saison","Points":"PTS","Rebounds":"REB","Assists":"AST","Blocks":"BLK","Steals":"STL","Turnovers":"TOV","Minutes":"MIN","FGM":"FGM","FGA":"FGA","3PM":"3PM","3PA":"3PA","FTM":"FTM","FTA":"FTA","Off Reb":"ORB","Def Reb":"DRB","Fouls":"PF"})
c=c[["date","joueur","id","equipe","adv","poste","saison","PTS","REB","ORB","DRB","AST","STL","BLK","TOV","PF","MIN","FGM","FGA","3PM","3PA","FTM","FTA"]].copy()
c["src"]="CSV"
p=P.rename(columns={"game_date":"date","player_name":"joueur","player_id":"id","team":"equipe","opponent":"adv","season":"saison","pts":"PTS","reb":"REB","oreb":"ORB","dreb":"DRB","ast":"AST","stl":"STL","blk":"BLK","tov":"TOV","pf":"PF","minutes":"MIN","fgm":"FGM","fga":"FGA","fg3m":"3PM","fg3a":"3PA","ftm":"FTM","fta":"FTA"})
p=p[["date","joueur","id","equipe","adv","saison","PTS","REB","ORB","DRB","AST","STL","BLK","TOV","PF","MIN","FGM","FGA","3PM","3PA","FTM","FTA","game_id","home","plus_minus"]].copy()
p["id"]=p.id.astype(int); c["id"]=c.id.astype(int)
STATS=["PTS","REB","ORB","DRB","AST","STL","BLK","TOV","PF","FGM","FGA","3PM","3PA","FTM","FTA"]
m=c.merge(p,on=["id","date"],how="outer",suffixes=("","_p"),indicator=True)
both=m._merge=="both"
# écarts de source (statistiques différentes entre CSV et parquet)
def ecart(r):
    out=[f"{s} CSV {int(r[s])}/PQ {int(r[s+'_p'])}" for s in ["PTS","REB","AST","STL","BLK","TOV","3PM","FGM","FGA","FTM","FTA"] if pd.notna(r[s]) and pd.notna(r[s+'_p']) and r[s]!=r[s+'_p']]
    return "; ".join(out)
m["ecart"]=""
m.loc[both,"ecart"]=m[both].apply(ecart,axis=1)
# valeurs finales : CSV prioritaire, parquet pour les lignes absentes du CSV
for col in ["joueur","equipe","adv","saison"]+STATS+["MIN"]:
    m[col]=m[col].where(m[col].notna(),m[col+"_p"])
# minutes : décimales du parquet quand disponible (le CSV est arrondi à l'entier)
m["MIN"]=np.where(both & m.MIN_p.notna(), m.MIN_p, m.MIN)
m["src"]=np.select([m._merge=="both",m._merge=="left_only"],["CSV + Parquet","CSV"],"Parquet")
m["saison"]=m.saison.fillna(m.saison_p)
J=m[["date","joueur","id","equipe","adv","poste","saison","PTS","REB","ORB","DRB","AST","STL","BLK","TOV","PF","MIN","FGM","FGA","3PM","3PA","FTM","FTA","game_id","home","plus_minus","src","ecart"]].copy()
J=J.rename(columns={"home":"home_pq"})
print("lignes joueur-match:",len(J),J.saison.value_counts().sort_index().to_dict(),J.src.value_counts().to_dict())
print("lignes avec écart de source:",(J.ecart!="").sum())
# nom unique par ID : nom du log le plus récent (CSV d'abord)
nm=J.sort_values("date").groupby("id").joueur.last()
J["joueur"]=J.id.map(nm)
# poste : dernier connu par joueur
pos=J.dropna(subset=["poste"]).sort_values("date").groupby("id").poste.last()
J["poste"]=J.poste.where(J.poste.notna(),J.id.map(pos))
# ---------- 2) COMPÉTITION / LIEU / RÉSULTAT ----------
J["last_rs"]=J.saison.map(lastRS)
J["competition"]=np.where(J.date<=J.last_rs,"Saison régulière","Playoffs")
res=T.rename(columns={"team":"equipe","game_date":"date","opponent":"adv_r","home":"home_r","points":"pts_eq","opponent_points":"pts_adv","result":"res"})[["season","equipe","date","adv_r","home_r","pts_eq","pts_adv","res"]]
J=J.merge(res.rename(columns={"season":"saison"}),on=["saison","equipe","date"],how="left")
bad_adv=((J.adv_r.notna())&(J.adv!=J.adv_r)).sum(); print("adversaire divergent CSV vs résultats:",bad_adv)
J["lieu"]="Non disponible"
rs=J.competition=="Saison régulière"
J.loc[rs&J.home_r.notna(),"lieu"]=np.where(J.loc[rs&J.home_r.notna(),"home_r"],"Domicile","Extérieur")
conf=rs&J.home_pq.notna()&J.home_r.notna()&(J.home_pq.astype(bool)!=J.home_r.astype(bool))
J.loc[conf,"lieu"]="À vérifier"
print("lieu:",J.lieu.value_counts().to_dict(),"| conflits:",conf.sum())
pickle.dump(dict(J=J,T=T,P=P,C=C,lastRS=lastRS),open(TMP/"stage2.pkl","wb"))
