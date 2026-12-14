# ---- 30 onglets équipes ----
LQ=q(SH_L)
LROW=lambda col:f"{LQ}${col}$2:${col}$2000"
def eqc(name): return rE(CN(ci[name]))
fA2=f"{q(SH_A)}$A$5:${LASTC}${4+nA}"; fH2=f"{q(SH_H)}$A$5:${LASTC}${4+nH}"
f_n1c=F(border=1,border_color=LG,align="center",num_format="0.0"); f_pc=F(border=1,border_color=LG,align="center",num_format="0.0%")
f_note=F(italic=True,font_color="#666666",border=1,border_color=LG)
def bar(ws,r,text,c1=1,c2=15):
    ws.write(r,c1,text,f_sec)
    for c in range(c1+1,c2+1): ws.write_blank(r,c,None,f_sec)
CALCINFO_T={}
for r_ in DIM.itertuples():
    ab=r_.abbr; nom=r_.nom; ws=TS[ab]; wk=HK[ab]
    hh=H[H.equipe==ab]
    try: dflt=hh.groupby("joueur").MIN.mean().idxmax()
    except Exception: dflt=""
    if not dflt:
        pp=PL[PL.nom==nom]; dflt=pp.joueur.iloc[0] if len(pp) else ""
    other=DIM.nom[0] if DIM.nom[0]!=nom else DIM.nom[1]
    make_calc(ws,wk,nom,"CALC "+ab,40,False,f"{nom.upper()} — ESPACE D'ANALYSE",dict(equipe=nom,joueur=dflt,stat="PTS",seuil=20,saison="2026-27",comp="Saison régulière",periode="10 derniers matchs",lieu="Tous les matchs",adv="Tous les adversaires"),True,f"'{nom}'!$C$235")
    KK=q("CALC "+ab); TQ=q(nom)
    # ===== helpers filtre absences (feuille CALC) =====
    SEAS4=["2025-26","2026-27"]
    wk.write_row(16,70,["k","saison","pos.","début bloc","nb","ligne ÉQ.","date","rés.","PTS","PTS conc.","REB","AST","3PM","ORtg","DRtg","abs.1","abs.2","abs.3","nb absents","retenu","saison sél. (E)","date retenue 2026-27","date retenue (toutes)"],f_h)
    for k in range(1,165):
        x=17+k
        wf(wk,f"BS{x}",f"={k}"); wf(wk,f"BT{x}",f'=CHOOSE(INT((BS{x}-1)/82)+1,"2025-26","2026-27")'); wf(wk,f"BU{x}",f"=MOD(BS{x}-1,82)+1")
        wf(wk,f"BV{x}",f'=IFERROR(MATCH(BT{x}&"|Saison régulière|{ab}",{rE("B")},0),0)'); wf(wk,f"BW{x}",f'=COUNTIF({rE("B")},BT{x}&"|Saison régulière|{ab}")')
        wf(wk,f"BX{x}",f'=IF(AND(BV{x}>0,BU{x}<=BW{x}),BV{x}+BU{x}-1,"")')
        for col,n_ in(("BY","Date"),("BZ","Résultat"),("CA","PTS éq."),("CB","PTS conc."),("CC","REB éq."),("CD","AST éq."),("CE","3PM éq."),("CF","ORtg (estimé)"),("CG","DRtg (estimé)")):
            wf(wk,f"{col}{x}",f'=IF(BX{x}="","",IF(INDEX({eqc(n_)},BX{x})="","",INDEX({eqc(n_)},BX{x})))')
        for j,col in enumerate(("CH","CI","CJ")):
            idc=f"$BQ${2+j}"
            wf(wk,f"{col}{x}",f'=IF(OR(BX{x}="",{idc}=0),"-",IF(COUNTIFS({rngA("E")},{idc},{rngA("A")},BY{x})+COUNTIFS({rngH("E")},{idc},{rngH("A")},BY{x})>0,"P",IF(COUNTIFS({rngA("C")},BT{x},{rngA("E")},{idc},{rngA("G")},"{ab}")+COUNTIFS({rngH("C")},BT{x},{rngH("E")},{idc},{rngH("G")},"{ab}")>0,"A","n.a.")))')
        wf(wk,f"CK{x}",f'=IF(BX{x}="","",IF(COUNTIF(CH{x}:CJ{x},"n.a.")>0,"",COUNTIF(CH{x}:CJ{x},"A")))')
        wf(wk,f"CL{x}",f'=IF(BX{x}="","",IF($BQ$5=0,1,IF(COUNTIF(CH{x}:CJ{x},"A")=$BQ$5,1,0)))')
        wf(wk,f"CM{x}",f'=IF(BX{x}="","",IF(OR({TQ}$C$287="Toutes les saisons",BT{x}={TQ}$C$287),1,0))')
        wf(wk,f"CN{x}",f'=IF(AND(BX{x}<>"",BT{x}="2026-27",CL{x}=1),BY{x},"")')
        wf(wk,f"CO{x}",f'=IF(AND(BX{x}<>"",CL{x}=1),BY{x},"")')
    # saison choisie en C84 : 82 matchs
    wk.write(1,95,"début saison C84"); wf(wk,"CT2",f'=IFERROR(MATCH({TQ}$C$84&"|Saison régulière|{ab}",{rE("B")},0),0)')
    wk.write(2,95,"nb matchs saison"); wf(wk,"CT3",f'=COUNTIF({rE("B")},{TQ}$C$84&"|Saison régulière|{ab}")')
    wk.write(3,95,"décalage dans bloc 164"); wf(wk,"CT4",f'=(IFERROR(MATCH({TQ}$C$84,{{"2025-26","2026-27"}},0),1)-1)*82')
    STATN=[]
    for s_ in ["PTS","REB","ORB","DRB","AST","STL","BLK","TOV","FGM","FGA","3PM","3PA","FTM","FTA"]: STATN+= [s_+" éq.",s_+" conc."]
    STATN+=["ORtg (estimé)","DRtg (estimé)"]
    from xlsxwriter.utility import xl_col_to_name as _cn
    hc={n_:_cn(100+i) for i,n_ in enumerate(STATN)}   # CW...
    wk.write_row(16,94,["i","ligne ÉQ.","retenu","(libre)","rang retenu"],f_h); wk.write_row(16,100,STATN,f_h)
    for i in range(1,83):
        x=17+i
        wf(wk,f"CQ{x}",f"={i}"); wf(wk,f"CR{x}",f'=IF({i}<=$CT$3,$CT$2+{i}-1,"")')
        wf(wk,f"CS{x}",f'=IF(CR{x}="","",INDEX($CL$18:$CL$181,$CT$4+{i}))')
        wf(wk,f"CU{x}",f'=IF(CS{x}=1,SUM(CS$18:CS{x}),"")')
        for n_,c_ in hc.items(): wf(wk,f"{c_}{x}",f'=IF(CS{x}=1,IF(INDEX({eqc(n_)},CR{x})="","",INDEX({eqc(n_)},CR{x})),"")')
    hr=lambda c:f"{KK}${c}$18:${c}$99"
    DSET=f"{KK}$CN$18:$CN$181"; DALL=f"{KK}$CO$18:$CO$181"
    # ---------- A. statistiques collectives ----------
    bar(ws,82,"STATISTIQUES COLLECTIVES — équipe et statistiques concédées aux adversaires",1,15)
    ws.write(83,1,"Saison (2 dernières seulement)",f_lbl); ws.write_string(83,2,"2026-27",f_in); ws.data_validation(83,2,83,2,{"validate":"list","source":f"={LQ}$W$2:$W$3"})
    ws.write_string(83,3,ab,F(font_color="#999999"))
    ws.write(84,1,"Matchs joués",f_lbl)
    wf(ws,"C85",f'=SUM({hr("CS")})',f_cc)
    wf(ws,"D85",f'=IF({KK}$BQ$5=0,"","Filtre absences actif : uniquement les matchs où sont absents "&{KK}$BQ$6&" ("&C85&" match(s) sur "&{KK}$CT$3&")")',F(bold=True,font_color="#8A4B00"))
    def S(n): return f'SUM({hr(hc[n])})'
    def Av(n): return f'AVERAGE({hr(hc[n])})'
    G="$C$85"
    rows=[]
    for lab,s_ in [("PTS — points","PTS"),("REB — rebonds","REB"),("ORB — rebonds offensifs","ORB"),("DRB — rebonds défensifs","DRB"),("AST — passes décisives","AST"),("STL — interceptions","STL"),("BLK — contres","BLK"),("TOV — pertes de balle","TOV"),("FGM — paniers réussis","FGM"),("FGA — tirs tentés","FGA"),("3PM — tirs à 3 pts réussis","3PM"),("3PA — tirs à 3 pts tentés","3PA"),("FTM — lancers francs réussis","FTM"),("FTA — lancers francs tentés","FTA")]:
        rows.append((lab,f'=IF({G}=0,"",{S(s_+" éq.")}/{G})',f'=IF({G}=0,"",{S(s_+" conc.")}/{G})',f_n1c,"Moyenne par match"))
    def pct(a,b,sfx): return f'=IF(OR({G}=0,{S(b+sfx)}=0),"",{S(a+sfx)}/{S(b+sfx)})'
    rows+= [("FG% — réussite aux tirs",pct("FGM","FGA"," éq."),pct("FGM","FGA"," conc."),f_pc,"Calculé depuis les totaux"),
            ("3P% — réussite à 3 points",pct("3PM","3PA"," éq."),pct("3PM","3PA"," conc."),f_pc,"Calculé depuis les totaux"),
            ("FT% — réussite aux lancers francs",pct("FTM","FTA"," éq."),pct("FTM","FTA"," conc."),f_pc,"Calculé depuis les totaux"),
            ("eFG% — réussite effective",f'=IF(OR({G}=0,{S("FGA éq.")}=0),"",({S("FGM éq.")}+0.5*{S("3PM éq.")})/{S("FGA éq.")})',f'=IF(OR({G}=0,{S("FGA conc.")}=0),"",({S("FGM conc.")}+0.5*{S("3PM conc.")})/{S("FGA conc.")})',f_pc,"ESTIMÉ (calculé)"),
            ("TS% — réussite réelle",f'=IF(OR({G}=0,{S("FGA éq.")}=0),"",{S("PTS éq.")}/(2*({S("FGA éq.")}+0.44*{S("FTA éq.")})))',f'=IF(OR({G}=0,{S("FGA conc.")}=0),"",{S("PTS conc.")}/(2*({S("FGA conc.")}+0.44*{S("FTA conc.")})))',f_pc,"ESTIMÉ (calculé)"),
            ("Pace — possessions estimées / match",f'=IF({G}=0,"",({S("FGA éq.")}-{S("ORB éq.")}+{S("TOV éq.")}+0.44*{S("FTA éq.")})/{G})',f'=IF({G}=0,"",({S("FGA conc.")}-{S("ORB conc.")}+{S("TOV conc.")}+0.44*{S("FTA conc.")})/{G})',f_n1c,"ESTIMÉ (formule standard, non officiel)"),
            ("ORtg — efficacité offensive",f'=IFERROR({Av("ORtg (estimé)")},"")',"",f_n1c,"ESTIMÉ (fourni par la source)"),
            ("DRtg — efficacité défensive",f'=IFERROR({Av("DRtg (estimé)")},"")',"",f_n1c,"ESTIMÉ (fourni par la source)"),
            ("Net Rating (ORtg − DRtg)",f'=IFERROR({Av("ORtg (estimé)")}-{Av("DRtg (estimé)")},"")',"",f_n1c,"ESTIMÉ"),
            ("REB% — rebonds captés",f'=IF(OR({G}=0,{S("REB éq.")}+{S("REB conc.")}=0),"",{S("REB éq.")}/({S("REB éq.")}+{S("REB conc.")}))',f'=IF(OR({G}=0,{S("REB éq.")}+{S("REB conc.")}=0),"",{S("REB conc.")}/({S("REB éq.")}+{S("REB conc.")}))',f_pc,"ESTIMÉ (calculé)"),
            ("TOV% — pertes de balle",f'=IF(OR({G}=0,{S("FGA éq.")}+0.44*{S("FTA éq.")}+{S("TOV éq.")}=0),"",{S("TOV éq.")}/({S("FGA éq.")}+0.44*{S("FTA éq.")}+{S("TOV éq.")}))',f'=IF(OR({G}=0,{S("FGA conc.")}+0.44*{S("FTA conc.")}+{S("TOV conc.")}=0),"",{S("TOV conc.")}/({S("FGA conc.")}+0.44*{S("FTA conc.")}+{S("TOV conc.")}))',f_pc,"ESTIMÉ (calculé)")]
    ws.write_row(85,1,["Statistique","Équipe","Concédé à l'adversaire","Différence","Nature de la donnée"],f_h)
    for i,(lab,fo,fc,fmt,note) in enumerate(rows):
        x=87+i; ws.write(86+i,1,lab,f_lbl); wf(ws,f"C{x}",fo,fmt)
        if fc: wf(ws,f"D{x}",fc,fmt); wf(ws,f"E{x}",f'=IF(OR(C{x}="",D{x}=""),"",C{x}-D{x})',fmt)
        else: ws.write_blank(86+i,3,None,f_c); ws.write_blank(86+i,4,None,f_c)
        ws.write(86+i,5,note,f_note)
    xl=87+len(rows); ws.write(xl-1,1,"Points en contre-attaque / dans la raquette / 2e chance",f_lbl)
    for c in (2,3,4): ws.write(xl-1,c,"Non disponible",f_note)
    ws.write(xl-1,5,"Absent des sources fournies",f_note)
    # ---------- B. effectif ----------
    bar(ws,115,"EFFECTIF ET STATISTIQUES JOUEURS — saison 2026-27 (moyennes de saison et des 5 derniers matchs)",1,21)
    hd=["Joueur","Matchs","MIN","PTS","REB","AST","STL","BLK","TOV","3PM","PR","PA","RA","PRA","MIN (5 d.)","PTS (5 d.)","REB (5 d.)","AST (5 d.)","3PM (5 d.)","PRA (5 d.)"]
    ws.write_row(116,1,hd,f_h); ws.set_row(116,30)
    wf(ws,"AC116",f'=IFERROR(MATCH("{nom}",{LROW("A")},0),1)'); wf(ws,"AC117",f'=MIN(20,COUNTIFS({LROW("A")},"{nom}",{LROW("E")},1))')
    wf(ws,"AC118",f'=IF(COUNT({DSET})=0,"",IF(COUNT({DSET})>=5,LARGE({DSET},5),MIN({DSET})))')
    full=[("D","M"),("E","N"),("F","O"),("G","R"),("H","S"),("I","T"),("J","U"),("K","Y"),("L","AC"),("M","AD"),("N","AE"),("O","AF")]
    last5=[("P","M"),("Q","N"),("R","O"),("S","R"),("T","Y"),("U","AF")]
    for i in range(1,21):
        x=117+i
        wf(ws,f"B{x}",f'=IF({i}>$AC$117,"",INDEX({LROW("B")},$AC$116+{i}-1))',f_c)
        wf(ws,f"W{x}",f'=IF(B{x}="","",INDEX({LROW("C")},$AC$116+{i}-1))')
        wf(ws,f"X{x}",f'=IF(W{x}="","",IFERROR(MATCH(W{x},{rngH("E")},0),0))'); wf(ws,f"Y{x}",f'=IF(W{x}="","",COUNTIF({rngH("E")},W{x}))'); wf(ws,f"Z{x}",f'=IF(W{x}="","",X{x}+MAX(0,Y{x}-5))')
        dB=f'INDEX({rngH("A")},$X{x}):INDEX({rngH("A")},$X{x}+$Y{x}-1)'
        cond=f'(--((({KK}$BQ$5=0)+(COUNTIF({DSET},{dB})>0))>0))'
        cond5=f'(--((({KK}$BQ$5=0)+(COUNTIF({DSET},{dB})>0)*({dB}>={"$AC$118"}))>0))'
        wf(ws,f"AA{x}",f'=IF(OR(W{x}="",N(Y{x})=0),"",SUMPRODUCT({cond}))')
        wf(ws,f"AB{x}",f'=IF(OR(W{x}="",N(Y{x})=0),"",IF({KK}$BQ$5=0,MIN(5,Y{x}),SUMPRODUCT(({KK}$BQ$5>0)*(COUNTIF({DSET},{dB})>0)*({dB}>=$AC$118))))')
        wf(ws,f"C{x}",f'=IF(W{x}="","",IF(N(AA{x})=0,0,AA{x}))',f_cc)
        for col,L in full:
            vv=f'INDEX({rngH(L)},$X{x}):INDEX({rngH(L)},$X{x}+$Y{x}-1)'
            wf(ws,f"{col}{x}",f'=IF(OR(W{x}="",N(AA{x})=0),"",SUMPRODUCT({cond}*{vv})/AA{x})',f_n1c)
        for col,L in last5:
            vv=f'INDEX({rngH(L)},$X{x}):INDEX({rngH(L)},$X{x}+$Y{x}-1)'
            old=f'AVERAGE(INDEX({rngH(L)},$Z{x}):INDEX({rngH(L)},$X{x}+$Y{x}-1))'
            new=f'SUMPRODUCT((COUNTIF({DSET},{dB})>0)*({dB}>=$AC$118)*{vv})/AB{x}'
            wf(ws,f"{col}{x}",f'=IF(OR(W{x}="",N(AA{x})=0),"",IF({KK}$BQ$5=0,{old},IF(N(AB{x})=0,"",{new})))',f_n1c)
    # ---------- C. historique des matchs ----------
    bar(ws,139,"HISTORIQUE DES MATCHS — saison régulière de la saison choisie plus haut (cellule C84)",1,15)
    hd=["Date","Adversaire","Lieu","Score (équipe – adv.)","Rés.","REB","AST","STL","BLK","TOV","3PM","ORtg (est.)","DRtg (est.)","Rang déf. avant match (PTS)","Repos (jours)"]
    ws.write_row(140,1,hd,f_h); ws.set_row(140,44)
    wf(ws,"AC140",f'=IFERROR(MATCH($C$84&"|Saison régulière|"&$D$84,{rE("B")},0),0)'); wf(ws,"AC141",f'=COUNTIF({rE("B")},$C$84&"|Saison régulière|"&$D$84)')
    for i in range(1,91):
        x=141+i; ix=f"INDEX({hr('CR')},MATCH({i},{hr('CU')},0))"; g0=f'{i}>$C$85'
        def E(n): return f'INDEX({eqc(n)},{ix})'
        wf(ws,f"B{x}",f'=IF({g0},"",{E("Date")})',f_cd)
        wf(ws,f"C{x}",f'=IF({g0},"",IFERROR(INDEX({LROW("H")},MATCH({E("Adversaire")},{LROW("G")},0)),{E("Adversaire")}))',f_c)
        wf(ws,f"D{x}",f'=IF({g0},"",{E("Lieu")})',f_cc)
        wf(ws,f"E{x}",f'=IF({g0},"",{E("PTS éq.")}&" – "&{E("PTS conc.")})',f_cc)
        wf(ws,f"F{x}",f'=IF({g0},"",{E("Résultat")})',f_cc)
        for col,n in(("G","REB éq."),("H","AST éq."),("I","STL éq."),("J","BLK éq."),("K","TOV éq."),("L","3PM éq.")): wf(ws,f"{col}{x}",f'=IF({g0},"",{E(n)})',f_cc)
        wf(ws,f"M{x}",f'=IF({g0},"",IF({E("ORtg (estimé)")}="","",{E("ORtg (estimé)")}))',f_cc); wf(ws,f"N{x}",f'=IF({g0},"",IF({E("DRtg (estimé)")}="","",{E("DRtg (estimé)")}))',f_cc)
        wf(ws,f"O{x}",f'=IF({g0},"",IF({E("Rang déf. PTS")}="","Non disponible",{E("Rang déf. PTS")}))',f_cc)
        wf(ws,f"P{x}",f'=IF({g0},"",IFERROR(IF({ix}=$AC$140,"",{E("Date")}-INDEX({eqc("Date")},{ix}-1)-1),""))',f_cc)
    # ---------- D. confrontations ----------
    bar(ws,233,"CONFRONTATIONS CONTRE UN ADVERSAIRE — historique des joueurs (saisons 2024-25 à 2026-27)",1,15)
    ws.write(234,1,"Adversaire sélectionné",f_lbl); ws.write_string(234,2,other,f_in); ws.data_validation(234,2,234,2,{"validate":"list","source":f"={LQ}$H$2:$H$31"})
    ws.write(235,1,"Utilise la statistique et le seuil du calculateur ci-dessus. Forme récente (5 derniers matchs 2026-27) et historique global contre l'adversaire sont distingués ; toujours lire la taille de l'échantillon.",f_sub)
    wf(ws,"AC238",f'=IFERROR(INDEX({LROW("G")},MATCH($C$235,{LROW("H")},0)),"")')
    hd=["Joueur","Confrontations (matchs)","PTS moy.","REB moy.","AST moy.","STL moy.","BLK moy.","3PM moy.","Seuil atteint (stat. du calculateur)","% réussite","Meilleure perf. (stat.)","Plus faible perf. (stat.)","FORME RÉCENTE : moy. 5 derniers (stat.)","HISTORIQUE contre l'adv. : moy. (stat.)"]
    ws.write_row(237,1,hd,f_h); ws.set_row(237,58)
    cI=f"{KK}$B$8"; thr=f"{KK}$B$9"
    def blkA(L,x): return f'INDEX({rngA(L)},$AE{x}):INDEX({rngA(L)},$AE{x}+$AF{x}-1)'
    def blkH(L,x): return f'INDEX({rngH(L)},$AG{x}):INDEX({rngH(L)},$AG{x}+$AH{x}-1)'
    def dynA(x): return f'INDEX(INDEX({fA2},0,{cI}),$AE{x}):INDEX(INDEX({fA2},0,{cI}),$AE{x}+$AF{x}-1)'
    def dynH(x): return f'INDEX(INDEX({fH2},0,{cI}),$AG{x}):INDEX(INDEX({fH2},0,{cI}),$AG{x}+$AH{x}-1)'
    BIG="1000000000"; AV="$AC$238"
    def cndA(x): return f'((({KK}$BQ$5=0)+(COUNTIF({DALL},{blkA("A",x)})>0)*({blkA("G",x)}="{ab}"))>0)'
    def cndH(x): return f'((({KK}$BQ$5=0)+(COUNTIF({DALL},{blkH("A",x)})>0)*({blkH("G",x)}="{ab}"))>0)'
    for i in range(1,21):
        x=238+i; xs=117+i
        wf(ws,f"B{x}",f'=B{xs}',f_c); wf(ws,f"AD{x}",f'=W{xs}')
        wf(ws,f"AE{x}",f'=IF(AD{x}="","",IFERROR(MATCH(AD{x},{rngA("E")},0),0))'); wf(ws,f"AF{x}",f'=IF(AD{x}="","",COUNTIF({rngA("E")},AD{x}))')
        wf(ws,f"AG{x}",f'=IF(AD{x}="","",IFERROR(MATCH(AD{x},{rngH("E")},0),0))'); wf(ws,f"AH{x}",f'=IF(AD{x}="","",COUNTIF({rngH("E")},AD{x}))')
        mA=f'({blkA("H",x)}={AV})*{cndA(x)}'; mH=f'({blkH("H",x)}={AV})*{cndH(x)}'
        nA_=f'IF($AF{x}=0,0,SUMPRODUCT({mA}))'; nH_=f'IF($AH{x}=0,0,SUMPRODUCT({mH}))'
        wf(ws,f"C{x}",f'=IF(AD{x}="","",{nA_}+{nH_})',f_cc)
        for col,L in (("D","N"),("E","O"),("F","R"),("G","S"),("H","T"),("I","Y")):
            wf(ws,f"{col}{x}",f'=IF(OR(AD{x}="",N(C{x})=0),"",(IF($AF{x}=0,0,SUMPRODUCT({mA}*{blkA(L,x)}))+IF($AH{x}=0,0,SUMPRODUCT({mH}*{blkH(L,x)})))/C{x})',f_n1c)
        hits=f'(IF($AF{x}=0,0,SUMPRODUCT({mA}*({dynA(x)}>={thr})))+IF($AH{x}=0,0,SUMPRODUCT({mH}*({dynH(x)}>={thr}))))'
        wf(ws,f"J{x}",f'=IF(OR(AD{x}="",N(C{x})=0),"",{hits}&"/"&C{x})',f_cc); wf(ws,f"K{x}",f'=IF(OR(AD{x}="",N(C{x})=0),"",{hits}/C{x})',f_pc)
        mxA=f'IF({nA_}=0,"",SUMPRODUCT(MAX({mA}*{dynA(x)})))'; mxH=f'IF({nH_}=0,"",SUMPRODUCT(MAX({mH}*{dynH(x)})))'
        mnA=f'IF({nA_}=0,"",SUMPRODUCT(MIN({dynA(x)}+{BIG}*(1-{mA}))))'; mnH=f'IF({nH_}=0,"",SUMPRODUCT(MIN({dynH(x)}+{BIG}*(1-{mH}))))'
        wf(ws,f"L{x}",f'=IF(OR(AD{x}="",N(C{x})=0),"",IF({mxA}="",{mxH},IF({mxH}="",{mxA},MAX({mxA},{mxH}))))',f_cc); wf(ws,f"M{x}",f'=IF(OR(AD{x}="",N(C{x})=0),"",IF({mnA}="",{mnH},IF({mnH}="",{mnA},MIN({mnA},{mnH}))))',f_cc)
        dR=f'INDEX({rngH("A")},$X{xs}):INDEX({rngH("A")},$X{xs}+$Y{xs}-1)'; vR=f'INDEX(INDEX({fH2},0,{cI}),$X{xs}):INDEX(INDEX({fH2},0,{cI}),$X{xs}+$Y{xs}-1)'
        wf(ws,f"N{x}",f'=IF(OR(AD{x}="",N(Y{xs})=0),"",IF({KK}$BQ$5=0,AVERAGE(INDEX(INDEX({fH2},0,{cI}),$Z{xs}):INDEX(INDEX({fH2},0,{cI}),$X{xs}+$Y{xs}-1)),IF(N(AB{xs})=0,"",SUMPRODUCT((COUNTIF({DSET},{dR})>0)*({dR}>=$AC$118)*{vR})/AB{xs})))',f_n1c)
        wf(ws,f"O{x}",f'=IF(OR(AD{x}="",N(C{x})=0),"",(IF($AF{x}=0,0,SUMPRODUCT({mA}*{dynA(x)}))+IF($AH{x}=0,0,SUMPRODUCT({mH}*{dynH(x)})))/C{x})',f_n1c)
    ws.conditional_format("K239:K258",{"type":"cell","criteria":">=","value":0.95,"format":cf["g3"]}); pct_cf(ws,"K239:K258")
    ws.write(259,1,"",f_txt)
    wf(ws,"B261",f'="Détail des confrontations : "&{q(nom)}$C$6&" contre "&$C$235&" — "&{KK}$F$2*0+COUNTIF({KK}$N$18:$N$417,1)&" match(s) (toutes saisons, compétition du calculateur)"&IF({KK}$BQ$5>0," — uniquement avec absents : "&{KK}$BQ$6,"")',F(bold=True))
    hd=["Date","Lieu","Adversaire","Score (équipe – adv.)","Rés.","MIN","PTS","REB","AST","STL","BLK","3PM / 3PA","TOV"]
    ws.write_row(261,1,hd,f_h)
    for j in range(1,21):
        x=262+j; hx=17+j  # ligne helper
        rowj=f"{KK}$AU{hx}"; fl=f"{KK}$AW{hx}"; sr=f"{KK}$AV{hx}"
        def fd(c): return f'IF({fl}=1,INDEX({fA2},{sr},{c}),INDEX({fH2},{sr},{c}))'
        g0=f'{rowj}=""'
        wf(ws,f"B{x}",f'=IF({g0},"",INDEX({KK}$E$18:$E$417,{rowj}))',f_cd); wf(ws,f"C{x}",f'=IF({g0},"",INDEX({KK}$H$18:$H$417,{rowj}))',f_cc)
        wf(ws,f"D{x}",f'=IF({g0},"",INDEX({KK}$I$18:$I$417,{rowj}))',f_cc)
        wf(ws,f"E{x}",f'=IF({g0},"",IF({fd(11)}="","n.d.",{fd(11)}&" – "&{fd(12)}))',f_cc); wf(ws,f"F{x}",f'=IF({g0},"",{fd(10)})',f_cc)
        for col,c in (("G",13),("H",14),("I",15),("J",18),("K",19),("L",20),("N",21)): wf(ws,f"{col}{x}",f'=IF({g0},"",{"ROUND("+fd(c)+",0)" if c==13 else fd(c)})',f_cc)
        wf(ws,f"M{x}",f'=IF({g0},"",{fd(25)}&" / "&{fd(26)})',f_cc)
    # ---------- E. équipe sans ses joueurs absents ----------
    bar(ws,284,"L'ÉQUIPE QUAND 1, 2 OU 3 JOUEURS SONT ABSENTS (saison régulière)",1,15)
    ws.write(285,1,"Absents sélectionnés (cellules J27 à J29, en haut)",f_lbl)
    wf(ws,"C286",f'=IF({KK}$BQ$5=0,"Aucun joueur sélectionné",$J$27&IF($J$28<>"Aucun"," + "&$J$28,"")&IF($J$29<>"Aucun"," + "&$J$29,""))',F(bold=True))
    ws.write(286,1,"Saison de l'échantillon",f_lbl); ws.write_string(286,2,"Toutes les saisons",f_in); ws.data_validation(286,2,286,2,{"validate":"list","source":["2026-27","2025-26","Toutes les saisons"]})
    ws.write_row(288,1,["Joueurs sélectionnés absents","Matchs","V","D","% V","PTS","PTS conc.","Diff.","REB","AST","3PM","ORtg (est.)","DRtg (est.)"],f_h); ws.set_row(288,32)
    KR=lambda c:f"{KK}${c}$18:${c}$181"
    for g in range(4):
        x=290+g; lab=["0 absent (tous les sélectionnés présents)","1 joueur absent","2 joueurs absents","3 joueurs absents"][g]
        ws.write(289+g,1,lab,f_lbl); ok=f'{KK}$BQ$5>={g}'
        wf(ws,f"C{x}",f'=IF({ok},COUNTIFS({KR("CK")},{g},{KR("CM")},1),"—")',f_cc)
        wf(ws,f"D{x}",f'=IF(N(C{x})=0,"",COUNTIFS({KR("CK")},{g},{KR("BZ")},"V",{KR("CM")},1))',f_cc); wf(ws,f"E{x}",f'=IF(N(C{x})=0,"",C{x}-D{x})',f_cc); wf(ws,f"F{x}",f'=IF(N(C{x})=0,"",D{x}/C{x})',f_pc)
        for col,c in(("G","CA"),("H","CB"),("J","CC"),("K","CD"),("L","CE"),("M","CF"),("N","CG")):
            wf(ws,f"{col}{x}",f'=IF(N(C{x})=0,"",IFERROR(ROUND(AVERAGEIFS({KR(c)},{KR("CK")},{g},{KR("CM")},1),1),""))',f_cn1)
        wf(ws,f"I{x}",f'=IF(OR(G{x}="",H{x}=""),"",G{x}-H{x})',f_cn1)
    pct_cf(ws,"F290:F293")
    wf(ws,"B295",f'=IF({KK}$BQ$5=0,"Choisissez 1 à 3 joueurs absents en haut (J27 à J29) : la ligne « 0 absent » donne alors le niveau de base de l\'équipe.",IF(MIN(N(INDEX(C290:C293,1)),N(INDEX(C290:C293,{KK}$BQ$5+1)))<5,"Échantillon insuffisant (moins de 5 matchs dans un groupe) : aucune conclusion fiable.","Écart indicatif : association historique, pas causalité."))',F(bold=True,font_color="#8A4B00"))
    ws.write(295,1,"« Absent » = aucune minute enregistrée pour ce match alors que le joueur appartient à l'équipe cette saison (absence, inactivité ou DNP non distingués). Matchs où l'absence ne peut pas être établie : exclus. Saison régulière uniquement.",f_sub)
    # ---------- légende ----------
    # ---------- F. top 5 ----------
    bar(ws,298,"TOP 5 DE L'ÉQUIPE — statistique choisie en haut (cellule C7), moyenne par match 2026-27",1,15)
    ws.write(299,1,"Matchs minimum",f_lbl); ws.write_number(299,2,5,f_in)
    wf(ws,"D300",f'=IF(ISNUMBER(MATCH($C$7,$D$117:$O$117,0)),"Statistique : "&$C$7&IF({KK}$BQ$5>0," — filtre absences actif ("&{KK}$BQ$6&")",""),"Statistique non disponible dans l\'effectif (choisir PTS, REB, AST, STL, BLK, TOV, 3PM, PR, PA, RA, PRA ou MIN)")',F(bold=True,font_color="#8A4B00"))
    ws.write_row(300,1,["Rang","Joueur","Matchs","Moyenne (stat.)","MIN moy."],f_h)
    for i in range(118,138):
        wf(ws,f"AD{i}",f'=IF(OR($B{i}="",N($C{i})<$C$300,ISERROR(MATCH($C$7,$D$117:$O$117,0))),"",IF(INDEX($D{i}:$O{i},MATCH($C$7,$D$117:$O$117,0))="","",INDEX($D{i}:$O{i},MATCH($C$7,$D$117:$O$117,0))+ROW()/1000000000))')
    for k in range(1,6):
        x=301+k
        ws.write_number(300+k,1,k,f_cc)
        m=f'MATCH(LARGE($AD$118:$AD$137,{k}),$AD$118:$AD$137,0)'
        wf(ws,f"C{x}",f'=IFERROR(INDEX($B$118:$B$137,{m}),"")',f_c)
        wf(ws,f"D{x}",f'=IFERROR(INDEX($C$118:$C$137,{m}),"")',f_cc)
        wf(ws,f"E{x}",f'=IFERROR(ROUND(INDEX($D$118:$O$137,{m},MATCH($C$7,$D$117:$O$117,0)),1),"")',f_n1c)
        wf(ws,f"F{x}",f'=IFERROR(ROUND(INDEX($D$118:$D$137,{m}),1),"")',f_n1c)
    ws.write(306,1,"Classement des joueurs de l'effectif ci-dessus (20 premiers) ; joueurs sous le minimum de matchs exclus.",f_sub)
    bar(ws,310,"LÉGENDE DES ABRÉVIATIONS",1,2)
    leg2=[("PTS","Points marqués"),("REB / ORB / DRB","Rebonds totaux / offensifs / défensifs"),("AST","Passes décisives"),("STL","Interceptions"),("BLK","Contres"),("TOV","Pertes de balle"),("PF","Fautes personnelles"),("MIN","Minutes jouées"),("FGM / FGA / FG%","Paniers réussis / tirs tentés / pourcentage aux tirs"),("3PM / 3PA / 3P%","Tirs à trois points réussis / tentés / pourcentage"),("FTM / FTA / FT%","Lancers francs réussis / tentés / pourcentage"),("PR / PA / RA / PRA","Points+rebonds / points+passes / rebonds+passes / points+rebonds+passes"),("USG%","Pourcentage d'utilisation offensive (saison, onglet STATISTIQUES JOUEURS)"),("TS%","Pourcentage de réussite réelle aux tirs"),("eFG%","Pourcentage de réussite effective aux tirs"),("Pace","Rythme de jeu : possessions estimées par match"),("ORtg / DRtg / Net Rating","Efficacité offensive / défensive / différence (estimations)"),("AST% / REB% / TOV%","Pourcentage de paniers assistés / de rebonds captés / de pertes de balle"),("éq. / conc.","Statistique de l'équipe / concédée à l'adversaire"),("Rang déf.","Classement défensif de l'adversaire avant le match (1 = concède le moins)"),("n.d.","Non disponible")]
    for i,(a_,b_) in enumerate(leg2): ws.write(311+i,1,a_,f_lbl); ws.write(311+i,2,b_,f_c)
    ws.set_column("W:AH",None,None,{"hidden":True}); ws.set_zoom(85)
    ws.write_url(0,16,"internal:'TABLEAU DE BORD'!B2",f_link,"← Tableau de bord")
