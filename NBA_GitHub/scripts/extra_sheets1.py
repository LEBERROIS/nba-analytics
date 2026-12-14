import unicodedata
U_=str(ARCH)+"/"
def hdr_title(ws,title,c2=14):
    ws.hide_gridlines(2); ws.set_row(1,30); ws.write(1,1,title,f_t)
    for c in range(2,c2+1): ws.write_blank(1,c,None,f_t)
    ws.set_column(0,0,2)
def selector(ws,r,label,default,src,col=2):
    ws.write(r,col-1,label,f_lbl); ws.write_string(r,col,default,f_in); ws.data_validation(r,col,r,col,{"validate":"list","source":src})
nav=[("TABLEAU DE BORD","TABLEAU DE BORD"),("CALCULATEUR",SH_C),("MATCHS DE LA NUIT",SH_N),("CLASSEMENTS","CLASSEMENTS"),("GUIDE",SH_G)]
# ===================== STATISTIQUES ÉQUIPES =====================
ws=wsSE; hdr_title(ws,"STATISTIQUES ÉQUIPES — statistiques de l'équipe et concédées aux adversaires",31)
selector(ws,3,"Saison","2026-27",f"={LQ}$W$2:$W$5"); selector(ws,4,"Compétition","Saison régulière",f"={LQ}$V$2:$V$5")
wf(ws,"F4",'=IF(C4="Toutes les saisons","*",C4)',F(font_color="#999999")); wf(ws,"F5",'=IF(C5="Toutes les compétitions","*",C5)',F(font_color="#999999"))
ws.write(5,1,"Statistiques moyennes par match. « conc. » = concédé aux adversaires. Playoffs : agrégés depuis les logs joueurs. Estimations signalées dans l'en-tête (ORtg/DRtg fournis par la source ; Pace, eFG%, TS%, REB%, TOV% calculés ici).",f_sub)
cols=["Équipe","Abr.","Matchs","V","D","% V","PTS","PTS conc.","REB","REB conc.","ORB","DRB","AST","AST conc.","STL","BLK","TOV","FG%","3P%","FT%","3PM","3PM conc.","eFG% (est.)","TS% (est.)","ORtg (est.)","DRtg (est.)","Net Rating (est.)","Pace (est.)","REB% (est.)","TOV% (est.)","Contre-attaque / raquette / 2e chance"]
ws.write_row(7,1,cols,f_h); ws.set_row(7,44); ws.set_column(1,1,26); ws.set_column(2,2,6); ws.set_column(3,30,11); ws.set_column(31,31,30); ws.freeze_panes(8,2)
XB=70   # lignes de calcul (masquées) ; le tableau affiché en lignes 9 à 38 est le classement
for i,r_ in enumerate(DIM.itertuples()):
    x=XB+i; ws.write(XB-1+i,1,r_.nom,f_c); ws.write(XB-1+i,2,r_.abbr,F(font_color="#999999",border=1,border_color=LG))
    def SS(n): return f'SUMIFS({eqc(n)},{eqc("Équipe")},$C{x},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5)'
    CNT=f'COUNTIFS({eqc("Équipe")},$C{x},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5'
    wf(ws,f"D{x}",f'={CNT})',f_cc); wf(ws,f"E{x}",f'={CNT},{eqc("Résultat")},"V")',f_cc); wf(ws,f"F{x}",f'={CNT},{eqc("Résultat")},"D")',f_cc)
    wf(ws,f"G{x}",f'=IF(D{x}=0,"",E{x}/D{x})',f_pc)
    mp=[("H","PTS éq."),("I","PTS conc."),("J","REB éq."),("K","REB conc."),("L","ORB éq."),("M","DRB éq."),("N","AST éq."),("O","AST conc."),("P","STL éq."),("Q","BLK éq."),("R","TOV éq."),("V","3PM éq."),("W","3PM conc.")]
    for c_,n in mp: wf(ws,f"{c_}{x}",f'=IF($D{x}=0,"",{SS(n)}/$D{x})',f_n1c)
    for c_,a_,b_ in(("S","FGM","FGA"),("T","3PM","3PA"),("U","FTM","FTA")): wf(ws,f"{c_}{x}",f'=IF({SS(b_+" éq.")}=0,"",{SS(a_+" éq.")}/{SS(b_+" éq.")})',f_pc)
    wf(ws,f"X{x}",f'=IF({SS("FGA éq.")}=0,"",({SS("FGM éq.")}+0.5*{SS("3PM éq.")})/{SS("FGA éq.")})',f_pc)
    wf(ws,f"Y{x}",f'=IF({SS("FGA éq.")}=0,"",{SS("PTS éq.")}/(2*({SS("FGA éq.")}+0.44*{SS("FTA éq.")})))',f_pc)
    AVI=lambda n:f'AVERAGEIFS({eqc(n)},{eqc("Équipe")},$C{x},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5)'
    wf(ws,f"Z{x}",f'=IFERROR({AVI("ORtg (estimé)")},"")',f_n1c); wf(ws,f"AA{x}",f'=IFERROR({AVI("DRtg (estimé)")},"")',f_n1c); wf(ws,f"AB{x}",f'=IF(OR(Z{x}="",AA{x}=""),"",Z{x}-AA{x})',f_n1c)
    wf(ws,f"AC{x}",f'=IF($D{x}=0,"",({SS("FGA éq.")}-{SS("ORB éq.")}+{SS("TOV éq.")}+0.44*{SS("FTA éq.")})/$D{x})',f_n1c)
    wf(ws,f"AD{x}",f'=IF({SS("REB éq.")}+{SS("REB conc.")}=0,"",{SS("REB éq.")}/({SS("REB éq.")}+{SS("REB conc.")}))',f_pc)
    wf(ws,f"AE{x}",f'=IF({SS("FGA éq.")}+{SS("TOV éq.")}=0,"",{SS("TOV éq.")}/({SS("FGA éq.")}+0.44*{SS("FTA éq.")}+{SS("TOV éq.")}))',f_pc)
    ws.write(XB-1+i,31,"Non disponible",f_note)

# ---- classement : choix de la statistique, du sens et de la conférence
NUMH="$D$8:$AE$8"
LOWER=["D","PTS conc.","REB conc.","AST conc.","3PM conc.","TOV","DRtg (est.)","TOV% (est.)"]
ws.write(3,7,"Classer par",f_lbl); ws.merge_range(3,8,3,9,"",f_in); ws.write_string(3,8,"% V",f_in); ws.data_validation(3,8,3,8,{"validate":"list","source":"="+NUMH})
ws.write(4,7,"Ordre",f_lbl); ws.merge_range(4,8,4,9,"",f_in); ws.write_string(4,8,"Automatique",f_in); ws.data_validation(4,8,4,8,{"validate":"list","source":["Automatique","Décroissant (plus haut en premier)","Croissant (plus bas en premier)"]})
ws.write(3,10,"Conférence",f_lbl); ws.write_string(3,11,"Toutes",f_in); ws.data_validation(3,11,3,11,{"validate":"list","source":["Toutes","Est","Ouest"]})
ws.write(4,10,"Départage : % V, puis ordre alphabétique. « Automatique » : moins = mieux pour D, concédés, pertes de balle, DRtg.",f_sub)
wf(ws,"AH5",'=MATCH($I$4,$D$8:$AE$8,0)'); 
wf(ws,"AH6",'=IF($I$5="Croissant (plus bas en premier)",-1,IF($I$5="Décroissant (plus haut en premier)",1,IF(OR('+",".join(f'$I$4="{t}"' for t in LOWER)+'),-1,1)))')
ws.write(XB-3,33,"Aides du classement",f_b)
for i,r_ in enumerate(DIM.itertuples()):
    x=XB+i; xr=XB-1+i
    wf(ws,f"AH{x}",f'=IF(AND($L$4<>"Toutes",INDEX({LQ}$I$2:$I$31,MATCH($C{x},{LQ}$G$2:$G$31,0))<>IF($L$4="Est","Est","Ouest")),"",IF(ISNUMBER(INDEX($D{x}:$AE{x},$AH$5)),$AH$6*INDEX($D{x}:$AE{x},$AH$5),""))')
    wf(ws,f"AI{x}",f'=N(G{x})')
    wf(ws,f"AJ{x}",f'=IF(AH{x}="","",1+COUNTIFS($AH${XB}:$AH${XB+29},">"&AH{x})+COUNTIFS($AH${XB}:$AH${XB+29},AH{x},$AI${XB}:$AI${XB+29},">"&AI{x})+COUNTIFS($AH${XB}:$AH${XB+29},AH{x},$AI${XB}:$AI${XB+29},AI{x},$B${XB}:$B${XB+29},"<"&B{x}))')
FMT={"B":f_c,"D":f_cc,"E":f_cc,"F":f_cc,"G":f_pc}
for c_ in ["H","I","J","K","L","M","N","O","P","Q","R","V","W","Z","AA","AB","AC"]: FMT[c_]=f_n1c
for c_ in ["S","T","U","X","Y","AD","AE"]: FMT[c_]=f_pc
ws.set_column(0,0,5); ws.write(7,0,"Rang",f_h)
for k in range(1,31):
    x=8+k; ixm=f'MATCH({k},$AJ${XB}:$AJ${XB+29},0)'
    wf(ws,f"A{x}",f'=IFERROR(IF({ixm}>0,{k},""),"")',f_cc)
    for c_ in ["B","C"]+[CN(i) for i in range(3,31)]:
        cc=c_ if c_ in ("B","C") else c_
        wf(ws,f"{c_}{x}",f'=IFERROR(INDEX(${c_}${XB}:${c_}${XB+29},{ixm}),"")',FMT.get(c_,f_cc) if c_!="C" else F(font_color="#999999",border=1,border_color=LG))
    ws.write(7+k,31,"Non disponible",f_note)
for _r in range(XB-3,XB+30): ws.set_row(_r,None,None,{"hidden":True})
ws.set_column(33,38,8,None,{"hidden":True})
pct_cf(ws,"G9:G38")
for _c in ["H","J","L","M","N","P","Q","S","T","U","V","X","Y","Z","AB","AD"]:
    ws.conditional_format(f"{_c}9:{_c}38",{"type":"3_color_scale","min_color":"#F8696B","mid_color":"#FFEB84","max_color":"#63BE7B"})
for _c in ["I","K","O","R","W","AA","AE"]:      # moins = mieux (concédé, pertes de balle)
    ws.conditional_format(f"{_c}9:{_c}38",{"type":"3_color_scale","min_color":"#63BE7B","mid_color":"#FFEB84","max_color":"#F8696B"})
ws.write(6,1,"Couleurs : vert = meilleur de la ligue, rouge = moins bon (pour les colonnes « conc. », pertes de balle et DRtg, moins = mieux). Pace : sans couleur (ni bon ni mauvais).",f_sub)
# ===================== CLASSEMENTS =====================
ws=wsCL; hdr_title(ws,"CLASSEMENTS — Conférence Est et Conférence Ouest",12)
selector(ws,3,"Saison","2026-27",f"={LQ}$W$2:$W$5"); selector(ws,4,"Compétition","Saison régulière",f"={LQ}$V$2:$V$5")
wf(ws,"F4",'=IF(C4="Toutes les saisons","*",C4)',F(font_color="#999999")); wf(ws,"F5",'=IF(C5="Toutes les compétitions","*",C5)',F(font_color="#999999"))
ws.write(5,1,"Classement par % de victoires, départage approximatif par différence de points (les départages officiels NBA ne sont pas reproduits). Forme : 5 derniers matchs (V/D), uniquement si une saison et une compétition précises sont choisies.",f_sub)
ws.set_column(1,1,7); ws.set_column(2,2,26); ws.set_column(3,11,11); ws.set_column(13,24,9,None,{"hidden":True})
for i,r_ in enumerate(DIM.itertuples()):
    x=9+i; ws.write(8+i,13,r_.abbr); ws.write(8+i,14,r_.nom); ws.write(8+i,15,r_.conf)
    CNT=f'COUNTIFS({eqc("Équipe")},N{x},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5'
    wf(ws,f"Q{x}",f'={CNT})'); wf(ws,f"R{x}",f'={CNT},{eqc("Résultat")},"V")'); wf(ws,f"S{x}",f'=Q{x}-R{x}'); wf(ws,f"T{x}",f'=IF(Q{x}=0,0,R{x}/Q{x})')
    wf(ws,f"U{x}",f'=SUMIFS({eqc("PTS éq.")},{eqc("Équipe")},N{x},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5)-SUMIFS({eqc("PTS conc.")},{eqc("Équipe")},N{x},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5)')
    wf(ws,f"V{x}",f'=T{x}*1000000+U{x}+(100-ROW())/1000'); wf(ws,f"W{x}",f'=COUNTIFS($P$9:$P$38,P{x},$V$9:$V$38,">"&V{x})+1'); wf(ws,f"X{x}",f'=P{x}&"|"&W{x}')
def conf_table(r0,conf,label):
    ws.write(r0-2,1,label,f_sec)
    for c in range(2,12): ws.write_blank(r0-2,c,None,f_sec)
    ws.write_row(r0-1,1,["Rang","Équipe","V","D","% V","PTS moy.","PTS conc. moy.","Diff. moy.","Net Rating (est.)","Pace (est.)","Forme (5 derniers)"],f_h); ws.set_row(r0-1,32)
    for k in range(1,16):
        x=r0+k; ix=f'MATCH("{conf}|{k}",$X$9:$X$38,0)'
        ws.write_number(r0+k-1,1,k,f_cc)
        wf(ws,f"C{x}",f'=INDEX($O$9:$O$38,{ix})',f_c); wf(ws,f"D{x}",f'=INDEX($R$9:$R$38,{ix})',f_cc); wf(ws,f"E{x}",f'=INDEX($S$9:$S$38,{ix})',f_cc); wf(ws,f"F{x}",f'=INDEX($T$9:$T$38,{ix})',f_pc)
        ab_=f'INDEX($N$9:$N$38,{ix})'; G_=f'INDEX($Q$9:$Q$38,{ix})'
        sm=lambda n:f'SUMIFS({eqc(n)},{eqc("Équipe")},{ab_},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5)'
        wf(ws,f"G{x}",f'=IF({G_}=0,"",{sm("PTS éq.")}/{G_})',f_n1c); wf(ws,f"H{x}",f'=IF({G_}=0,"",{sm("PTS conc.")}/{G_})',f_n1c); wf(ws,f"I{x}",f'=IF({G_}=0,"",G{x}-H{x})',f_n1c)
        av=lambda n:f'AVERAGEIFS({eqc(n)},{eqc("Équipe")},{ab_},{eqc("Saison")},$F$4,{eqc("Compétition")},$F$5)'
        wf(ws,f"J{x}",f'=IFERROR({av("ORtg (estimé)")}-{av("DRtg (estimé)")},"")',f_n1c)
        wf(ws,f"K{x}",f'=IF({G_}=0,"",({sm("FGA éq.")}-{sm("ORB éq.")}+{sm("TOV éq.")}+0.44*{sm("FTA éq.")})/{G_})',f_n1c)
        key=f'$C$4&"|"&$C$5&"|"&{ab_}'; s_=f'MATCH({key},{rE("B")},0)'; cn=f'COUNTIF({rE("B")},{key})'
        parts="&".join(f'IF({cn}>={t},INDEX({rE("I")},{s_}+{cn}-{t}),"")' for t in range(1,6))
        wf(ws,f"L{x}",f'=IF(OR($C$4="Toutes les saisons",$C$5="Toutes les compétitions"),"—",IFERROR({parts},""))',f_cc)
    pct_cf(ws,f"F{r0+1}:F{r0+15}")
conf_table(10,"Est","CONFÉRENCE EST"); conf_table(30,"Ouest","CONFÉRENCE OUEST")
# ===================== STATISTIQUES JOUEURS =====================
def norm(s): return unicodedata.normalize("NFKD",str(s)).encode("ascii","ignore").decode().lower().replace(".","").replace("'","").strip()
idmap={norm(n):i for n,i in zip(J.joueur,J.id)}
_p=pd.read_csv(U_+"players_2024_playoffs.csv")
PO=pd.DataFrame(dict(season="2023-24 (playoffs)",player_name=_p.player_name,id=_p.player_id.astype(int),team=_p.team_abbreviation,position="",age=_p.age,games_played=_p.gp,minutes=_p["min"],points=_p.pts,rebounds=_p.reb,assists=_p.ast,steals=_p.stl,blocks=_p.blk,turnovers=_p.tov,field_goals_made=_p.fgm,field_goal_attempts=_p.fga,field_goal_pct=_p.fg_pct,three_point_makes=_p.fg3m,three_point_attempts=_p.fg3a,three_point_pct=_p.fg3_pct,free_throws_made=_p.ftm,free_throw_attempts=_p.fta,free_throw_pct=_p.ft_pct,usage_rate=_p.usg_pct,ts_pct=_p.ts_pct,effective_fg_pct=_p.efg_pct,ast_pct=_p.ast_pct,reb_pct=_p.reb_pct,tov_pct=float("nan"),net_rating=_p.net_rating))
PS=pd.concat([pd.read_csv(U_+f"{s}-player-season-totals.csv") for s in ["2026-27","2025-26","2024-25"]],ignore_index=True)
PS["id"]=[idmap.get(norm(n)) for n in PS.player_name]
pass   # playoffs 2023-24 retirés
nmatch=PS.id.notna().sum(); nPS=len(PS)
ws=wsSJ; hdr_title(ws,"STATISTIQUES JOUEURS — totaux et moyennes de saison, statistiques avancées de la source",40)
ws.write(2,1,f"Source : fichiers *-player-season-totals.csv (saison régulière). Statistiques avancées (USG%, TS%, eFG%, AST%, REB%, TOV%, Net Rating) fournies par la source, non recalculées. Moyennes par match = totaux / matchs (formules). Identifiant NBA retrouvé pour {nmatch}/{nPS} lignes (par nom) ; vide = joueur absent des logs. Lignes « 2023-24 (playoffs) » : fichier players_2024_playoffs.parquet (totaux de playoffs ; TOV% non fourni dans la même échelle, laissé vide).",f_sub)
H0=["Saison","Joueur","ID joueur","Équipe","Poste","Âge","Matchs","MIN (total)","PTS (total)","REB (total)","AST (total)","STL (total)","BLK (total)","TOV (total)","FGM","FGA","FG%","3PM","3PA","3P%","FTM","FTA","FT%","USG%","TS%","eFG%","AST%","REB%","TOV%","Net Rating (source)","MIN / match","PTS / match","REB / match","AST / match","PR / match","PA / match","RA / match","PRA / match","STL / match","BLK / match","TOV / match","3PM / match"]
for c,h in enumerate(H0): ws.write(3,c,h,f_h)
ws.set_row(3,36); ws.freeze_panes(4,2); ws.set_column(0,0,9); ws.set_column(1,1,24); ws.set_column(2,5,8); ws.set_column(6,41,9)
src=["season","player_name","id","team","position","age","games_played","minutes","points","rebounds","assists","steals","blocks","turnovers","field_goals_made","field_goal_attempts","field_goal_pct","three_point_makes","three_point_attempts","three_point_pct","free_throws_made","free_throw_attempts","free_throw_pct","usage_rate","ts_pct","effective_fg_pct","ast_pct","reb_pct","tov_pct","net_rating"]
fm={16:f_pp,19:f_pp,22:f_pp,23:f_pp,24:f_pp,25:f_pp,26:f_pp,27:f_pp,28:f_pp}
vals={c:PS[c].tolist() for c in src}
for i in range(nPS):
    r=4+i; x=r+1
    for c,k in enumerate(src):
        v=vals[k][i]
        if v is None or (isinstance(v,float) and v!=v): continue
        if isinstance(v,str): ws.write_string(r,c,v)
        else: ws.write_number(r,c,float(v) if k not in("id","games_played") else int(v),fm.get(c))
    per=lambda col:f'=IF(OR($G{x}="",$G{x}=0),"",{col}{x}/$G{x})'
    wf(ws,f"AE{x}",per("H"),f_n1); wf(ws,f"AF{x}",per("I"),f_n1); wf(ws,f"AG{x}",per("J"),f_n1); wf(ws,f"AH{x}",per("K"),f_n1)
    wf(ws,f"AI{x}",f'=IF(OR(AF{x}="",AG{x}=""),"",AF{x}+AG{x})',f_n1); wf(ws,f"AJ{x}",f'=IF(OR(AF{x}="",AH{x}=""),"",AF{x}+AH{x})',f_n1)
    wf(ws,f"AK{x}",f'=IF(OR(AG{x}="",AH{x}=""),"",AG{x}+AH{x})',f_n1); wf(ws,f"AL{x}",f'=IF(OR(AF{x}="",AG{x}="",AH{x}=""),"",AF{x}+AG{x}+AH{x})',f_n1)
    wf(ws,f"AM{x}",per("L"),f_n1); wf(ws,f"AN{x}",per("M"),f_n1); wf(ws,f"AO{x}",per("N"),f_n1); wf(ws,f"AP{x}",per("R"),f_n1)
ws.autofilter(3,0,3+nPS,len(H0)-1)
SJ_N=nPS
# ===================== ABSENCES =====================
ws=wsAB; hdr_title(ws,"ABSENCES — rapport officiel NBA (mis à jour à chaque actualisation) + vos saisies",9)
_AB=D["ABS"]; _AM=D["ABSMETA"]
if len(_AB):
    _txt=f"Rapport officiel NBA du {_AM['paris']:%d/%m/%Y à %H:%M} (heure de Paris) : {_AM['n']} lignes. Les lignes « Rapport officiel NBA » sont remplacées à chaque actualisation ; vos lignes saisies en dessous sont conservées. Out = absent confirmé ; Doubtful = très incertain ; Questionable = incertain ; Probable = devrait jouer ; Available = disponible (blessure signalée). Le rapport ne couvre que les matchs du jour/lendemain publiés par les équipes ; « NOT YET SUBMITTED » = pas encore déclaré."
else:
    _txt="Aucun rapport officiel de blessures lu lors de cette actualisation (NBA.com injoignable ou pas de rapport publié) : saisie manuelle uniquement."
ws.merge_range(2,1,2,9,_txt,F(italic=True,font_color="#555555",font_size=9,text_wrap=True,valign="top")); ws.set_row(2,52)
ws.write_row(3,1,["Équipe","Joueur","Date","Match","Statut","Source","Date et heure de vérification","Information","Commentaire"],f_h); ws.set_row(3,32)
ws.set_column(1,1,24); ws.set_column(2,2,26); ws.set_column(3,3,12); ws.set_column(4,4,26); ws.set_column(5,5,14); ws.set_column(6,6,26); ws.set_column(7,7,20); ws.set_column(8,8,16); ws.set_column(9,9,30)
ws.data_validation(4,1,503,1,{"validate":"list","source":f"={LROW('H').replace('$2000','$31')}"}); ws.data_validation(4,2,503,2,{"validate":"list","source":f"={LQ}$B$2:$B${1+nPL}"})
ws.data_validation(4,5,503,5,{"validate":"list","source":["Absent (Out)","Très incertain (Doubtful)","Incertain (Questionable)","Probable","Disponible (Available)"]}); ws.data_validation(4,8,503,8,{"validate":"list","source":["Confirmée","Non confirmée"]})
for r in range(4,504):
    for c in range(1,10): ws.write_blank(r,c,None,F(border=1,border_color=LG,num_format="dd/mm/yyyy" if c==3 else ("dd/mm/yyyy hh:mm" if c==7 else "General")))
_SF={"Out":"Absent (Out)","Doubtful":"Très incertain (Doubtful)","Questionable":"Incertain (Questionable)","Probable":"Probable","Available":"Disponible (Available)"}
_r=4
for _x in _AB.itertuples():
    _v=[_x.equipe_nom,_x.joueur,_x.gd,f"{_x.match} ({_x.heure_ET} ET)",_SF.get(_x.statut,_x.statut),("ESPN (hors rapport officiel)" if str(getattr(_x,"url",""))=="ESPN" else "Rapport officiel NBA"),_AM["paris"],("Non confirmée" if _x.statut!="Out" and str(getattr(_x,"url",""))=="ESPN" else "Confirmée"),(str(_x.raison) if str(_x.raison)!="nan" else "")+("" if _x.retrouve else "  ⚠ nom non retrouvé dans la base (joueur sans match enregistré)")]
    for _c,_val in enumerate(_v): fillcell(ws,_r,1+_c,_val)
    _r+=1
for _row in ((user or {}).get("ABSENCES") or []):
    if _r>=504: break
    for _c,_val in enumerate(_row): fillcell(ws,_r,1+_c,_val)
    _r+=1
ws.write(1,11,"Absences saisies",f_lbl); wf(ws,"M2",'=COUNTA(C5:C504)',f_cc)

# ---- couleurs (statut, joueur majeur = top 7 des minutes de son équipe, alternance de lignes) + petit résumé en graphique
_AF=lambda bg,fc="#000000",b=False:wb.add_format({"bg_color":bg,"font_color":fc,"bold":b})
for _val,_bg,_fc in(("Absent (Out)","#F8CBCB","#8B0000"),("Très incertain (Doubtful)","#FFD9A8","#8A4B00"),("Incertain (Questionable)","#FFF2B3","#7A5C00"),("Probable","#CFEFD2","#1B5E20"),("Disponible (Available)","#E3F4E5","#1B5E20")):
    ws.conditional_format("F5:F504",{"type":"cell","criteria":"==","value":'"'+_val+'"',"format":_AF(_bg,_fc,True)})
ws.conditional_format("C5:C504",{"type":"formula","criteria":f'=AND($C5<>"",IFERROR(INDEX({LQ}$BJ$2:$BJ$2000,MATCH($C5,{LQ}$B$2:$B$2000,0)),99)<=7)',"format":_AF("#DCE8F7","#0B1F3A",True)})
ws.conditional_format("B5:J504",{"type":"formula","criteria":'=AND($C5<>"",MOD(ROW(),2)=0)',"format":wb.add_format({"bg_color":"#F5F7FA"})})
ws.write(10,11,"Joueur en bleu gras = « majeur » (top 7 des minutes de son équipe)",F(italic=True,font_size=8,font_color="#555555"))
ws.write(11,11,"Résumé des statuts",f_sec); ws.write_blank(11,12,None,f_sec)
for _i,(_lab,_val) in enumerate((("Out","Absent (Out)"),("Doubtful","Très incertain (Doubtful)"),("Questionable","Incertain (Questionable)"),("Probable","Probable"))):
    ws.write(12+_i,11,_lab,f_lbl); wf(ws,f"M{13+_i}",f'=COUNTIF($F$5:$F$504,"{_val}")',f_cc)
_chA=wb.add_chart({"type":"column"})
_chA.add_series({"categories":"='ABSENCES'!$L$13:$L$16","values":"='ABSENCES'!$M$13:$M$16","gap":60,"data_labels":{"value":True},"points":[{"fill":{"color":"#E57373"}},{"fill":{"color":"#FFB74D"}},{"fill":{"color":"#FFE082"}},{"fill":{"color":"#81C784"}}]})
_chA.set_title({"name":"Joueurs par statut","name_font":{"size":10}}); _chA.set_legend({"none":True}); _chA.set_y_axis({"visible":False,"major_gridlines":{"visible":False}}); _chA.set_size({"width":300,"height":190})
ws.insert_chart(17,11,_chA)
