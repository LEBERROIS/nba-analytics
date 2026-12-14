import pandas as pd,numpy as np,pickle,xlsxwriter,sys,json
from cfg import *
from xlsxwriter.utility import xl_col_to_name as CN, xl_rowcol_to_cell as RC

# ---- sécurité Excel : un texte (littéral) de plus de 255 caractères dans une formule fait ouvrir le classeur en mode « Réparation ».
# Tout littéral long est découpé automatiquement en morceaux concaténés ("…"&"…").
from xlsxwriter.worksheet import Worksheet as _WS
def _split_lits(fm,lim=200):
    if not isinstance(fm,str) or '"' not in fm: return fm
    out=[]; i=0; n=len(fm); inq=False; cnt=0
    while i<n:
        ch=fm[i]
        if not inq:
            if ch=="'":
                j=fm.find("'",i+1)
                while j!=-1 and j+1<n and fm[j+1]=="'": j=fm.find("'",j+2)
                if j==-1: j=n-1
                out.append(fm[i:j+1]); i=j+1; continue
            if ch=='"': inq=True; cnt=0
            out.append(ch); i+=1; continue
        if ch=='"':
            if i+1<n and fm[i+1]=='"': out.append('""'); i+=2; cnt+=1; continue
            inq=False; out.append(ch); i+=1; continue
        if cnt>=lim: out.append('"&"'); cnt=0
        out.append(ch); cnt+=1; i+=1
    return ''.join(out)
_o_wf=_WS._write_formula; _o_waf=_WS._write_array_formula
def _p_wf(self,row,col,formula,*a,**k): return _o_wf(self,row,col,_split_lits(formula),*a,**k)
def _p_waf(self,r1,c1,r2,c2,formula,*a,**k): return _o_waf(self,r1,c1,r2,c2,_split_lits(formula),*a,**k)
_o_ws=_WS._write_string
def _p_ws(self,row,col,string,*a,**k): return _o_ws(self,row,col,string if isinstance(string,str) else "",*a,**k)
_WS._write_string=_p_ws
_WS._write_formula=_p_wf; _WS._write_array_formula=_p_waf

D=pickle.load(open(TMP/"final.pkl","rb"))
SH_H,SH_A,SH_M,SH_EQ,SH_L,SH_C,SH_K,SH_N,SH_G,SH_CT="HISTORIQUE 2026-2027","ARCHIVES 2024-2026","RÉFÉRENTIEL MATCHS","BD ÉQUIPES","LISTES","CALCULATEUR","CALCUL","MATCHS DE LA NUIT","GUIDE","CONTRÔLE SOURCES"
q=lambda s:"'"+s.replace("'","''")+"'!"
NAVY,GRY,LG="#0B1F3A","#F2F4F7","#D9DEE7"
STATS=["PTS","REB","AST","3PM","PR","PA","RA","PRA"]   # statistiques proposées dans les calculateurs de seuils
ST18=["PTS","FGM","FGA","3PM","3PA","FTM","FTA","ORB","DRB","REB","AST","STL","BLK","TOV","PR","PA","RA","PRA"]
RK=D["RANKST"]
THR={"PTS":[10,15,20,25,30,35],"REB":list(range(1,16)),"AST":list(range(1,16)),"3PM":list(range(1,11)),"ORB":list(range(1,11)),"DRB":list(range(1,13)),
"STL":list(range(1,6)),"BLK":list(range(1,6)),"TOV":list(range(1,9)),"PF":list(range(1,7)),"MIN":list(range(10,46)),"FGM":list(range(1,16)),"FGA":list(range(1,31)),
"3PA":list(range(1,16)),"FTM":list(range(1,16)),"FTA":list(range(1,21)),"PR":list(range(10,41)),"PA":list(range(10,41)),"RA":list(range(10,41)),"PRA":list(range(10,41))}
THR={s:THR[s] for s in STATS}
# seuils PARIABLES (grille réellement proposée par les bookmakers d'après les captures Winamax) : points et combinés de points par paliers de 5 (+9,5 +14,5 ...), autres stats : tous les x,5
THR_P={s:[k for k in THR[s] if (s not in ("PTS","PR","PA","PRA") or k%5==0) and k>={"REB":2,"AST":2,"3PM":2,"RA":3}.get(s,1)] for s in STATS}   # plus petit palier vu chez Winamax : +1,5 (REB, AST, 3PM), +2,5 (RA)
# statistiques d'équipe classées (code, libellé, type, colonne BD ÉQUIPES, sens : 0 = plus haut = meilleur, 1 = plus bas = meilleur)
RGS=[("PTS","Points marqués","avg","PTS éq.",0),("PTSC","Points encaissés","avg","PTS conc.",1),("PACE","Rythme (possessions, est.)","pace",None,0),
 ("ORTG","ORtg (est.)","avg","ORtg (estimé)",0),("DRTG","DRtg (est.)","avg","DRtg (estimé)",1),("NET","Net rating (est.)","net",None,0),
 ("REB","Rebonds","avg","REB éq.",0),("REBC","Rebonds concédés","avg","REB conc.",1),("AST","Passes décisives","avg","AST éq.",0),("ASTC","Passes concédées","avg","AST conc.",1),
 ("STL","Interceptions","avg","STL éq.",0),("BLK","Contres","avg","BLK éq.",0),("3PM","Tirs à 3 pts réussis","avg","3PM éq.",0),("3PMC","3 pts concédés","avg","3PM conc.",1),("TOV","Pertes de balle","avg","TOV éq.",1)]
RGI={r[0]:i for i,r in enumerate(RGS)}
SHRG="CALCUL RANGS"
def RGC(code,kind="v"):
    """lettre de colonne dans CALCUL RANGS : v = valeur saison, r = rang saison, v10 = valeur 10 derniers, r10 = rang 10 derniers"""
    return CN(2+4*RGI[code]+{"v":0,"r":1,"v10":2,"r10":3}[kind])
DC=["Date","ID_Match","Saison","Compétition","ID_Joueur","Joueur","Équipe","Adversaire","Lieu","Résultat","Score équipe","Score adversaire","MIN","PTS","REB","ORB","DRB","AST","STL","BLK","TOV","PF","FGM","FGA","3PM","3PA","FTM","FTA","PR","PA","RA","PRA"]
LC=len(DC)-1; LASTC=CN(LC)   # AK

EXTRA_FILES=[str(HERE/f) for f in ("extra_defs.py","extra_sheets1.py","extra_sheets2.py","extra_sheets3.py","extra_rangs.py","extra_paris.py","extra_analyse.py","extra_sheets4.py","extra_cotes.py","extra_dashboard.py","extra_calc.py","extra_legende.py")]
def build(path,players=None,inputs=None,cache=None,preview=False,user=None):
    cache=cache or {}
    # 2023-24 retirée du classeur : on garde 2024-25, 2025-26 et la saison en cours
    D["J"]=D["J"][D["J"].saison!="2023-24"].reset_index(drop=True); D["TG"]=D["TG"][D["TG"].saison!="2023-24"].reset_index(drop=True); D["MM"]=D["MM"][D["MM"].saison!="2023-24"].reset_index(drop=True)
    D["PL"]=D["PL"][D["PL"].id.isin(set(D["J"].id))].reset_index(drop=True)
    J=D["J"]; TG=D["TG"]; MM=D["MM"].copy(); DIM=D["DIM"].copy(); PL=D["PL"].copy()
    DIM["nom"]=DIM.nom.replace({"LA Clippers":"Los Angeles Clippers"}); PL["nom"]=PL.nom.replace({"LA Clippers":"Los Angeles Clippers"})
    if players is not None:
        J=J[J.id.isin(players)]; PL=PL[PL.id.isin(players)]
    PL["act"]=PL.id.isin(set(J[J.saison=="2026-27"].id)).astype(int); _m27=J[J.saison=="2026-27"].groupby("id").MIN.mean(); _mall=J.sort_values("date").groupby("id").MIN.apply(lambda x:x.tail(30).mean())
    PL["mpg"]=PL.id.map(_m27).fillna(PL.id.map(_mall)).fillna(0)   # rôle : minutes moyennes (2026-27, sinon dernières apparitions)
    _g27=J[J.saison=="2026-27"].groupby("id").size(); PL["pari"]=((PL.act==1)&(PL.mpg>=MIN_MPG_PARIS)&(PL.id.map(_g27).fillna(0)>=MIN_MATCHS_JOUEUR)).astype(int)
    PL=PL.sort_values(["nom","act","mpg","joueur"],ascending=[True,False,False,True]).reset_index(drop=True)
    H=J[J.saison=="2026-27"].reset_index(drop=True); A=J[J.saison!="2026-27"].reset_index(drop=True)
    nH,nA,nEQ,nMM=len(H),len(A),len(TG),len(MM)
    _DMAX=J.date.max().strftime('%d/%m/%Y')
    wb=xlsxwriter.Workbook(path,{"nan_inf_to_errors":True}); wb.set_calc_mode("auto")
    F=lambda **k: wb.add_format({"font_name":"Arial","font_size":10,**k})
    f_t=F(bold=True,font_size=16,font_color="white",bg_color=NAVY,valign="vcenter"); f_sub=F(italic=True,font_color="#555555")
    f_h=F(bold=True,font_color="white",bg_color=NAVY,text_wrap=True,align="center",valign="vcenter",border=1,border_color=LG)
    f_lbl=F(bold=True,bg_color=GRY,border=1,border_color=LG); f_in=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True)
    f_txt=F(); f_wrap=F(text_wrap=True,valign="top"); f_b=F(bold=True)
    f_d=F(num_format="dd/mm/yyyy"); f_dt=F(num_format="dd/mm/yyyy hh:mm"); f_n0=F(num_format="0"); f_n1=F(num_format="0.0"); f_n2=F(num_format="0.00")
    f_p=F(num_format="0%",border=1,border_color=LG,align="center",bold=True); f_pp=F(num_format="0.0%")
    f_c=F(border=1,border_color=LG); f_cc=F(border=1,border_color=LG,align="center"); f_cn1=F(border=1,border_color=LG,align="center",num_format="0.0")
    f_cd=F(border=1,border_color=LG,num_format="dd/mm/yyyy",align="center")
    f_warn=F(bold=True,font_color="#8A4B00",bg_color="#FFF1D6",text_wrap=True,valign="vcenter"); f_sec=F(bold=True,font_size=12,font_color="white",bg_color="#274C77")
    f_link=F(font_color="blue",underline=1)
    cf={k:wb.add_format({"bg_color":c,"font_color":fc,"bold":True}) for k,(c,fc) in {"g3":("#1B5E20","white"),"g2":("#43A047","white"),"g1":("#C8E6C9","#1B5E20"),"y":("#FFE082","#5D4037"),"r":("#EF9A9A","#7F0000")}.items()}
    def pct_cf(ws,rng):
        tl=rng.split(":")[0].replace("$","")
        for lo,k in((0.95,"g3"),(0.85,"g2"),(0.70,"g1"),(0.50,"y")):
            ws.conditional_format(rng,{"type":"formula","criteria":f"=AND(ISNUMBER({tl}),{tl}>={lo})","format":cf[k],"stop_if_true":True})
        ws.conditional_format(rng,{"type":"formula","criteria":f"=AND(ISNUMBER({tl}),{tl}<0.5)","format":cf["r"]})
    def wf(ws,cell,formula,fmt=None):
        v=cache.get((ws.get_name(),cell)); 
        if v is None: ws.write_formula(cell,formula,fmt)
        else: ws.write_formula(cell,formula,fmt,v)
    # ordre des feuilles
    SHN={"DB":"TABLEAU DE BORD","SE":"STATISTIQUES ÉQUIPES","SJ":"STATISTIQUES JOUEURS","CL":"CALCUL CLASSEMENT","AB":"ABSENCES","TP":"TENDANCES PARIS","KS":"CALCUL SIM"}
    wsDB=wb.add_worksheet(SHN["DB"]); wsH=wb.add_worksheet(SH_H); wsA=wb.add_worksheet(SH_A); wsSE=wb.add_worksheet(SHN["SE"]); wsSJ=wb.add_worksheet(SHN["SJ"]); wsCL=wb.add_worksheet(SHN["CL"])
    wsAB=wb.add_worksheet(SHN["AB"]); wsN=wb.add_worksheet(SH_N); wsTP=wb.add_worksheet(SHN["TP"]); wsTN=wb.add_worksheet("TENDANCES DE LA NUIT"); wsM=wb.add_worksheet(SH_M)
    wsG=wb.add_worksheet(SH_G); wsC=wb.add_worksheet(SH_C); wsT=wb.add_worksheet(SH_CT); wsE=wb.add_worksheet(SH_EQ); wsL=wb.add_worksheet(SH_L); wsK=wb.add_worksheet(SH_K)
    wsKS=wb.add_worksheet(SHN["KS"])
    for w,c in((wsG,"#274C77"),(wsC,"#1B5E20"),(wsN,"#1B5E20"),(wsH,NAVY),(wsA,NAVY),(wsM,NAVY),(wsE,NAVY),(wsL,"#888888"),(wsK,"#888888"),(wsT,"#8A4B00"),(wsDB,"#C9A400"),(wsSE,"#1B5E20"),(wsSJ,"#1B5E20"),(wsCL,"#1B5E20"),(wsAB,"#8A4B00"),(wsTP,"#6A1B9A"),(wsTN,"#6A1B9A")): w.set_tab_color(c)
    for w in [wsKS,wsK,wsL,wsCL,wsN,wsSJ,wsG,wsM,wsH,wsA,wsT,wsE]: w.hide()
    # ===================== feuilles de données joueurs =====================
    def data_sheet(ws,df,title,note):
        ws.write(0,0,title,f_t); ws.set_row(0,26)
        for c in range(1,12): ws.write_blank(0,c,None,f_t)
        ws.write(1,0,note,f_sub)
        for c,h in enumerate(DC): ws.write(3,c,h,f_h)
        ws.set_row(3,32)
        for i,r in enumerate(df.itertuples(index=False)):
            row=4+i; x=row+1
            ws.write_datetime(row,0,r.date.to_pydatetime(),f_d); ws.write_string(row,1,r.id_match); ws.write_string(row,2,r.saison); ws.write_string(row,3,r.competition)
            ws.write_number(row,4,r.id); ws.write_string(row,5,r.joueur); ws.write_string(row,6,r.equipe); ws.write_string(row,7,r.adv); ws.write_string(row,8,r.lieu)
            ws.write_string(row,9,r.res_fr if isinstance(r.res_fr,str) else ""); 
            ws.write_number(row,10,r.sc_eq) if pd.notna(r.sc_eq) else ws.write_blank(row,10,None)
            ws.write_number(row,11,r.sc_adv) if pd.notna(r.sc_adv) else ws.write_blank(row,11,None)
            vals=[r.MIN,r.PTS,r.REB,r.ORB,r.DRB,r.AST,r.STL,r.BLK,r.TOV,r.PF,r.FGM,r.FGA,r._21 if False else getattr(r,"_22",None)]
        return
    # (version rapide, par tableaux numpy)
    def data_sheet2(ws,df,title,note):
        ws.write(0,0,title,f_t); ws.set_row(0,26)
        for c in range(1,14): ws.write_blank(0,c,None,f_t)
        ws.write(1,0,note,f_sub)
        for c,h in enumerate(DC): ws.write(3,c,h,f_h)
        ws.set_row(3,32); ws.freeze_panes(4,6)
        ws.set_column(0,0,11); ws.set_column(1,1,17); ws.set_column(2,3,15); ws.set_column(4,4,10); ws.set_column(5,5,24); ws.set_column(6,9,9); ws.set_column(10,31,7)
        cols={k:df[k].tolist() for k in df.columns}
        num=lambda v:None if (v is None or (isinstance(v,float) and np.isnan(v))) else v
        for i in range(len(df)):
            row=4+i; x=row+1
            ws.write_datetime(row,0,cols["date"][i].to_pydatetime(),f_d); ws.write_string(row,1,cols["id_match"][i]); ws.write_string(row,2,cols["saison"][i]); ws.write_string(row,3,cols["competition"][i])
            ws.write_number(row,4,cols["id"][i]); ws.write_string(row,5,cols["joueur"][i]); ws.write_string(row,6,cols["equipe"][i]); ws.write_string(row,7,cols["adv"][i]); ws.write_string(row,8,cols["lieu"][i])
            rf=cols["res_fr"][i]; ws.write_string(row,9,rf if isinstance(rf,str) else "")
            for cc,k in((10,"sc_eq"),(11,"sc_adv")):
                v=num(cols[k][i]); ws.write_number(row,cc,v) if v is not None else ws.write_blank(row,cc,None)
            ws.write_number(row,12,cols["MIN"][i])
            for cc,k in zip(range(13,28),["PTS","REB","ORB","DRB","AST","STL","BLK","TOV","PF","FGM","FGA","3PM","3PA","FTM","FTA"]):
                v=num(cols[k][i]); ws.write_number(row,cc,v) if v is not None else ws.write_blank(row,cc,None)
            p,r_,a=cols["PTS"][i],cols["REB"][i],cols["AST"][i]
            ws.write_number(row,28,p+r_); ws.write_number(row,29,p+a)   # PR, PA : valeurs (plus de formules, classeur plus léger)
            ws.write_number(row,30,r_+a); ws.write_number(row,31,p+r_+a)   # RA, PRA
        ws.autofilter(3,0,3+len(df),LC)
    data_sheet2(wsH,H,"HISTORIQUE 2026-2027 — une ligne = un joueur lors d'un match",f"Saison 2026-27, saison régulière. Dernière date présente : {H.date.max():%d/%m/%Y}. Trié par joueur puis date (ne pas retrier : les formules en dépendent). PR/PA/RA/PRA = valeurs calculées à la construction.")
    data_sheet2(wsA,A,"ARCHIVES — saisons 2024-25 et 2025-26 (saison régulière + playoffs)","Playoffs 2024-25 et 2025-26 : lieu domicile/extérieur non disponible. Trié par joueur puis date.")
    rngA=lambda col:f"{q(SH_A)}${col}$5:${col}${4+nA}"; rngH=lambda col:f"{q(SH_H)}${col}$5:${col}${4+nH}"
    # ===================== BD ÉQUIPES =====================
    EQC=["Clé match","Clé bloc","Saison","Compétition","Date","Équipe","Adversaire","Lieu","Résultat"]
    for s in ST18: EQC+= [s+" éq.",s+" conc."]
    EQC+=["ORtg (estimé)","DRtg (estimé)"]+["Rang déf. "+s for s in RK]+["Source"]
    ci={h:i for i,h in enumerate(EQC)}; LE=CN(len(EQC)-1)
    wsE.write(0,0,"BD ÉQUIPES — une ligne = une équipe lors d'un match (« éq. » = équipe, « conc. » = concédé à l'adversaire)",f_t); wsE.set_row(0,26)
    for c in range(1,8): wsE.write_blank(0,c,None,f_t)
    wsE.write(1,0,"Saison régulière : résultats d'équipe (CSV). Playoffs : agrégation des logs joueurs (dérivé, 99,8 % identique aux officiels en saison régulière). ORtg/DRtg = estimations de la source. Rangs défensifs calculés avant le match (≥ 5 matchs).",f_sub)
    for c,h in enumerate(EQC): wsE.write(3,c,h,f_h)
    wsE.set_row(3,32); wsE.freeze_panes(4,6); wsE.set_column(0,1,16); wsE.set_column(2,3,15); wsE.set_column(4,4,11); wsE.set_column(5,8,9); wsE.set_column(9,9+36,8); wsE.set_column(9+36+2,9+36+2+13,20); wsE.set_column(len(EQC)-1,len(EQC)-1,30)
    T=TG; g=lambda k:T[k].tolist()
    for i in range(nEQ):
        row=4+i; x=row+1
        wsE.write_string(row,0,g("cle")[i]); wsE.write_string(row,1,g("bloc")[i]); wsE.write_string(row,2,g("saison")[i]); wsE.write_string(row,3,g("competition")[i])
        wsE.write_datetime(row,4,g("date")[i].to_pydatetime(),f_d); wsE.write_string(row,5,g("equipe")[i]); wsE.write_string(row,6,g("adv")[i]); wsE.write_string(row,7,g("lieu")[i]); wsE.write_string(row,8,g("res_fr")[i] if isinstance(g("res_fr")[i],str) else "")
        for s in ST18:
            c1=ci[s+" éq."]; c2=ci[s+" conc."]
            if s in("PR","PA","RA","PRA"):
                comp={"PR":["PTS","REB"],"PA":["PTS","AST"],"RA":["REB","AST"],"PRA":["PTS","REB","AST"]}[s]
                fo="="+"+".join(f"{CN(ci[k+' éq.'])}{x}" for k in comp); fc="="+"+".join(f"{CN(ci[k+' conc.'])}{x}" for k in comp)
                wsE.write_formula(row,c1,fo,None,float(g(s)[i])); wsE.write_formula(row,c2,fc,None,float(g(s+"_c")[i]))
            else:
                wsE.write_number(row,c1,g(s)[i]); wsE.write_number(row,c2,g(s+"_c")[i])
        for k in("ORtg_est","DRtg_est"):
            v=g(k)[i]; 
            if v==v and v is not None: wsE.write_number(row,ci["ORtg (estimé)" if k=="ORtg_est" else "DRtg (estimé)"],v)
        for s in RK: wsE.write_string(row,ci["Rang déf. "+s],g("Rang_"+s)[i])
        wsE.write_string(row,ci["Source"],g("source")[i])
    wsE.autofilter(3,0,3+nEQ,len(EQC)-1)
    rE=lambda col:f"{q(SH_EQ)}${col}$5:${col}${4+nEQ}"
    # ===================== RÉFÉRENTIEL MATCHS =====================
    MC=["ID_Match","ID NBA","Date (ET/US)","Heure ET","Date et heure (France)","Saison","Compétition","Domicile","Extérieur","Terrain neutre","Score domicile","Score extérieur","Statut","Coupe NBA","Note lieu","Fiabilité du lieu domicile/extérieur","Source"]
    wsM.write(0,0,"RÉFÉRENTIEL MATCHS — une ligne = une rencontre (identifiant unique)",f_t); wsM.set_row(0,26)
    for c in range(1,8): wsM.write_blank(0,c,None,f_t)
    wsM.write(1,0,"ID_Match = date_ÉQUIPE1_ÉQUIPE2 (ordre alphabétique). Matchs à venir : calendrier PDF NBA du 13/08/2026, sous réserve de modifications ; 30 matchs liés à la Coupe NBA (4-11 déc.) ne sont pas encore planifiés. Heure France calculée depuis l'heure ET avec les fuseaux réels (décalage 5 h ou 6 h).",f_sub)
    for c,h in enumerate(MC): wsM.write(3,c,h,f_h)
    wsM.set_row(3,32); wsM.freeze_panes(4,3); wsM.set_column(0,0,18); wsM.set_column(1,1,12); wsM.set_column(2,3,11); wsM.set_column(4,4,17); wsM.set_column(5,6,15); wsM.set_column(7,8,9); wsM.set_column(9,12,11); wsM.set_column(13,14,22); wsM.set_column(15,16,36)
    for i,r in enumerate(MM.itertuples(index=False)):
        row=4+i
        wsM.write_string(row,0,r.id_match); wsM.write_string(row,1,r.id_nba); wsM.write_datetime(row,2,r.date.to_pydatetime(),f_d)
        wsM.write_string(row,3,r.et_txt if isinstance(r.et_txt,str) else "")
        if pd.notna(r.fr_dt): wsM.write_datetime(row,4,r.fr_dt.to_pydatetime(),f_dt)
        wsM.write_string(row,5,r.saison); wsM.write_string(row,6,r.competition); wsM.write_string(row,7,r.dom); wsM.write_string(row,8,r.ext); wsM.write_string(row,9,r.neutre)
        if pd.notna(r.sd): wsM.write_number(row,10,r.sd); wsM.write_number(row,11,r.se)
        wsM.write_string(row,12,r.statut); wsM.write_string(row,13,r.coupe if isinstance(r.coupe,str) else ""); wsM.write_string(row,14,r.note if isinstance(r.note,str) else "")
        wsM.write_string(row,15,r.fiab); wsM.write_string(row,16,r.source)
    wsM.autofilter(3,0,3+nMM,len(MC)-1)
    rM=lambda col:f"{q(SH_M)}${col}$5:${col}${4+nMM}"
    # ===================== LISTES =====================
    wsL.write_row(0,0,["Équipe (dernière connue)","Joueur","ID","Dernier match","Actif 2026-27","Pariable (minutes)"],f_h)
    for i,r in enumerate(PL.itertuples(index=False)):
        wsL.write_string(1+i,0,r.nom); wsL.write_string(1+i,1,r.joueur); wsL.write_number(1+i,2,r.id); wsL.write_datetime(1+i,3,pd.Timestamp(r.dernier).to_pydatetime(),f_d); wsL.write_number(1+i,4,r.act); wsL.write_number(1+i,5,r.pari)
    nPL=len(PL)
    _rk=PL[PL.act==1].groupby("nom").mpg.rank(ascending=False,method="first")
    wsL.write(0,60,"Minutes moy. 2026-27",f_h); wsL.write(0,61,"Rang minutes dans l'équipe",f_h)
    for _i,_r in enumerate(PL.itertuples(index=False)):
        wsL.write_number(1+_i,60,float(_r.mpg))
        if _r.act==1: wsL.write_number(1+_i,61,int(_rk.get(PL.index[_i],99)))
    wsL.write_row(0,6,["Abr.","Équipe","Conférence","Division","V (sais. rég.)","D (sais. rég.)","% victoires","Rang conf. (approx.)"],f_h)
    for i,r in enumerate(DIM.itertuples(index=False)):
        x=2+i
        wsL.write_string(x-1,6,r.abbr); wsL.write_string(x-1,7,r.nom); wsL.write_string(x-1,8,r.conf); wsL.write_string(x-1,9,r.div)
        wsL.write_formula(x-1,10,f'=COUNTIFS({rE("C")},$P$2,{rE("D")},"Saison régulière",{rE("F")},G{x},{rE("I")},"V")')
        wsL.write_formula(x-1,11,f'=COUNTIFS({rE("C")},$P$2,{rE("D")},"Saison régulière",{rE("F")},G{x},{rE("I")},"D")')
        wsL.write_formula(x-1,12,f'=IF(K{x}+L{x}=0,0,K{x}/(K{x}+L{x}))',f_pp)
        wsL.write_formula(x-1,13,f'=COUNTIFS($I$2:$I$31,I{x},$M$2:$M$31,">"&M{x})+1')
    wsL.write(0,14,"Saison courante",f_h); wsL.write(1,15-1+0+1-1,"")  # placeholder
    wsL.write_string(1,15,"2026-27")
    wsL.write(0,15,"Saison courante (paramètre)",f_h)
    wsL.write_column(0,49,["Adversaire (liste simple)"],f_h); wsL.write_column(1,49,["Tous les adversaires"]+DIM.nom.tolist())
    wsL.write_column(0,18,["Adversaire"],f_h); wsL.write_column(1,18,["Tous les adversaires","Adversaire de la fiche match"]+DIM.nom.tolist())
    wsL.write_column(0,19,["Lieu"],f_h); wsL.write_column(1,19,["Tous les matchs","Domicile uniquement","Extérieur uniquement"])
    wsL.write_column(0,20,["Période"],f_h); wsL.write_column(1,20,["5 derniers matchs","10 derniers matchs","20 derniers matchs","Saison complète"])
    wsL.write_column(0,21,["Compétition"],f_h); wsL.write_column(1,21,["Saison régulière","Play-in","Playoffs","Toutes les compétitions"])
    wsL.write_column(0,22,["Saison"],f_h); wsL.write_column(1,22,["2026-27","2025-26","2024-25","Toutes les saisons"])
    wsL.write_column(0,24,["Statistique"],f_h); wsL.write_column(1,24,STATS)
    for j,s in enumerate(STATS):
        wsL.write(0,26+j,s,f_h); wsL.write_number(1,26+j,len(THR_P[s]))
        for k,v in enumerate(THR_P[s]): wsL.write_number(2+k,26+j,v)
    wsL.set_column(0,0,26); wsL.set_column(1,1,26); wsL.set_column(7,7,26); wsL.set_column(18,22,20); wsL.set_column(15,15,18)
    wsL.write(0,25,"",f_h)
    def make_calc(wsI,wsK,SHI,SHK,DJ,legend,title,inputs=None,team_fixed=False,conf_cell=None):
        # ===================== CALCUL (technique) =====================
        KMAX=400; R0=18; R1=R0+KMAX-1   # lignes Excel 18..417
        P=lambda c:f"${c}${R0}:${c}${R1}"
        C=q(SHI)
        wsK.write(0,0,"CALCUL — zone technique du calculateur (ne pas modifier)",f_b)
        par=[("ID joueur",f'=IFERROR(INDEX({q(SH_L)}$C$2:$C$2000,MATCH({C}$C$6,{q(SH_L)}$B$2:$B$2000,0)),0)'),
         ("Début bloc ARCHIVES",f'=IFERROR(MATCH(B2,{rngA("E")},0),0)'),("Nb matchs ARCHIVES",f'=COUNTIF({rngA("E")},B2)'),
         ("Début bloc HISTORIQUE",f'=IFERROR(MATCH(B2,{rngH("E")},0),0)'),("Nb matchs HISTORIQUE",f'=COUNTIF({rngH("E")},B2)'),("Total matchs joueur","=B4+B6"),
         ("N° colonne statistique",f'=MATCH({C}$C$7,{q(SH_A)}$A$4:${LASTC}$4,0)'),("Seuil",f'={C}$C$8'),
         ("Saison",f'=IF({C}$C$9="Toutes les saisons","Toutes",{C}$C$9)'),("Compétition",f'=IF({C}$C$10="Toutes les compétitions","Toutes",{C}$C$10)'),
         ("Lieu",f'=IF({C}$C$12="Domicile uniquement","Domicile",IF({C}$C$12="Extérieur uniquement","Extérieur","Tous"))'),
         ("Adversaire (abr.)",f'=IF({C}$C$13="Tous les adversaires","Tous",IF({C}$C$13="Adversaire de la fiche match",IFERROR(IF(INDEX({q(SH_L)}$G$2:$G$31,MATCH({C}$C$5,{q(SH_L)}$H$2:$H$31,0))=INDEX({q(SH_N)}$Q$10:$Q$25,{q(SH_N)}$C$30),INDEX({q(SH_N)}$R$10:$R$25,{q(SH_N)}$C$30),IF(INDEX({q(SH_L)}$G$2:$G$31,MATCH({C}$C$5,{q(SH_L)}$H$2:$H$31,0))=INDEX({q(SH_N)}$R$10:$R$25,{q(SH_N)}$C$30),INDEX({q(SH_N)}$Q$10:$Q$25,{q(SH_N)}$C$30),"Tous")),"Tous"),INDEX({q(SH_L)}$G$2:$G$31,MATCH({C}$C$13,{q(SH_L)}$H$2:$H$31,0))))'),
         ("N matchs période",f'=IF({C}$C$11="Saison complète",9999,VALUE(LEFT({C}$C$11,FIND(" ",{C}$C$11)-1)))'),
         ("Adversaire confrontations (abr.)",("=B13" if not conf_cell else f'=IFERROR(INDEX({q(SH_L)}$G$2:$G$31,MATCH({conf_cell},{q(SH_L)}$H$2:$H$31,0)),"Tous")'))]
        for i,(lab,fm) in enumerate(par): wsK.write(1+i,0,lab); wf(wsK,f"B{2+i}",fm)
        hd=["k","rang","ligne source","archives?","Date","Saison","Compétition","Lieu","Adversaire","Stat","pass principal","pass dom.","pass ext.","pass adv.","rang récence","dans échantillon","seuil atteint","cumul échantillon","moy. avant match","ligne BD ÉQUIPES adv."]
        wsK.write_row(R0-2,0,hd,f_h)
        for k in range(1,KMAX+1):
            r=R0+k-1; x=r
            wf(wsK,f"A{x}",f"={k}")
            wf(wsK,f"B{x}",f'=IF(A{x}<=$B$7,A{x},"")')
            wf(wsK,f"C{x}",f'=IF(B{x}="","",IF(B{x}<=$B$4,$B$3+B{x}-1,$B$5+B{x}-$B$4-1))')
            wf(wsK,f"D{x}",f'=IF(B{x}="","",IF(B{x}<=$B$4,1,0))')
            def pk(col,rng_a,rng_h): return f'=IF(B{x}="","",IF(D{x}=1,INDEX({rng_a},C{x}),INDEX({rng_h},C{x})))'
            wf(wsK,f"E{x}",pk("A",rngA("A"),rngH("A"))); wf(wsK,f"F{x}",pk("C",rngA("C"),rngH("C"))); wf(wsK,f"G{x}",pk("D",rngA("D"),rngH("D")))
            wf(wsK,f"H{x}",pk("I",rngA("I"),rngH("I"))); wf(wsK,f"I{x}",pk("H",rngA("H"),rngH("H")))
            fa=f"{q(SH_A)}$A$5:${LASTC}${4+nA}"; fh=f"{q(SH_H)}$A$5:${LASTC}${4+nH}"
            wf(wsK,f"J{x}",f'=IF(B{x}="","",IF(D{x}=1,INDEX({fa},C{x},$B$8),INDEX({fh},C{x},$B$8)))')
            base=f'OR($B$10="Toutes",F{x}=$B$10),OR($B$11="Toutes",G{x}=$B$11)'
            wf(wsK,f"BN{x}",f'=IF(B{x}="","",IF(AND({base},OR($B$12="Tous",H{x}=$B$12),OR($B$13="Tous",I{x}=$B$13)),1,0))')
            wf(wsK,f"K{x}",f'=IF(B{x}="","",IF(AND(BN{x}=1,OR($BQ$5=0,BE{x}="ABS")),1,0))')
            wf(wsK,f"L{x}",f'=IF(B{x}="","",IF(AND({base},H{x}="Domicile",OR($B$13="Tous",I{x}=$B$13),OR($BQ$5=0,BE{x}="ABS")),1,0))')
            wf(wsK,f"M{x}",f'=IF(B{x}="","",IF(AND({base},H{x}="Extérieur",OR($B$13="Tous",I{x}=$B$13),OR($BQ$5=0,BE{x}="ABS")),1,0))')
            wf(wsK,f"N{x}",f'=IF(B{x}="","",IF(AND(OR($B$11="Toutes",G{x}=$B$11),$B$15<>"Tous",I{x}=$B$15,OR($BQ$5=0,BE{x}="ABS")),1,0))')
            wf(wsK,f"AR{x}",f'=IF(N{x}=1,SUM(N{x}:N${R1}),"")')
            wf(wsK,f"O{x}",f'=IF(K{x}=1,SUM(K{x}:K${R1}),"")')
            wf(wsK,f"P{x}",f'=IF(K{x}=1,IF(O{x}<=$B$14,1,0),"")')
            wf(wsK,f"Q{x}",f'=IF(P{x}=1,IF(J{x}>=$B$9,1,0),"")')
            wf(wsK,f"R{x}",f'=IF(B{x}="","",SUM(P${R0}:P{x}))')
            wf(wsK,f"S{x}",f'=IF(B{x}="","",IFERROR(AVERAGEIFS({P("J")},{P("E")},"<"&E{x},{P("F")},F{x},{P("G")},G{x}),""))')
            wf(wsK,f"T{x}",f'=IF(B{x}="","",IFERROR(MATCH(I{x}&"|"&E{x},{rE("A")},0),""))')
        # synthèse
        wsK.write(0,4,"Synthèse",f_b)
        syn=[("N échantillon",f"=SUM({P('P')})"),("Seuil atteint",f"=SUM({P('Q')})"),("% réussite",'=IF(F2>0,F3/F2,"")'),
             ("Moyenne",f'=IF(F2>0,AVERAGEIFS({P("J")},{P("P")},1),"")'),("Max",f'=IF(F2>0,_xlfn.MAXIFS({P("J")},{P("P")},1),"")'),("Min",f'=IF(F2>0,_xlfn.MINIFS({P("J")},{P("P")},1),"")')]
        for i,(lab,fm) in enumerate(syn): wsK.write(1+i,4,lab); wf(wsK,f"F{2+i}",fm)
        # comparaisons (lignes 10..16) : n, réussites, %, moyenne
        cmp=[("5 derniers matchs","O","<=5"),("10 derniers matchs","O","<=10"),("20 derniers matchs","O","<=20"),("Saison complète (échantillon filtré)","K","1"),
             ("Domicile (hors filtre lieu)","L","1"),("Extérieur (hors filtre lieu)","M","1"),("Contre l'adversaire (toutes saisons, hors filtre lieu)","N","1")]
        wsK.write_row(8,4,["Comparaison","n","réussites","%","moyenne"],f_h)
        for i,(lab,col,crit) in enumerate(cmp):
            x=10+i; wsK.write(x-1,4,lab)
            cr=f'"{crit}"' if crit.startswith("<") else "1"
            wf(wsK,f"F{x}",f'=COUNTIFS({P(col)},{cr})'); wf(wsK,f"G{x}",f'=COUNTIFS({P(col)},{cr},{P("J")},">="&$B$9)')
            wf(wsK,f"H{x}",f'=IF(F{x}>0,G{x}/F{x},"")'); wf(wsK,f"I{x}",f'=IFERROR(AVERAGEIFS({P("J")},{P(col)},{cr}),"")')
        # 10 derniers (hors période)
        wsK.write_row(0,10,["t","ligne","valeur (plus récent d'abord)"],f_h)
        for t in range(1,11):
            x=1+t; wf(wsK,f"K{x}",f"={t}") if False else wsK.write_number(x,10,t)
            wf(wsK,f"L{x+1}",f'=IFERROR(MATCH(K{x+1},{P("O")},0),"")'); wf(wsK,f"M{x+1}",f'=IF(L{x+1}="","",INDEX({P("J")},L{x+1}))')
        # détail : 100 lignes
        wsK.write_row(R0-2,21,["j","ligne helper","ligne source","archives?","Date","Saison","Compétition","Lieu","Adversaire","Stat","moy. avant","ligne ÉQ. adv.","atteint"],f_h)
        for j in range(1,DJ+1):
            x=R0+j-1
            wf(wsK,f"V{x}",f"={j}")
            wf(wsK,f"W{x}",f'=IF(V{x}<=MIN({DJ},$F$2),MATCH($F$2-V{x}+1,{P("R")},0),"")')
            for col,src in(("X","C"),("Y","D"),("Z","E"),("AA","F"),("AB","G"),("AC","H"),("AD","I"),("AE","J"),("AF","S"),("AG","T")):
                wf(wsK,f"{col}{x}",f'=IF($W{x}="","",INDEX({P(src)},$W{x}))')
            wf(wsK,f"AH{x}",f'=IF($W{x}="","",IF(AE{x}>=$B$9,1,0))')
        # bloc graphique : 30 emplacements chronologiques
        NG=30; wsK.write_row(R0-2,36,["s","j","étiquette","atteint","non atteint","seuil"],f_h)
        wf(wsK,"AK1",f'="Évolution : "&{C}$C$7&" — "&{C}$C$6&" (seuil ≥ "&{C}$C$8&")"&IF($BQ$5>0," — uniquement les matchs où sont absents : "&$BQ$6,"")')
        for s in range(1,NG+1):
            x=R0+s-1
            wf(wsK,f"AK{x}",f"={s}")
            wf(wsK,f"AL{x}",f'=IF(AK{x}<=MIN({NG},$F$2),MIN({NG},$F$2)-AK{x}+1,"")')
            wf(wsK,f"AM{x}",f'=IF(AL{x}="","",DAY(INDEX($Z${R0}:$Z${R0+DJ-1},AL{x}))&"/"&MONTH(INDEX($Z${R0}:$Z${R0+DJ-1},AL{x}))&" "&INDEX($AD${R0}:$AD${R0+DJ-1},AL{x}))')
            wf(wsK,f"AN{x}",f'=IF(AL{x}="","",IF(INDEX($AH${R0}:$AH${R0+DJ-1},AL{x})=1,INDEX($AE${R0}:$AE${R0+DJ-1},AL{x}),""))')
            wf(wsK,f"AO{x}",f'=IF(AL{x}="","",IF(INDEX($AH${R0}:$AH${R0+DJ-1},AL{x})=0,INDEX($AE${R0}:$AE${R0+DJ-1},AL{x}),""))')
            wf(wsK,f"AP{x}",f'=IF($F$2>0,$B$9,"")')
        wsK.write_row(R0-2,45,["j conf.","ligne helper","ligne source","archives?"],f_h)
        for j in range(1,21):
            x=R0+j-1
            wf(wsK,f"AT{x}",f"={j}"); wf(wsK,f"AU{x}",f'=IFERROR(MATCH(AT{x},{P("AR")},0),"")')
            wf(wsK,f"AV{x}",f'=IF(AU{x}="","",INDEX({P("C")},AU{x}))'); wf(wsK,f"AW{x}",f'=IF(AU{x}="","",INDEX({P("D")},AU{x}))')
        wsK.set_column(0,0,26); wsK.set_column(4,4,34)
        # ===================== CALCULATEUR =====================
        ws=wsI; ws.hide_gridlines(2); ws.set_column(0,0,2); ws.set_column(1,1,40); ws.set_column(2,2,30); ws.set_column(3,5,13); ws.set_column(6,21,13)
        ws.set_row(1,30); ws.write(1,1,title,f_t)
        for c in range(2,14): ws.write_blank(1,c,None,f_t)
        ws.merge_range(2,1,2,13,"⚠ Une fréquence historique observée n'est PAS une probabilité garantie pour le prochain match. « Seuil atteint » = statistique ≥ seuil (un joueur à exactement 30 PRA atteint le seuil 30).",f_warn); ws.set_row(2,32)
        lab=["Équipe","Joueur","Statistique","Seuil (≥)","Saison","Compétition","Période","Lieu","Adversaire"]
        L=lambda s:q(SH_L)+s
        dv_src=[f"={L('$H$2:$H$31')}",None,f"={L('$Y$2:$Y$9')}",None,f"={L('$W$2:$W$5')}",f"={L('$V$2:$V$5')}",f"={L('$U$2:$U$5')}",f"={L('$T$2:$T$4')}",f"={L('$S$2:$S$33')}"]
        dv_j=f"=OFFSET({L('$B$2')},MATCH($C$5,{L('$A$2:$A$2000')},0)-1,0,COUNTIF({L('$A$2:$A$2000')},$C$5),1)"
        dv_t=f"=OFFSET({L('$AA$3')},0,MATCH($C$7,{L('$AA$1:$AT$1')},0)-1,INDEX({L('$AA$2:$AT$2')},MATCH($C$7,{L('$AA$1:$AT$1')},0)),1)"
        ini=inputs or {}
        default=[ini.get("equipe","Oklahoma City Thunder"),ini.get("joueur","Shai Gilgeous-Alexander"),ini.get("stat","PTS"),ini.get("seuil",25),ini.get("saison","2026-27"),ini.get("comp","Saison régulière"),ini.get("periode","10 derniers matchs"),ini.get("lieu","Tous les matchs"),ini.get("adv","Tous les adversaires")]
        for i,(l,dv) in enumerate(zip(lab,dv_src)):
            r=4+i; ws.write(r,1,l,f_lbl)
            (ws.write_number if isinstance(default[i],(int,float)) else ws.write_string)(r,2,default[i],f_in)
            if i==0 and team_fixed: continue
            if i==1: ws.data_validation(r,2,r,2,{"validate":"list","source":dv_j})
            elif i==3: ws.data_validation(r,2,r,2,{"validate":"list","source":dv_t,"error_type":"warning","error_title":"Seuil personnalisé","error_message":"Ce seuil n'est pas dans la liste proposée. Utilisez un nombre entier (« au moins N »)."})
            else: ws.data_validation(r,2,r,2,{"validate":"list","source":dv})
        K=q(SHK)
        ws.write(14,1,"RÉSULTATS",f_sec); ws.write_blank(14,2,None,f_sec)
        res=[("Matchs où le seuil est atteint",f"={K}F3",f_cc),("Taille de l'échantillon (matchs)",f"={K}F2",f_cc),("Taux de réussite historique",f'=IF({K}F2>0,{K}F3/{K}F2,"")',f_p),
         ("Lecture",f'=IF({K}F2>0,{K}F3&"/"&{K}F2&" = "&ROUND({K}F3/{K}F2*100,0)&" %","Aucun match dans l\'échantillon")',f_cc),
         ("Niveau de fréquence",'=IF(C18="","—",IF(C18>=0.95,"Exceptionnelle (≥ 95 %)",IF(C18>=0.85,"Très élevée (85–95 %)",IF(C18>=0.7,"Élevée (70–85 %)",IF(C18>=0.5,"Moyenne (50–70 %)","Faible (< 50 %)")))))',f_cc),
         ("Fiabilité de l'échantillon",'=IF(C17=0,"Aucun match",IF(C17<5,"Échantillon très faible (< 5 matchs)",IF(C17<10,"Résultats à confirmer (5–9 matchs)","Échantillon plus intéressant (≥ 10 matchs)")))',f_cc),
         ("Moyenne de la statistique",f"={K}F5",f_cn1),("Meilleure performance",f"={K}F6",f_cn1),("Plus faible performance",f"={K}F7",f_cn1)]
        for i,(l,fm,fmt) in enumerate(res):
            ws.write(15+i,1,l,f_lbl); wf(ws,f"C{16+i}",fm,fmt)
        pct_cf(ws,"C18")
        ws.write(24,1,"Stat. sur les 10 derniers matchs (du plus récent au plus ancien)",F(bold=True,bg_color=GRY,border=1,border_color=LG,text_wrap=True))
        parts=[f'IF({K}M{1+t+1}="","",{"" if t==1 else chr(34)+" / "+chr(34)+"&"}ROUND({K}M{1+t+1},1))' for t in range(1,11)]
        wf(ws,"C25","="+"&".join(parts),F(border=1,border_color=LG,text_wrap=True,valign="top")); ws.set_row(24,44)
        wf(ws,"B26",f'=IF({K}$BQ$5=0,"(échantillon filtré par saison, compétition, lieu et adversaire ; la période n\'intervient pas)","FILTRE ABSENCES ACTIF : uniquement les matchs où sont absents "&{K}$BQ$6&" (le joueur a joué ; tous les tableaux et le graphique en tiennent compte)")',f_sub)
        # comparaisons
        ws.write(27,1,"COMPARAISONS (mêmes statistique et seuil)",f_sec)
        for c in range(2,6): ws.write_blank(27,c,None,f_sec)
        ws.write_row(28,1,["Échantillon","Réussites","Matchs","% réussite","Moyenne"],f_h)
        for i,(l,_,_) in enumerate(cmp):
            r=29+i; x=r+1; kx=10+i
            ws.write(r,1,l,f_lbl); wf(ws,f"C{x}",f"={K}G{kx}",f_cc); wf(ws,f"D{x}",f"={K}F{kx}",f_cc); wf(ws,f"E{x}",f"={K}H{kx}",f_p); wf(ws,f"F{x}",f"={K}I{kx}",f_cn1)
        pct_cf(ws,"E30:E36")
        ws.write(36,1,"Impact des absences",f_lbl); ws.merge_range(36,2,36,5,"Choisissez 1 à 3 coéquipiers absents (J27 à J29) : résultats, comparaisons, graphique et détail ne gardent alors QUE les matchs concernés.",F(italic=True,font_color="#1B5E20",border=1,border_color=LG,text_wrap=True)); ws.set_row(36,30)
        if legend: ws.write_url(37,1,"internal:'CALCULATEUR'!B147",f_link,"Légende des abréviations ↓")
        # tableau détail
        HR=39; ws.write(HR-1,1,"DÉTAIL DES MATCHS DE L'ÉCHANTILLON (du plus récent au plus ancien, 100 max.)",f_sec)
        for c in range(2,22): ws.write_blank(HR-1,c,None,f_sec)
        dh=["Date","Adversaire","Lieu","Score (équipe – adv.)","Rés.","MIN","Stat. sélectionnée","Seuil atteint","Moy. joueur avant match","PTS","REB","AST","3PM / 3PA","STL","BLK","TOV","","","","",""]
        for c,h in enumerate(dh[:16]): ws.write(HR,1+c,h,f_h)
        st=f"{C}$C$7"
        for off,txt in enumerate(['="Adv. : "&{s}&" pris (match)"','="Adv. : moy. "&{s}&" prise avant match"','="Adv. : "&{s}&" concédé (match)"','="Adv. : moy. "&{s}&" concédée avant match"']):
            wf(ws,f"{CN(17+off)}{HR+1}",txt.format(s=st),f_h)
        ws.write(HR,21,"Classement défensif adv. (avant match)",f_h); ws.set_row(HR,44)
        hdrE=f"{q(SH_EQ)}$A$4:${LE}$4"; EQbody=lambda: f"{q(SH_EQ)}$A$5:${LE}${4+nEQ}"
        fA=f"{q(SH_A)}$A$5:${LASTC}${4+nA}"; fH=f"{q(SH_H)}$A$5:${LASTC}${4+nH}"
        def fetch(col_idx,x): return f'IF({K}$Y{x}=1,INDEX({fA},{K}$X{x},{col_idx}),INDEX({fH},{K}$X{x},{col_idx}))'
        for j in range(1,DJ+1):
            r=HR+j; x=R0+j-1; xr=r+1
            g0=f'{K}$W{x}=""'
            wf(ws,f"B{xr}",f'=IF({g0},"",{K}Z{x})',f_cd); wf(ws,f"C{xr}",f'=IF({g0},"",{K}AD{x})',f_cc); wf(ws,f"D{xr}",f'=IF({g0},"",{K}AC{x})',f_cc)
            wf(ws,f"E{xr}",f'=IF({g0},"",IF({fetch(11,x)}="","n.d.",{fetch(11,x)}&" – "&{fetch(12,x)}))',f_cc)
            wf(ws,f"F{xr}",f'=IF({g0},"",{fetch(10,x)})',f_cc)
            wf(ws,f"G{xr}",f'=IF({g0},"",ROUND({fetch(13,x)},0))',f_cc)
            wf(ws,f"H{xr}",f'=IF({g0},"",{K}AE{x})',F(border=1,border_color=LG,align="center",bold=True))
            wf(ws,f"I{xr}",f'=IF({g0},"",IF({K}AH{x}=1,"✔","✘"))',F(border=1,border_color=LG,align="center",bold=True))
            wf(ws,f"J{xr}",f'=IF({g0},"",IF({K}AF{x}="","—",ROUND({K}AF{x},1)))',f_cn1)
            for c,ix in(("K",14),("L",15),("N",18)): pass
            wf(ws,f"K{xr}",f'=IF({g0},"",{fetch(14,x)})',f_cc); wf(ws,f"L{xr}",f'=IF({g0},"",{fetch(15,x)})',f_cc); wf(ws,f"M{xr}",f'=IF({g0},"",{fetch(18,x)})',f_cc)
            wf(ws,f"N{xr}",f'=IF({g0},"",{fetch(25,x)}&" / "&{fetch(26,x)})',f_cc)
            wf(ws,f"O{xr}",f'=IF({g0},"",{fetch(19,x)})',f_cc); wf(ws,f"P{xr}",f'=IF({g0},"",{fetch(20,x)})',f_cc); wf(ws,f"Q{xr}",f'=IF({g0},"",{fetch(21,x)})',f_cc)
            er=f'{K}$AG{x}'
            def eqv(sfx,lab=None): return f'IFERROR(INDEX({q(SH_EQ)}$A$5:${LE}${4+nEQ},{er},MATCH({st}&"{sfx}",{hdrE},0)),"")'
            wf(ws,f"R{xr}",f'=IF(OR({g0},{er}=""),"",{eqv(" éq.")})',f_cc)
            wf(ws,f"T{xr}",f'=IF(OR({g0},{er}=""),"",{eqv(" conc.")})',f_cc)
            # moyennes de l'adversaire avant le match (saison + compétition du match)
            def avg(sfx):
                return (f'IFERROR(ROUND(AVERAGEIFS(INDEX({q(SH_EQ)}$A$5:${LE}${4+nEQ},0,MATCH({st}&"{sfx}",{hdrE},0)),{rE("F")},{K}AD{x},{rE("C")},{K}AA{x},{rE("D")},{K}AB{x},{rE("E")},"<"&{K}Z{x}),1),"")')
            wf(ws,f"S{xr}",f'=IF(OR({g0},{er}=""),"",{avg(" éq.")})',f_cn1); wf(ws,f"U{xr}",f'=IF(OR({g0},{er}=""),"",{avg(" conc.")})',f_cn1)
            wf(ws,f"V{xr}",f'=IF(OR({g0},{er}=""),"",IFERROR(IF(INDEX({q(SH_EQ)}$A$5:${LE}${4+nEQ},{er},MATCH("Rang déf. "&{st},{hdrE},0))="","Non disponible (< 5 matchs)",INDEX({q(SH_EQ)}$A$5:${LE}${4+nEQ},{er},MATCH("Rang déf. "&{st},{hdrE},0))),"Non disponible pour cette stat."))',f_cc)
        ws.conditional_format(HR+1,8,HR+DJ,8,{"type":"cell","criteria":"==","value":'"✔"',"format":wb.add_format({"font_color":"#1B5E20","bg_color":"#C8E6C9","bold":True})})
        ws.conditional_format(HR+1,8,HR+DJ,8,{"type":"cell","criteria":"==","value":'"✘"',"format":wb.add_format({"font_color":"#7F0000","bg_color":"#FFCDD2","bold":True})})
        if legend: ws.freeze_panes(4,0)
        # légende (ligne 147+)
        LG0=146
        if not legend: LG0=-1
        if legend: ws.write(LG0,1,"LÉGENDE DES ABRÉVIATIONS",f_sec); ws.write_blank(LG0,2,None,f_sec)
        leg=[("PTS","Points marqués"),("REB","Rebonds totaux"),("ORB","Rebonds offensifs"),("DRB","Rebonds défensifs"),("AST","Passes décisives"),("STL","Interceptions"),("BLK","Contres"),("TOV","Pertes de balle"),("PF","Fautes personnelles"),("MIN","Minutes jouées"),("FGM / FGA","Paniers réussis / tirs tentés"),("3PM / 3PA","Tirs à trois points réussis / tentés"),("FTM / FTA","Lancers francs réussis / tentés"),("PR","Points + rebonds"),("PA","Points + passes décisives"),("RA","Rebonds + passes décisives"),("PRA","Points + rebonds + passes décisives"),("éq. / conc.","Statistique de l'équipe / concédée à l'adversaire"),("n.d.","Non disponible")]
        for i,(a,b) in enumerate(leg):
            if legend: ws.write(LG0+1+i,1,a,f_lbl); ws.write(LG0+1+i,2,b,f_c)
        # graphique principal
        ch=wb.add_chart({"type":"column"})
        cats=f"={K}$AM${R0}:$AM${R0+NG-1}"
        ch.add_series({"name":"Seuil atteint","categories":cats,"values":f"={K}$AN${R0}:$AN${R0+NG-1}","fill":{"color":"#2E9E5B"},"gap":40,"overlap":100,"data_labels":{"value":True,"num_format":"0;;;","font":{"size":8}}})
        ch.add_series({"name":"Seuil non atteint","categories":cats,"values":f"={K}$AO${R0}:$AO${R0+NG-1}","fill":{"color":"#D64545"},"data_labels":{"value":True,"num_format":"0;;;","font":{"size":8}}})
        ln=wb.add_chart({"type":"line"}); ln.add_series({"name":"Seuil","categories":cats,"values":f"={K}$AP${R0}:$AP${R0+NG-1}","line":{"color":NAVY,"width":2.25,"dash_type":"dash"}})
        ch.combine(ln); ch.set_title({"name":"Statistique match par match (pointillés = seuil)","name_font":{"size":11}}); ch.set_legend({"position":"bottom"})
        ch.set_x_axis({"num_font":{"rotation":-45,"size":8}}); ch.set_y_axis({"major_gridlines":{"visible":True,"line":{"color":"#DDDDDD"}}}); ch.set_size({"width":980,"height":420})
        wf(ws,"T4",f'={K}AK1',F(bold=True,font_size=11,font_color=NAVY))
        ws.insert_chart("T5",ch,{"x_offset":10,"y_offset":5})

        # ---------- coéquipiers absents : impact sur le joueur ----------
        KQ=q(SHK); fa2=f"{q(SH_A)}$A$5:${LASTC}${4+nA}"; fh2=f"{q(SH_H)}$A$5:${LASTC}${4+nH}"
        wsK.write_row(R0-2,50,["id match","équipe","abs.1","abs.2","abs.3","(libre)","groupe","MIN","PTS","REB","AST","PR","PA","RA","PRA"],f_h)
        wsK.write(0,66,"Joueurs de l'équipe (liste des absents)",f_b); wsK.write(R0-2,67,"Liste",f_h)
        for i in range(3): wsK.write(1+i,66,f"ID absent {i+1}"); wf(wsK,f"BQ{2+i}",f'=IF(OR({C}$J${27+i}="Aucun",{C}$J${27+i}=""),0,IFERROR(INDEX({q(SH_L)}$C$2:$C$2000,MATCH({C}$J${27+i},{q(SH_L)}$B$2:$B$2000,0)),0))')
        wsK.write(4,66,"Nb absents sélectionnés"); wf(wsK,"BQ5",'=COUNTIF(BQ2:BQ4,">0")')
        wsK.write(5,66,"Noms des absents"); wf(wsK,"BQ6",f'=IF(BQ2>0,{C}$J$27,"")&IF(BQ3>0,IF(BQ2>0," + ","")&{C}$J$28,"")&IF(BQ4>0,IF(BQ2+BQ3>0," + ","")&{C}$J$29,"")')
        wf(wsK,f"BP{R0}",'="Aucun"')
        for i in range(1,41):
            wf(wsK,f"BP{R0+i}",f'=IFERROR(IF({i}<=COUNTIF({q(SH_L)}$A$2:$A$2000,{C}$C$5),INDEX({q(SH_L)}$B$2:$B$2000,MATCH({C}$C$5,{q(SH_L)}$A$2:$A$2000,0)+{i}-1),""),"")')
        for k in range(1,KMAX+1):
            x=R0+k-1
            pk2=lambda c:f'=IF(B{x}="","",IF(D{x}=1,INDEX({fa2},C{x},{c}),INDEX({fh2},C{x},{c})))'
            wf(wsK,f"AY{x}",pk2(2)); wf(wsK,f"AZ{x}",pk2(7))
            for j,col in enumerate(("BA","BB","BC")):
                idc=f"$BQ${2+j}"
                wf(wsK,f"{col}{x}",f'=IF(OR(B{x}="",{idc}=0),"-",IF(COUNTIFS({rngA("B")},AY{x},{rngA("E")},{idc})+COUNTIFS({rngH("B")},AY{x},{rngH("E")},{idc})>0,"P",IF(COUNTIFS({rngA("C")},F{x},{rngA("E")},{idc},{rngA("G")},AZ{x})+COUNTIFS({rngH("C")},F{x},{rngH("E")},{idc},{rngH("G")},AZ{x})>0,"A","n.a.")))')
            wf(wsK,f"BE{x}",f'=IF(OR(B{x}="",$BQ$5=0),"",IF(COUNTIF(BA{x}:BC{x},"A")=$BQ$5,"ABS",IF(COUNTIF(BA{x}:BC{x},"P")=$BQ$5,"PRES","")))')
            for col,c in(("BF",13),("BG",14),("BH",15),("BI",18),("BJ",29),("BK",30),("BL",31),("BM",32)): wf(wsK,f"{col}{x}",pk2(c))
        KXs=lambda c:f"{KQ}${c}${R0}:${c}${R1}"
        ws.merge_range(25,7,25,11,"COÉQUIPIERS ABSENTS — comment le joueur joue quand ils sont absents",f_sec)
        for i in range(3):
            ws.merge_range(26+i,7,26+i,8,f"Coéquipier absent {i+1}",f_lbl); ws.merge_range(26+i,9,26+i,11,"Aucun",f_in)
            ws.data_validation(26+i,9,26+i,9,{"validate":"list","source":f"={KQ}$BP${R0}:$BP${R0+40}"})
        wf(ws,"H30",f'=IF({KQ}$BQ$5=0,"Choisissez un ou plusieurs coéquipiers absents (J27 à J29).",IF(OR(N(P27)<5,N(Q27)<5),"Échantillon insuffisant (moins de 5 matchs dans un groupe) : aucune conclusion fiable.","Écart indicatif entre deux groupes de matchs : association historique, pas causalité."))',F(bold=True,font_color="#8A4B00",text_wrap=True,valign="top"))
        ws.merge_range(29,7,31,11,"",F(bold=True,font_color="#8A4B00",text_wrap=True,valign="top"))
        wf(ws,"H30",f'=IF({KQ}$BQ$5=0,"Choisissez un ou plusieurs coéquipiers absents (J27 à J29).",IF(OR(N(P27)<5,N(Q27)<5),"Échantillon insuffisant (moins de 5 matchs dans un groupe) : aucune conclusion fiable.","Écart indicatif entre deux groupes de matchs : association historique, pas causalité."))',F(bold=True,font_color="#8A4B00",text_wrap=True,valign="top"))
        _ab=q(SHN["AB"]); _tj=lambda st:f'_xlfn.TEXTJOIN(", ",TRUE,IF(({_ab}$B$5:$B$504=$C$5)*({_ab}$F$5:$F$504="{st}"),{_ab}$C$5:$C$504,""))'
        _fab=F(font_color="#1B3A6B",text_wrap=True,valign="top",bg_color="#EAF1FB",border=1,border_color=LG,font_size=9)
        ws.merge_range(32,7,33,11,"",_fab); ws.set_row(32,26); ws.set_row(33,26)
        ws.write_array_formula(32,7,32,7,'{=IF(COUNTIF('+_ab+'$B$5:$B$504,$C$5)=0,"Absences officielles (onglet ABSENCES) : aucun joueur listé pour cette équipe (match non couvert ou rapport non publié).","Absences officielles — OUT : "&'+_tj("Absent (Out)")+'&"  |  DOUBTFUL : "&'+_tj("Très incertain (Doubtful)")+'&"  |  QUESTIONABLE : "&'+_tj("Incertain (Questionable)")+'&"  |  PROBABLE : "&'+_tj("Probable")+')}',_fab)
        ws.merge_range(34,7,36,11,"« Absent » = aucune minute enregistrée alors que le coéquipier appartient à l'équipe cette saison (absence, inactivité ou DNP non distingués). Échantillon = filtres du calculateur (saison, compétition, lieu, adversaire), période ignorée. Seuls les matchs où le joueur a joué sont comptés.",F(italic=True,font_color="#666666",text_wrap=True,valign="top",font_size=9))
        # --- statut officiel des coéquipiers absents choisis (rapport NBA + ESPN) + légende
        _C=_ab+"$C$5:$C$504"; _F=_ab+"$F$5:$F$504"
        ws.write(25,12,"Statut officiel",f_h)
        _cc=lambda col:F(border=1,border_color=LG,align="center",valign="vcenter",bold=True,font_size=9)
        for i in range(3):
            x=27+i
            wf(ws,f"M{x}",f'=IF(OR(J{x}="Aucun",J{x}=""),"",IF(COUNTIFS({_C},J{x},{_F},"Absent (Out)")>0,"Out",IF(COUNTIFS({_C},J{x},{_F},"Très incertain (Doubtful)")>0,"Très incertain",IF(COUNTIFS({_C},J{x},{_F},"Incertain (Questionable)")>0,"Incertain",IF(COUNTIFS({_C},J{x},{_F},"Probable")>0,"Probable","")))))',_cc(0))
        for txt,col in(("Out","#F4B6B6"),("Très incertain","#F8CBAD"),("Incertain","#FFE699"),("Probable","#C6E0B4")):
            ws.conditional_format("M27:M29",{"type":"cell","criteria":"==","value":f'"{txt}"',"format":wb.add_format({"bg_color":col})})
        ws.write(29,12,"Légende",f_lbl)
        for k,(txt,col) in enumerate((("Out : absent confirmé","#F4B6B6"),("Très incertain (Doubtful)","#F8CBAD"),("Incertain (Questionable)","#FFE699"),("Probable : devrait jouer","#C6E0B4"))):
            ws.write(30+k,12,txt,F(bg_color=col,border=1,border_color=LG,font_size=8,text_wrap=True,valign="vcenter")); 
        ws.write(34,12,"Vide = pas dans le rapport (présent ou match non couvert)",F(italic=True,font_size=8,text_wrap=True,valign="top",font_color="#666666"))
        ws.set_column(12,12,15)
        ws.merge_range(25,13,25,14,"Indicateur",f_h); ws.write(25,15,"Absents",f_h); ws.write(25,16,"Présents",f_h); ws.write(25,17,"Écart",f_h)
        simr=[("Matchs",None),("Stat. choisie : moy.","J"),("% seuil atteint","S"),("MIN","BF"),("PTS","BG"),("REB","BH"),("AST","BI"),("PR","BJ"),("PA","BK"),("RA","BL"),("PRA","BM")]
        for i,(lab,c) in enumerate(simr):
            x=27+i; ws.merge_range(26+i,13,26+i,14,lab,f_lbl)
            for col,g in(("P","ABS"),("Q","PRES")):
                if c is None: wf(ws,f"{col}{x}",f'=IF({KQ}$BQ$5=0,"",COUNTIFS({KXs("BE")},"{g}",{KXs("BN")},1))',f_cc)
                elif c=="S": wf(ws,f"{col}{x}",f'=IF(N({col}$27)=0,"",COUNTIFS({KXs("BE")},"{g}",{KXs("BN")},1,{KXs("J")},">="&{C}$C$8)/{col}$27)',f_p)
                else: wf(ws,f"{col}{x}",f'=IFERROR(ROUND(AVERAGEIFS({KXs(c)},{KXs("BE")},"{g}",{KXs("BN")},1),1),"")',f_cn1)
            if c is None: ws.write_blank(26+i,17,None,f_c)
            elif c=="S": wf(ws,f"R{x}",f'=IF(OR(P{x}="",Q{x}=""),"",P{x}-Q{x})',F(border=1,border_color=LG,align="center",num_format="+0%;-0%;0%"))
            else: wf(ws,f"R{x}",f'=IF(OR(P{x}="",Q{x}=""),"",P{x}-Q{x})',F(border=1,border_color=LG,align="center",num_format="+0.0;-0.0;0.0"))
        ws.set_column(15,17,11)
        return dict(R0=R0,DJ=DJ,HR=HR,KMAX=KMAX)
    CALCINFO=make_calc(wsC,wsK,SH_C,SH_K,100,True,"CALCULATEUR DE FRÉQUENCES STATISTIQUES",inputs)
    # ===================== MATCHS DE LA NUIT =====================
    n=wsN; n.hide_gridlines(2); n.set_row(1,30); n.write(1,1,"MATCHS DE LA NUIT NBA",f_t)
    for c in range(2,19): n.write_blank(1,c,None,f_t)
    n.set_column(0,0,2); n.set_column(1,1,17); n.set_column(2,2,24); n.set_column(3,4,10); n.set_column(5,6,13); n.set_column(7,7,24); n.set_column(8,9,10); n.set_column(10,11,13); n.set_column(12,12,22); n.set_column(13,13,34); n.set_column(14,14,26); n.set_column(18,18,56)
    n.write(3,1,"Date NBA (date US/ET)",f_lbl)
    wf(n,"C4",f'=IFERROR(_xlfn.MINIFS({rM("C")},{rM("C")},">="&TODAY(),{rM("M")},"À venir"),"")',F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,num_format="dd/mm/yyyy"))
    n.write(3,3,"← calculée automatiquement (prochaine date avec des matchs à venir). Vous pouvez la remplacer en tapant une autre date.",f_sub)
    n.write(4,1,"Dernières données de matchs",f_lbl); wf(n,"C5",f'=MAX({rH("A")})' if False else f'=MAX({rngH("A")})',F(num_format="dd/mm/yyyy",border=1,border_color=LG))
    wf(n,"D5",f'=IF(TODAY()-C5>2,"⚠ Données joueurs/équipes arrêtées il y a "&(TODAY()-C5)&" jours : bilans et formes ci-dessous NON à jour (mettre à jour les fichiers sources).","Données à jour")',f_warn)
    n.write(5,1,"Nombre de matchs",f_lbl); wf(n,"C6",f'=COUNTIF({rM("C")},C4)',f_cc)
    hh=["Date et heure (France)","Domicile","V–D","Rang conf.","5 derniers (dom.)","10 derniers (dom.)","Extérieur","V–D","Rang conf.","5 derniers (ext.)","10 derniers (ext.)","Lieu / note","Rythme et total probables","Avantage des moyennes","Absents officiels"]
    n.write_row(7,1,hh[:-1],f_h); n.write(7,18,hh[-1],f_h); n.set_row(7,36)
    Lq=q(SH_L)
    def forme(abbr_cell,k,x):
        blk=f'$P$2'
        key=f'{Lq}$P$2&"|Saison régulière|"&{abbr_cell}'
        s=f'IFERROR(MATCH({key},{rE("B")},0),0)'; cnt=f'COUNTIF({rE("B")},{key})'
        parts=[f'IF({cnt}>={i},INDEX({rE("I")},{s}+{cnt}-{i}),"")' for i in range(1,k+1)]
        return "="+"&".join(parts)
    for i in range(1,17):
        r=8+i; x=r+1
        rowm=f'$P{x}'
        n.write_formula(f"P{x}",f'=IF({i}<=$C$6,MATCH($C$4,{rM("C")},0)+{i}-1,"")',F(font_color="#999999")) if False else wf(n,f"P{x}",f'=IF({i}<=$C$6,MATCH($C$4,{rM("C")},0)+{i}-1,"")',F(font_color="#BBBBBB"))
        wf(n,f"B{x}",f'=IF(P{x}="","",INDEX({rM("E")},P{x}))',F(num_format="ddd dd/mm hh:mm",border=1,border_color=LG,align="center"))
        wf(n,f"Q{x}",f'=IF(P{x}="","",INDEX({rM("H")},P{x}))',F(font_color="#BBBBBB")); wf(n,f"R{x}",f'=IF(P{x}="","",INDEX({rM("I")},P{x}))',F(font_color="#BBBBBB"))
        wf(n,f"C{x}",f'=IF(Q{x}="","",INDEX({Lq}$H$2:$H$31,MATCH(Q{x},{Lq}$G$2:$G$31,0)))',f_c); wf(n,f"H{x}",f'=IF(R{x}="","",INDEX({Lq}$H$2:$H$31,MATCH(R{x},{Lq}$G$2:$G$31,0)))',f_c)
        for abc,ctab,cols in((f"Q{x}","C",(4,5,6,7)),(f"R{x}","H",(9,10,11,12))):
            pass
        def rec(ab): return f'=IF({ab}="","",INDEX({Lq}$K$2:$K$31,MATCH({ab},{Lq}$G$2:$G$31,0))&"–"&INDEX({Lq}$L$2:$L$31,MATCH({ab},{Lq}$G$2:$G$31,0)))'
        def rnk(ab): return f'=IF({ab}="","",INDEX({Lq}$N$2:$N$31,MATCH({ab},{Lq}$G$2:$G$31,0))&"e "&LEFT(INDEX({Lq}$I$2:$I$31,MATCH({ab},{Lq}$G$2:$G$31,0)),1))'
        def frm(ab,k):
            key=f'{Lq}$P$2&"|Saison régulière|"&{ab}'
            s=f'MATCH({key},{rE("B")},0)'; cnt=f'COUNTIF({rE("B")},{key})'
            parts=[f'IF({cnt}>={t},INDEX({rE("I")},{s}+{cnt}-{t}),"")' for t in range(1,k+1)]
            return f'=IF({ab}="","",IFERROR('+"&".join(parts)+',""))'
        wf(n,f"D{x}",rec(f"Q{x}"),f_cc); wf(n,f"E{x}",rnk(f"Q{x}"),f_cc); wf(n,f"F{x}",frm(f"Q{x}",5),f_cc); wf(n,f"G{x}",frm(f"Q{x}",10),f_cc)
        wf(n,f"I{x}",rec(f"R{x}"),f_cc); wf(n,f"J{x}",rnk(f"R{x}"),f_cc); wf(n,f"K{x}",frm(f"R{x}",5),f_cc); wf(n,f"L{x}",frm(f"R{x}",10),f_cc)
        wf(n,f"M{x}",f'=IF(P{x}="","",TRIM(IF(INDEX({rM("J")},P{x})="Oui","Terrain neutre. ","")&INDEX({rM("O")},P{x})&IF(INDEX({rM("N")},P{x})<>""," Coupe NBA : "&INDEX({rM("N")},P{x}),"")))',f_cc)
        RGn=q(SHRG); PCc,PTc,PTCc2=RGC("PACE","v"),RGC("PTS","v"),RGC("PTSC","v"); sdc=CN(4+4*len(RGS))
        ixr=lambda c,m:f'INDEX({RGn}${c}$5:${c}$34,{m})'; lgr=lambda c:f'{RGn}${c}$36'
        wf(n,f"T{x}",f'=IF(Q{x}="",0,IFERROR(MATCH(Q{x},{RGn}$A$5:$A$34,0),0))'); wf(n,f"U{x}",f'=IF(R{x}="",0,IFERROR(MATCH(R{x},{RGn}$A$5:$A$34,0),0))')
        wf(n,f"V{x}",f'=IF(OR(T{x}=0,U{x}=0),"",{ixr(PCc,"T"+str(x))}+{ixr(PCc,"U"+str(x))}-{lgr(PCc)})')
        wf(n,f"W{x}",f'=IF(OR(T{x}=0,U{x}=0),"",{ixr(PTc,"T"+str(x))}+{ixr(PTCc2,"U"+str(x))}-{lgr(PTc)})')
        wf(n,f"X{x}",f'=IF(OR(T{x}=0,U{x}=0),"",{ixr(PTc,"U"+str(x))}+{ixr(PTCc2,"T"+str(x))}-{lgr(PTc)})')
        wf(n,f"Y{x}",f'=IF(OR(W{x}="",X{x}=""),"",W{x}+X{x})'); wf(n,f"Z{x}",f'=IFERROR(SQRT({ixr(sdc,"T"+str(x))}^2+{ixr(sdc,"U"+str(x))}^2),"")')
        wf(n,f"N{x}",f'=IF(OR(V{x}="",Y{x}=""),"",TEXT(V{x},"0.0")&" poss. · total ≈ "&TEXT(Y{x},"0")&IF(Z{x}="",""," ("&TEXT(Y{x}-Z{x},"0")&" à "&TEXT(Y{x}+Z{x},"0")&")"))',f_cc)
        wf(n,f"O{x}",f'=IF(OR(W{x}="",X{x}=""),"",IF(ABS(W{x}-X{x})<2,"Équilibré (écart < 2 pts)",IF(W{x}>X{x},Q{x},R{x})&" (+"&TEXT(ABS(W{x}-X{x}),"0.0")&" pt)"))',f_cc)
        CPn=q("CALCUL PARIS")
        for cc_,stt in(("AA",f'({CPn}$C$400:$C$899="Absent (Out)")'),("AB",f'(({CPn}$C$400:$C$899="Très incertain (Doubtful)")+({CPn}$C$400:$C$899="Incertain (Questionable)"))')):
            n.write_array_formula(f"{cc_}{x}:{cc_}{x}",'{=IF(P'+str(x)+'="","",IFERROR(_xlfn.TEXTJOIN(", ",TRUE,IF((('+CPn+'$A$400:$A$899=C'+str(x)+')+('+CPn+'$A$400:$A$899=H'+str(x)+')>0)*'+stt+','+CPn+'$B$400:$B$899&" ("&'+CPn+'$M$400:$M$899&")","")),""))}')
        wf(n,f"S{x}",f'=IF(P{x}="","",IF(AND(AA{x}="",AB{x}=""),"Aucun absent déclaré dans le rapport",IF(AA{x}="","","Out : "&AA{x})&IF(AND(AA{x}<>"",AB{x}<>"")," | ","")&IF(AB{x}="","","Incertains : "&AB{x})))',F(border=1,border_color=LG,text_wrap=True,valign="vcenter",font_size=9))
        n.set_row(r,32)
    n.set_column(15,17,3,None,{"hidden":True})
    n.write(26,1,"Formes : V = victoire, D = défaite, du plus récent au plus ancien, saison régulière 2026-27. Rang de conférence approximatif (% de victoires, sans départages officiels). Rythme, total et avantage : moyennes croisées corrigées de la moyenne de la ligue (estimations). Absents : rapport officiel NBA. Heures : conversion ET → heure de Paris.",f_sub)
    n.freeze_panes(8,0)
    # ===================== GUIDE / CONTRÔLE =====================
    G=wsG; G.hide_gridlines(2); G.set_column(0,0,2); G.set_column(1,1,34); G.set_column(2,2,110); G.set_row(1,30); G.write(1,1,"NBA ANALYTICS 2026-2027 — GUIDE D'UTILISATION ET ÉTAT D'AVANCEMENT",f_t); G.write_blank(1,2,None,f_t)
    rows=[("COMMENT UTILISER LE CALCULATEUR",None),
     ("1. Choisir l'équipe puis le joueur","Cases jaunes de l'onglet CALCULATEUR. La liste des joueurs dépend de l'équipe (dernière équipe connue)."),
     ("2. Choisir statistique et seuil","Le seuil est un entier : « au moins N ». Seuils proposés selon la statistique (PTS 10-35, REB/AST 1-15, 3PM 1-10, PR/PA/RA/PRA 10-40…). Un autre entier peut être saisi (avertissement)."),
     ("3. Saison, compétition, période, lieu, adversaire","Les filtres se combinent. « 10 derniers matchs » = les 10 plus récents de l'échantillon déjà filtré. Par défaut : saison 2026-27, saison régulière."),
     ("4. Lire les résultats","Réussites / échantillon / %, couleurs : ≥95 % vert foncé, 85-95 vert, 70-85 vert clair, 50-70 jaune, <50 rouge. La colonne « Stat. sur les 10 derniers matchs » donne les valeurs brutes, du plus récent au plus ancien."),
     ("5. Contexte du match","Le tableau détaillé affiche, pour chaque match, la moyenne du joueur AVANT le match et les statistiques de l'adversaire (pris / concédé, moyenne avant match, classement défensif avant match). Aucune donnée future n'est utilisée."),
     ("",None),("RÈGLES DE FIABILITÉ",None),
     ("Fréquence ≠ probabilité","Un taux historique décrit le passé ; il ne garantit pas le prochain match."),
     ("Aucune donnée inventée","Absences, cotes, logos : « Non disponible » tant qu'aucune source fiable n'est branchée."),
     ("Identifiants","Les joueurs sont identifiés par leur ID NBA, pas par leur nom. Aucun homonyme détecté."),
     ("Lieu domicile / extérieur","Officiel pour la saison régulière. Non disponible pour les playoffs ; « À vérifier » pour 125 lignes où deux sources divergent (exclues des filtres domicile/extérieur)."),
     ("Playoffs / play-in","Les fichiers ne contiennent aucune donnée de play-in. Les playoffs sont déduits des dates postérieures à la saison régulière (84 matchs en 2024-25, 85 en 2025-26)."),
     ("Statistiques d'équipe playoffs","Agrégées depuis les logs joueurs (dérivé). Contrôle sur la saison régulière : 99,8 % identiques aux résultats officiels."),
     ("Logs 2023-24","Saison 2023-24 retirée du classeur (allègement) : il reste 2024-25, 2025-26 et la saison en cours."),
     ("",None),("ÉTAT D'AVANCEMENT (V1)",None),
     ("ONGLETS VISIBLES","TABLEAU DE BORD (soirée NBA, vainqueurs estimés, top 15 paris d'équipe, classements) ; CALCULATEUR (fréquences, attendu du prochain match, tous les seuils) ; ANALYSE DU MATCH ; COTES ET SEUILS ; TENDANCES DE LA NUIT ; TENDANCES PARIS ; STATISTIQUES ÉQUIPES (classement au choix) ; ABSENCES ; COTES À M'ENVOYER. Onglets masqués (clic droit > Afficher) : MATCHS DE LA NUIT, STATISTIQUES JOUEURS, GUIDE, RÉFÉRENTIEL MATCHS, HISTORIQUE, ARCHIVES, CONTRÔLE SOURCES, BD ÉQUIPES et les onglets de calcul."),
     ("ANALYSE DU MATCH","Choisir un match de la nuit, une statistique, un seuil, une équipe et un joueur. En haut à droite : lecture automatique du match (forme, points attendus, rapport de force, rythme, absences, points forts/faibles, chocs). Au milieu : top 8 de chaque équipe en miroir (rang 1 face à rang 1), top 10 des paris du match (cote minimale et échantillon au choix, statistiques Oui/Non) et tous les seuils du joueur avec un graphique. En bas : confrontation des équipes (rang et valeur sur 10 derniers matchs et sur la saison) avec graphique de classement."),
     ("COTES ET SEUILS","Réglages communs (marge, cote minimale, échantillon) en haut à gauche ; seuils « joueur majeur » en haut à droite ; à gauche les combinés (A : je compose mon combiné ; B : le classeur cherche un combiné pour une cote totale) ; à droite le top 15 des paris les plus réguliers de toute la soirée (un pari par joueur). Les cotes sont des ESTIMATIONS."),
     ("TENDANCES DE LA NUIT / TENDANCES PARIS","Deux périodes comparables au choix (Période 1 et Période 2) : un joueur n'est retenu que si sa fréquence atteint la « fréquence minimum » (choisie par dizaine) sur les DEUX périodes. Classement sur la moyenne des deux périodes, top 40 affiché (bouton « + » à gauche pour afficher les 60 suivants). NUIT : lieu du soir (DOM/EXT) et fréquence à ce lieu. PARIS : filtres sur 1 ou 2 équipes (ou « Toutes » = les 30), % domicile / extérieur et face à l'adversaire. Cote estimée = estimation sur la fréquence moyenne, jamais une cote bookmaker."),
     ("ABSENCES OFFICIELLES","L'onglet ABSENCES est pré-rempli à chaque actualisation avec le rapport officiel de blessures de la NBA (statuts Out / Doubtful / Questionable / Probable / Available, raison, match concerné). Vos propres lignes saisies en dessous sont conservées d'une actualisation à l'autre. Le rapport ne couvre que les matchs du jour et du lendemain ; un joueur « Questionable » n'est pas un absent confirmé."),
     ("COTES RÉELLES","Aucune cote de bookmaker n'est récupérée automatiquement : toutes les cotes du classeur sont des estimations calées sur des cotes Winamax réelles transmises en captures (onglet COTES À M'ENVOYER)."),
     ("EXTERNE / NON RÉALISÉ","Cotes automatiques, logos : sources externes non testables dans mon environnement (pas d'accès Internet). Le bouton ACTUALISER (lien vers ACTUALISER.bat) et les scripts Python n'ont pas pu être testés dans Excel/Windows lors de la construction. Données de matchs arrêtées au "+_DMAX+"."),
     ("MISE À JOUR DES DONNÉES","Cliquer sur le bouton ACTUALISER du TABLEAU DE BORD (ou double-cliquer ACTUALISER.bat) : le script télécharge les matchs joués et le rapport officiel de blessures, régénère le classeur complet sous un nouveau nom daté et l'ouvre. Voir LISEZ-MOI.md."),
     ("FILTRE « COÉQUIPIERS ABSENTS »","Dans CALCULATEUR (cellules J27 à J29), choisir 1 à 3 absents filtre les résultats, comparaisons, graphique et détail : seuls les matchs où ces joueurs sont absents sont conservés (le joueur analysé ayant joué). « Absent » = aucune minute enregistrée alors que le joueur appartient à l'équipe cette saison ; absence, inactivité et DNP ne sont pas distingués. Moins de 5 matchs : aucune conclusion fiable ; association historique, pas causalité."),
     ("STATISTIQUES NON DISPONIBLES","Points en contre-attaque / raquette / 2e chance par équipe : absents des sources. Pace, eFG%, TS%, REB%, TOV% d'équipe : estimations calculées. ORtg/DRtg : estimations de la source. Fiches « classement défensif » : à partir de 5 matchs joués.")]
    r=3
    for a,b in rows:
        if b is None and a: G.write(r,1,a,f_sec); G.write_blank(r,2,None,f_sec)
        elif a: G.write(r,1,a,F(bold=True,valign="top",text_wrap=True)); G.write(r,2,b,f_wrap); G.set_row(r,30 if len(b)>110 else 18)
        r+=1
    T_=wsT; T_.hide_gridlines(2); T_.set_column(0,0,2); T_.set_column(1,1,44); T_.set_column(2,2,16); T_.set_column(3,3,26); T_.set_column(4,4,70); T_.set_row(1,30); T_.write(1,1,"CONTRÔLE DES SOURCES ET DES DONNÉES",f_t)
    for c in range(2,5): T_.write_blank(1,c,None,f_t)
    T_.write_row(3,1,["Source / fichier","Lignes","Période","Statut et remarques"],f_h)
    src=[("NBA_players_game_log_*.csv (2024-25, 2025-26, 2026-27)",f"{int(D['J'].src.str.contains('CSV').sum()):,}".replace(","," "),"10/2024 → "+_DMAX,"Lu et intégré (référence). Identique au classeur d'origine pour les volumes."),
     ("game_logs_*.parquet (2023-24 → 2026-27)","85 062","10/2023 → 14/11/2026","Lu et intégré. Apporte game_id, domicile, +/-. 189 lignes absentes du CSV ajoutées ; 62 écarts de statistiques (±1) : valeur du CSV conservée."),
     ("*-team-game-results.csv",f"{len(D['TG']):,}".replace(","," ")+" équipe-matchs (RS+PO)","2023-24 → "+_DMAX,"Lu et intégré (saison régulière, domicile/extérieur, scores, statistiques d'équipe)."),
     ("2026-27 NBA Regular Season Schedule (PDF par date)","1 200 matchs","20/10/2026 → 11/04/2027","Lu et intégré. 197/197 matchs déjà joués concordants. Version du 13/08/2026, sous réserve de modifications. À revérifier avec une source à jour."),
     ("2026-27 Schedule By Team (PDF)","—","—","Lu ; sert de recoupement (80 matchs par équipe). Non nécessaire en plus du PDF par date."),
     ("gamelog_2024.parquet (équipes 2023-24)","2 460","2023-24 RS","Lu, NON intégré volontairement : ORtg/DRtg/Pace « officiels » de définition différente des estimations des autres saisons ; les mélanger fausserait la comparaison."),
     ("players_2024_playoffs.parquet","207 joueurs","Playoffs 2023-24","Lu et intégré dans STATISTIQUES JOUEURS (lignes « 2023-24 (playoffs) », totaux et statistiques avancées ; pas de logs match par match)."),
     ("*-player-season-totals.csv / *-team-standings.csv","—","2023-24 → 2026-27","NON exploités en V1 (prévus pour STATISTIQUES JOUEURS, CLASSEMENTS).")]
    for i,rw in enumerate(src): 
        for c,v in enumerate(rw): T_.write(4+i,1+c,v,f_wrap)
        T_.set_row(4+i,32)
    r0=4+len(src)+1; T_.write(r0,1,"Indicateurs calculés dans le classeur",f_sec); [T_.write_blank(r0,c,None,f_sec) for c in (2,3,4)]
    ind=[("Dernier match, ligne HISTORIQUE",f'=MAX({rngH("A")})'),("Lignes HISTORIQUE",f'=COUNTA({rngH("E")})'),("Lignes ARCHIVES",f'=COUNTA({rngA("E")})'),("Matchs référentiel",f'=COUNTA({rM("A")})'),("Matchs à venir",f'=COUNTIF({rM("M")},"À venir")')]
    for i,(l,fm) in enumerate(ind): T_.write(r0+1+i,1,l,f_lbl); wf(T_,f"C{r0+2+i}",fm,f_d if i==0 else f_cc)
    r1=r0+len(ind)+2; T_.write(r1,1,"Écarts de statistiques entre CSV et parquet (valeur du CSV conservée)",f_sec); [T_.write_blank(r1,c,None,f_sec) for c in (2,3,4)]
    ec=D["J"][D["J"].ecart!=""].sort_values("date")
    T_.write_row(r1+1,1,["Joueur","Date","Équipe","Détail"],f_h)
    for i,rr in enumerate(ec.itertuples()):
        T_.write(r1+2+i,1,rr.joueur); T_.write_datetime(r1+2+i,2,rr.date.to_pydatetime(),f_d); T_.write(r1+2+i,3,rr.equipe); T_.write(r1+2+i,4,rr.ecart)
    T_.write(r1+3+len(ec),1,"Actualisation : bouton ACTUALISER (TABLEAU DE BORD) / ACTUALISER.bat. Classeur généré le "+pd.Timestamp.now().strftime("%d/%m/%Y %H:%M")+".",F(bold=True,font_color="#8A4B00"))
    wsC.set_landscape(); wsC.set_paper(9); wsC.fit_to_pages(1,0); wsC.print_area(1,1,60,21)
    wsDB.activate(); wsDB.set_first_sheet()
    PREV=preview
    def fillcell(ws,r,c,v):
        """écrit v dans une cellule déjà mise en forme (garde le format) ; v : Timestamp / nombre / texte"""
        try: fm=ws.table[r][c].format
        except Exception: fm=None
        if v is None or (isinstance(v,float) and v!=v): return
        if isinstance(v,(pd.Timestamp,)) or hasattr(v,"isoformat"): ws.write_datetime(r,c,pd.Timestamp(v).to_pydatetime(),fm)
        elif isinstance(v,bool): ws.write_boolean(r,c,v,fm)
        elif isinstance(v,(int,float)): ws.write_number(r,c,v,fm)
        else: ws.write_string(r,c,str(v),fm)
    ctx=dict(globals()); ctx.update(locals())
    for fn in EXTRA_FILES: exec(open(fn).read(),ctx)
    if PREV:
        for w in wb.worksheets():
            if w.get_name()!=PREV: w.hide()
            else: w.activate(); w.set_first_sheet(); w.set_landscape(); w.fit_to_pages(1,0)
    # ---- saisies de l'utilisateur conservées (paris, cotes, absences manuelles)
    user=user or {}
    for _shn,_c0 in ():
        _w=wb.get_worksheet_by_name(_shn)
        for _rr,_row in (user.get(_shn) or {}).items():
            for _cc,_v in _row.items(): fillcell(_w,int(_rr),int(_cc),_v)
    def navbar(shn,cur):
        w_=wb.get_worksheet_by_name(shn)
        if w_ is None: return
        items=[("◄ Accueil","TABLEAU DE BORD"),("Analyse du match","ANALYSE DU MATCH"),("Cotes et seuils","COTES ET SEUILS"),("Calculateur","CALCULATEUR"),("Tendances de la nuit","TENDANCES DE LA NUIT")]
        items=[i for i in items if i[1]!=cur][:5]
        f_nv=F(font_color="#1B5E7B",underline=1,font_size=9,align="center",bg_color="#EEF3F9",bold=True)
        for k,(lab,sh) in enumerate(items):
            c=1+2*k; w_.merge_range(0,c,0,c+1,"",f_nv); w_.write_url(0,c,"internal:'"+sh.replace("'","''")+"'!A1",f_nv,lab)
        w_.set_row(0,17)
    for _s in("CALCULATEUR","ANALYSE DU MATCH","COTES ET SEUILS","COTES À M'ENVOYER","TENDANCES DE LA NUIT","TENDANCES PARIS","STATISTIQUES ÉQUIPES","ABSENCES"): navbar(_s,_s)
    # ---- ordre final des onglets : usage quotidien d'abord, données et saisons précédentes à la fin
    _top=["TABLEAU DE BORD","CALCULATEUR","ANALYSE DU MATCH","COTES ET SEUILS","TENDANCES DE LA NUIT","TENDANCES PARIS","STATISTIQUES ÉQUIPES","ABSENCES","COTES À M'ENVOYER","MATCHS DE LA NUIT","STATISTIQUES JOUEURS"]
    _teams=[]
    _end=["GUIDE","RÉFÉRENTIEL MATCHS","HISTORIQUE 2026-2027","BD ÉQUIPES","ARCHIVES 2024-2026","CONTRÔLE SOURCES"]
    _want=_top+_teams+_end
    _pos={n:i for i,n in enumerate(_want)}
    _objs=sorted(wb.worksheets_objs,key=lambda w:(_pos.get(w.get_name(),10**6),w.index))
    wb.worksheets_objs=_objs
    for _i,_w in enumerate(_objs): _w.index=_i
    wb.close()
    return dict(nH=nH,nA=nA,nEQ=nEQ,nMM=nMM)
if __name__=="__main__":
    print(build(sys.argv[1]))
