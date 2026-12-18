import pandas as pd,numpy as np,pickle,re
from cfg import *
d=pickle.load(open(TMP/"stage3.pkl","rb")); J=d["J"].copy(); TG=d["TG"].copy(); M=d["M"].copy(); cal=d["cal"].copy(); RANKST=d["RANKST"]
mid=lambda dt,a,b: f"{dt:%Y%m%d}_{min(a,b)}_{max(a,b)}"
# ---------- joueurs-match ----------
J=J.drop(columns=[c for c in ["res","pts_eq","pts_adv","adv_r","home_r"] if c in J]).merge(TG[["saison","date","equipe","PTS","PTS_c","res"]].rename(columns={"PTS":"sc_eq","PTS_c":"sc_adv"}),on=["saison","date","equipe"],how="left")
J["res_fr"]=J.res.map({"W":"V","L":"D"})
J["id_match"]=[mid(a,b,c) for a,b,c in zip(J.date,J.equipe,J.adv)]
gid=J.dropna(subset=["game_id"]).drop_duplicates("id_match").set_index("id_match").game_id
J["id_nba"]=J.id_match.map(gid).fillna("")
J["poste"]=J.poste.fillna("")
J["MIN"]=J.MIN.astype(float).round(2)
J["ecart"]=J.ecart.fillna("")
J["plus_minus"]=J.plus_minus
J=J.sort_values(["id","date"]).reset_index(drop=True)
assert not J.duplicated(["id","date"]).any()
# ---------- équipe-match ----------
TG["res_fr"]=TG.res.map({"W":"V","L":"D"})
TG["serial"]=(TG.date-pd.Timestamp("1899-12-30")).dt.days
TG["cle"]=TG.equipe+"|"+TG.serial.astype(str); assert TG.cle.is_unique
TG["bloc"]=TG.saison+"|"+TG.competition+"|"+TG.equipe
TG=TG.sort_values(["saison","competition","equipe","date"]).reset_index(drop=True)
# ---------- référentiel des matchs ----------
# --- Matchs complémentaires (hors PDF) : donnees/calendrier_complements.csv (à compléter à la main : finale de la Coupe, matchs reprogrammés…)
import glob
comp=pd.read_csv(DATA/"calendrier_complements.csv",parse_dates=["Date"]) if (DATA/"calendrier_complements.csv").exists() else pd.DataFrame()
_rows=[]
for i,r in enumerate(comp.itertuples()):
    if ((cal.Date==r.Date)&(cal.Ext==r.Ext)&(cal.Dom==r.Dom)).any(): continue
    et=pd.Timestamp(r.Date.strftime("%Y-%m-%d ")+pd.to_datetime(r.ET,format="%I:%M %p").strftime("%H:%M")).tz_localize("America/New_York")
    _rows.append(dict(N=9000+i,Jour=r.Date.strftime("%a"),Date=r.Date,T1=r.Ext,sep="at",T2=r.Dom,Local=r.ET,ET=r.ET,Reste=r.Reste,Neutre=("F" in str(r.Reste).split()),Ext=r.Ext,Dom=r.Dom,Paris=et.tz_convert("Europe/Paris").tz_localize(None)))
if _rows: cal=pd.concat([cal,pd.DataFrame(_rows)],ignore_index=True)
cal["pair_id"]=[mid(a,b,c) for a,b,c in zip(cal.Date,cal.Ext,cal.Dom)]
tok=lambda s:set(s.split())
notes={"S":"Coupe NBA, demi-finale (compte dans la saison régulière) ; horaires annoncés par la ligue","P":"Affiche et horaire issus de sites de calendrier tiers (créneau à désigner du PDF) : à confirmer sur NBA.com","S":"Coupe NBA, demi-finale (compte dans la saison régulière) ; horaires annoncés par la ligue","F":"Finale de la Coupe NBA ; horaire relevé sur Winamax (02h15 Paris) et ordre domicile/extérieur indicatif : à confirmer sur NBA.com","A":"Moody Center, Austin (Texas)","B":"Arena CDMX, Mexico","D":"Accor Arena, Paris","E":"Co-op Live, Manchester"}
cal["coupe"]=cal.Reste.apply(lambda s:"Phase de groupes" if "C" in tok(s) else ("Demi-finale" if "S" in tok(s) else ("Finale" if "F" in tok(s) else "")))
cal["note"]=cal.Reste.apply(lambda s:"; ".join(notes[t] for t in tok(s) if t in notes))
cal["et_txt"]=cal.ET
cal["fr_dt"]=cal.Paris.dt.tz_localize(None)
conf=J[J.lieu=="À vérifier"].id_match.unique()
M["id_match"]=[mid(a,b,c) for a,b,c in zip(M.date,M.eqA,M.eqB)]
M=M.merge(cal[["pair_id","et_txt","fr_dt","coupe","note"]],left_on="id_match",right_on="pair_id",how="left")
_qf={mid(pd.Timestamp(d),a,b) for d,a,b in [("2026-12-04","ATL","PHI"),("2026-12-04","DAL","SAS"),("2026-12-05","DET","BOS"),("2026-12-05","POR","MEM")]}
M.loc[M.id_match.isin(_qf),"coupe"]="Quart de finale"
M.loc[M.id_match.isin(_qf),"note"]="Coupe NBA, quart de finale (compte dans la saison régulière)"
print("quarts marqués:",M.id_match.isin(_qf).sum())
M["id_nba"]=M.id_match.map(gid).fillna("")
def fiab(r):
    if r.id_match in conf: return "À vérifier (sources divergentes)"
    if r.competition=="Playoffs": return "Non disponible (playoffs)"
    if r.lieu=="Neutre": return "Neutre (calendrier PDF)"
    return "Officiel (résultats CSV)"
M["fiab"]=M.apply(fiab,axis=1)
M["statut"]="Terminé"
M["sd"]=M.sA; M["se"]=M.sB
M["neutre"]=np.where(M.lieu=="Neutre","Oui",np.where(M.competition=="Saison régulière","Non","Non renseigné"))
M.loc[M.saison.isin(["2023-24","2024-25","2025-26"])&(M.competition=="Saison régulière"),"neutre"]="Non renseigné"
M2=M.rename(columns={"dom":"dom","ext":"ext"})
M2=M2[["id_match","id_nba","date","et_txt","fr_dt","saison","competition","dom","ext","neutre","sd","se","statut","coupe","note","fiab","source"]]
_today_et=pd.Timestamp.now(tz="America/New_York").tz_localize(None).normalize()
U=cal[~cal.pair_id.isin(set(M2.id_match))].copy()
U=pd.DataFrame(dict(id_match=U.pair_id,id_nba="",date=U.Date,et_txt=U.et_txt,fr_dt=U.fr_dt,saison="2026-27",competition="Saison régulière",
  dom=U.Dom,ext=U.Ext,neutre=np.where(U.Neutre,"Oui","Non"),sd=np.nan,se=np.nan,statut=np.where(U.Date<_today_et,"Résultat non intégré","À venir"),coupe=U.coupe,note=U.note,
  fiab=np.where(U.Reste.apply(lambda r:"P" in tok(r)),"À confirmer (calendrier tiers)",np.where(U.Reste.apply(lambda r:"F" in tok(r)),"À confirmer (horaire Winamax)",np.where(U.Reste.apply(lambda r:"S" in tok(r)),"Annoncé par la ligue (presse)",np.where(U.Neutre,"Neutre (calendrier PDF)","Calendrier PDF du 13/08/2026")))),source=np.where(U.Reste.apply(lambda r:bool(tok(r)&{"P","S","F"})),"Sites de calendrier / presse (hors PDF)","Calendrier PDF NBA (13/08/2026, sous réserve de modifications)")))
MM=pd.concat([M2,U],ignore_index=True)
MM["fr_dt"]=pd.to_datetime(MM.fr_dt)
MM=MM.sort_values(["date","fr_dt","id_match"],na_position="last").reset_index(drop=True)
assert MM.id_match.is_unique, MM[MM.id_match.duplicated()].head()
print("Référentiel:",len(MM),MM.statut.value_counts().to_dict())
# dimension équipes
DIM=pd.DataFrame([
("ATL","Atlanta Hawks","Est","Sud-Est"),("BOS","Boston Celtics","Est","Atlantique"),("BKN","Brooklyn Nets","Est","Atlantique"),("CHA","Charlotte Hornets","Est","Sud-Est"),
("CHI","Chicago Bulls","Est","Centrale"),("CLE","Cleveland Cavaliers","Est","Centrale"),("DAL","Dallas Mavericks","Ouest","Sud-Ouest"),("DEN","Denver Nuggets","Ouest","Nord-Ouest"),
("DET","Detroit Pistons","Est","Centrale"),("GSW","Golden State Warriors","Ouest","Pacifique"),("HOU","Houston Rockets","Ouest","Sud-Ouest"),("IND","Indiana Pacers","Est","Centrale"),
("LAC","LA Clippers","Ouest","Pacifique"),("LAL","Los Angeles Lakers","Ouest","Pacifique"),("MEM","Memphis Grizzlies","Ouest","Sud-Ouest"),("MIA","Miami Heat","Est","Sud-Est"),
("MIL","Milwaukee Bucks","Est","Centrale"),("MIN","Minnesota Timberwolves","Ouest","Nord-Ouest"),("NOP","New Orleans Pelicans","Ouest","Sud-Ouest"),("NYK","New York Knicks","Est","Atlantique"),
("OKC","Oklahoma City Thunder","Ouest","Nord-Ouest"),("ORL","Orlando Magic","Est","Sud-Est"),("PHI","Philadelphia 76ers","Est","Atlantique"),("PHX","Phoenix Suns","Ouest","Pacifique"),
("POR","Portland Trail Blazers","Ouest","Nord-Ouest"),("SAC","Sacramento Kings","Ouest","Pacifique"),("SAS","San Antonio Spurs","Ouest","Sud-Ouest"),("TOR","Toronto Raptors","Est","Atlantique"),
("UTA","Utah Jazz","Ouest","Nord-Ouest"),("WAS","Washington Wizards","Est","Sud-Est")],columns=["abbr","nom","conf","div"])
DIM=DIM.sort_values("nom").reset_index(drop=True)
std=pd.read_csv(ARCH/"2026-27-team-standings.csv")
assert set(std.team_name)==set(DIM.nom), set(std.team_name)^set(DIM.nom)
# joueurs : dernière équipe connue
lastrow=J.sort_values("date").groupby("id").tail(1).set_index("id")
PL=pd.DataFrame(dict(id=lastrow.index,joueur=lastrow.joueur.values,equipe=lastrow.equipe.values,dernier=lastrow.date.values))
PL=PL.merge(DIM[["abbr","nom"]],left_on="equipe",right_on="abbr")
PL=PL.sort_values(["nom","joueur"]).reset_index(drop=True)
print("joueurs:",len(PL),"| noms en double:",PL.joueur.duplicated().sum())

# ---------- absences officielles (rapport NBA lu par export_absences.py) ----------
import unicodedata
def _norm(x): return unicodedata.normalize("NFKD",str(x)).encode("ascii","ignore").decode().lower().replace(".","").replace("'","").replace("-"," ").strip()
ABS=pd.DataFrame(); ABSMETA={}
_fa=ABSD/"absences_latest.csv"
_fe=ABSD/"absences_espn.csv"
if _fa.exists() or _fe.exists():
    _cols=["date_match","heure_ET","match","equipe","joueur_rapport","statut","raison","rapport_date","rapport_heure_ET","url"]
    A_=pd.read_csv(_fa,encoding="utf-8-sig") if _fa.exists() else pd.DataFrame(columns=_cols)
    # --- complément ESPN : joueurs « Out » absents du rapport officiel, pour les matchs des 2 prochaines journées
    if _fe.exists():
        try:
            E_=pd.read_csv(_fe,encoding="utf-8-sig").fillna("")
            _n2a={n:a for a,n in zip(DIM.abbr,DIM.nom)}; _n2a.update({"LA Clippers":"LAC","Los Angeles Clippers":"LAC"}); _a2n={a:n for a,n in zip(DIM.abbr,DIM.nom)}
            _now=pd.Timestamp.now(tz="Europe/Paris").tz_localize(None)
            _f=MM[MM.statut=="À venir"].copy(); _f["when"]=_f.fr_dt.fillna(_f.date+pd.Timedelta(hours=20)); _f=_f[_f.when>=_now-pd.Timedelta(hours=4)].sort_values("when")
            if len(_f): _f=_f[_f.when.dt.normalize().isin(_f.when.dt.normalize().unique()[:2])]
            _have=set((r.match,_norm(" ".join(reversed([x.strip() for x in str(r.joueur_rapport).split(",",1)])))) for r in A_.itertuples())
            _have_m=set(A_.match) if len(A_) else set()
            E_["abbr"]=E_.equipe.map(_n2a)
            _dt=pd.to_datetime(E_.maj,errors="coerce"); _rec=_dt>=pd.Timestamp.now().normalize()-pd.Timedelta(days=3)
            E_["statut"]=np.where(E_.statut_espn=="Out","Out",np.where((E_.statut_espn=="Day-To-Day")&_rec,"Questionable",""))   # Day-To-Day ESPN = « Incertain », gardé seulement si mis à jour depuis 3 jours
            # ESPN marque parfois « Out » un joueur que sa propre note dit seulement incertain : on suit la note
            _txt=E_.raison.astype(str).str.lower(); _sur=_txt.str.contains(r"ruled out|will not|will miss|won't play|out for|out indefinitely|is out",regex=True)
            E_.loc[(E_.statut=="Out")&~_sur&_txt.str.contains(r"\bdoubtful\b",regex=True),"statut"]="Doubtful"
            E_.loc[(E_.statut=="Out")&~_sur&_txt.str.contains(r"\bquestionable\b|game-time decision",regex=True),"statut"]="Questionable"
            E_=E_[(E_.statut!="")&E_.abbr.notna()]
            _new=[]
            for g in _f.itertuples():
                et=g.when.tz_localize("Europe/Paris").tz_convert("America/New_York"); gm=f"{g.ext}@{g.dom}"
                for ab in (g.dom,g.ext):
                    for e in E_[E_.abbr==ab].itertuples():
                        if e.retour and str(e.retour)<et.strftime("%Y-%m-%d"): continue      # retour estimé avant ce match
                        if (gm,_norm(e.joueur)) in _have: continue
                        _new.append(dict(date_match=et.strftime("%m/%d/%Y"),heure_ET=et.strftime("%H:%M"),match=gm,equipe=_a2n.get(ab,e.equipe),joueur_rapport=e.joueur,statut=e.statut,
                                         raison=("[ESPN, hors rapport officiel] "+str(e.raison)+(" · retour estimé "+str(e.retour) if e.retour else "")).strip(),
                                         rapport_date=(A_.rapport_date.iloc[0] if len(A_) else pd.Timestamp.now().strftime("%Y-%m-%d")),
                                         rapport_heure_ET=(A_.rapport_heure_ET.iloc[0] if len(A_) else pd.Timestamp.now(tz="America/New_York").strftime("%H:%M")),url="ESPN"))
            if _new: A_=pd.concat([A_,pd.DataFrame(_new)],ignore_index=True)
            print("Complément ESPN :",len(_new),"lignes ajoutées (joueurs Out hors rapport officiel)")
        except Exception as _e: print("Complément ESPN ignoré :",_e)
    if len(A_):
        nom2abbr={n:a for a,n in zip(DIM.abbr,DIM.nom)}; nom2abbr.update({"LA Clippers":"LAC","Los Angeles Clippers":"LAC"})
        A_["abbr"]=A_.equipe.map(nom2abbr)
        def _rev(n):
            p=[x.strip() for x in str(n).split(",",1)]
            return (p[1]+" "+p[0]) if len(p)==2 else p[0]
        A_["k"]=A_.joueur_rapport.map(lambda n:_norm(_rev(n)))
        PLk=PL.assign(k=PL.joueur.map(_norm))
        by_team={(r.abbr_,r.k):(r.id,r.joueur) for r in PLk.rename(columns={"abbr":"abbr_"}).itertuples()}
        by_all={}
        for r in PLk.itertuples(): by_all.setdefault(r.k,(r.id,r.joueur))
        ids=[];noms=[];ok=[]
        for r in A_.itertuples():
            m=by_team.get((r.abbr,r.k)) or by_all.get(r.k)
            ids.append(m[0] if m else np.nan); noms.append(m[1] if m else _rev(r.joueur_rapport)); ok.append(m is not None)
        A_["id"]=ids; A_["joueur"]=noms; A_["retrouve"]=ok
        A_["equipe_nom"]=A_.abbr.map(dict(zip(DIM.abbr,DIM.nom))).fillna(A_.equipe).replace({"LA Clippers":"Los Angeles Clippers"})
        sev={"Out":0,"Doubtful":1,"Questionable":2,"Probable":3,"Available":4}
        A_["sev"]=A_.statut.map(sev).fillna(9)
        A_["gd"]=pd.to_datetime(A_.date_match,format="%m/%d/%Y")
        A_=A_.sort_values(["gd","heure_ET","match","equipe_nom","sev","joueur"]).reset_index(drop=True)
        ABS=A_
        _rd=pd.Timestamp(str(A_.rapport_date.iloc[0])+" "+str(A_.rapport_heure_ET.iloc[0])).tz_localize("America/New_York")
        ABSMETA=dict(paris=_rd.tz_convert("Europe/Paris").tz_localize(None),et=_rd.tz_localize(None),url=str(A_.url.iloc[0]),n=len(A_),nonmatch=int((~A_.retrouve).sum()))
        print("Absences officielles :",len(A_),"lignes | non retrouvées dans la base :",ABSMETA["nonmatch"])
pickle.dump(dict(J=J,TG=TG,MM=MM,DIM=DIM,PL=PL,RANKST=RANKST,conf=conf,ABS=ABS,ABSMETA=ABSMETA),open(TMP/"final.pkl","wb"))
print(J.groupby(["saison","competition"]).size().to_dict())
