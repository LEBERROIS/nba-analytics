# ===================== FICHE DÉTAILLÉE + SIMULATEUR (onglet MATCHS DE LA NUIT) =====================
n=wsN; N_=q(SH_N); KSq=q(SHN["KS"]); SEAS=f"{LQ}$P$2"
n.set_column(3,4,12); n.set_column(19,60,9,None,{"hidden":True})
bar(n,28,"FICHE DÉTAILLÉE DU MATCH (choisir le n° dans la liste ci-dessus)",1,14)
n.write(29,1,"Match n°",f_lbl); n.write_number(29,2,1,f_in); n.data_validation(29,2,29,2,{"validate":"list","source":list(range(1,17))})
wf(n,"T30",'=IFERROR(INDEX($Q$10:$Q$25,$C$30),"")'); wf(n,"U30",'=IFERROR(INDEX($R$10:$R$25,$C$30),"")'); wf(n,"V30",'=IFERROR(INDEX($C$10:$C$25,$C$30),"")'); wf(n,"W30",'=IFERROR(INDEX($H$10:$H$25,$C$30),"")')
wf(n,"D30",'=IF($T$30="","Aucun match avec ce numéro pour la date choisie",$V$30&"  vs  "&$W$30)',F(bold=True,font_size=12,font_color=NAVY))
n.write(30,1,"Statistique joueurs",f_lbl); n.write_string(30,2,"PTS",f_in); n.data_validation(30,2,30,2,{"validate":"list","source":f"={LQ}$Y$2:$Y$9"})
n.write(31,1,"Seuil (≥)",f_lbl); n.write_number(31,2,20,f_in); n.data_validation(31,2,31,2,{"validate":"list","source":f"=OFFSET({LQ}$AA$3,0,MATCH($C$31,{LQ}$AA$1:$AT$1,0)-1,INDEX({LQ}$AA$2:$AT$2,MATCH($C$31,{LQ}$AA$1:$AT$1,0)),1)","error_type":"warning"})
wf(n,"X31",f'=MATCH($C$31,{q(SH_H)}$A$4:${LASTC}$4,0)'); wf(n,"X32",'=$C$32')
n.write_row(34,2,["Indicateur (saison régulière en cours)"],f_h); wf(n,"D35",'=$T$30',f_h); wf(n,"E35",'=$U$30',f_h)
SF=lambda nm,t:f'SUMIFS({eqc(nm)},{eqc("Équipe")},{t},{eqc("Saison")},{SEAS},{eqc("Compétition")},"Saison régulière")'
CF_=lambda t,extra="":f'COUNTIFS({eqc("Équipe")},{t},{eqc("Saison")},{SEAS},{eqc("Compétition")},"Saison régulière"{extra})'
rowsF=[("Matchs joués",lambda t,o,c:f'={CF_(t)}'),
 ("Points marqués (moy.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND({SF("PTS éq.",t)}/{CF_(t)},1))'),("Points encaissés (moy.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND({SF("PTS conc.",t)}/{CF_(t)},1))'),
 ("Rebonds (moy.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND({SF("REB éq.",t)}/{CF_(t)},1))'),("Passes décisives (moy.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND({SF("AST éq.",t)}/{CF_(t)},1))'),
 ("Interceptions (moy.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND({SF("STL éq.",t)}/{CF_(t)},1))'),("Contres (moy.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND({SF("BLK éq.",t)}/{CF_(t)},1))'),
 ("3PM (moy.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND({SF("3PM éq.",t)}/{CF_(t)},1))'),
 ("Pace (est.)",lambda t,o,c:f'=IF({CF_(t)}=0,"",ROUND(({SF("FGA éq.",t)}-{SF("ORB éq.",t)}+{SF("TOV éq.",t)}+0.44*{SF("FTA éq.",t)})/{CF_(t)},1))'),
 ("ORtg (est.)",lambda t,o,c:f'=IFERROR(ROUND(AVERAGEIFS({eqc("ORtg (estimé)")},{eqc("Équipe")},{t},{eqc("Saison")},{SEAS},{eqc("Compétition")},"Saison régulière"),1),"")'),
 ("DRtg (est.)",lambda t,o,c:f'=IFERROR(ROUND(AVERAGEIFS({eqc("DRtg (estimé)")},{eqc("Équipe")},{t},{eqc("Saison")},{SEAS},{eqc("Compétition")},"Saison régulière"),1),"")'),
 ("Forme récente (5 derniers, V/D)",lambda t,o,c:'=IFERROR('+"&".join(f'IF(COUNTIF({rE("B")},{SEAS}&"|Saison régulière|"&{t})>={k},INDEX({rE("I")},MATCH({SEAS}&"|Saison régulière|"&{t},{rE("B")},0)+COUNTIF({rE("B")},{SEAS}&"|Saison régulière|"&{t})-{k}),"")' for k in range(1,6))+',"")'),
 ("Bilan dans le contexte du match (V–D)",lambda t,o,c:f'={CF_(t,","+eqc("Lieu")+","+chr(34)+c+chr(34)+","+eqc("Résultat")+","+chr(34)+"V"+chr(34))}&"–"&{CF_(t,","+eqc("Lieu")+","+chr(34)+c+chr(34)+","+eqc("Résultat")+","+chr(34)+"D"+chr(34))}'),
 ("Confrontations directes, toutes saisons (V–D)",lambda t,o,c:f'=COUNTIFS({eqc("Équipe")},{t},{eqc("Adversaire")},{o},{eqc("Résultat")},"V")&"–"&COUNTIFS({eqc("Équipe")},{t},{eqc("Adversaire")},{o},{eqc("Résultat")},"D")')]
for i,(lab,fn) in enumerate(rowsF):
    x=36+i; n.write(35+i,2,lab,f_lbl)
    wf(n,f"D{x}",f'=IF($T$30="","",{fn("$T$30","$U$30","Domicile")[1:]})',f_cc); wf(n,f"E{x}",f'=IF($U$30="","",{fn("$U$30","$T$30","Extérieur")[1:]})',f_cc)
n.write(36+len(rowsF),2,"Contexte : l'équipe à domicile est évaluée à domicile, l'équipe visiteuse à l'extérieur. Estimations signalées (est.).",f_sub)
# comparaison des joueurs : aides
for t_,b,nm_c,ab_c in(("dom",90,"V30","T30"),("ext",112,"W30","U30")):
    wf(n,f"AH{b-1}",f'=IFERROR(MATCH(${nm_c[0]}${nm_c[1:]},{LROW("A")},0),1)'); wf(n,f"AI{b-1}",f'=MIN(20,COUNTIFS({LROW("A")},${nm_c[0]}${nm_c[1:]},{LROW("E")},1))')
    for i in range(1,21):
        x=b+i-1
        wf(n,f"Z{x}",f'=IF({i}>$AI${b-1},"",INDEX({LROW("B")},$AH${b-1}+{i}-1))'); wf(n,f"AA{x}",f'=IF(Z{x}="","",INDEX({LROW("C")},$AH${b-1}+{i}-1))')
        wf(n,f"AB{x}",f'=IF(AA{x}="","",IFERROR(MATCH(AA{x},{rngH("E")},0),0))'); wf(n,f"AC{x}",f'=IF(AA{x}="","",COUNTIF({rngH("E")},AA{x}))')
        wf(n,f"AD{x}",f'=IF(OR(AA{x}="",N(AC{x})=0),"",AVERAGE(INDEX({rngH("M")},AB{x}):INDEX({rngH("M")},AB{x}+AC{x}-1)))')
        wf(n,f"AE{x}",f'=IF(AD{x}="","",COUNTIF(AD${b}:AD${b+19},">"&AD{x})+COUNTIF(AD${b}:AD{x},AD{x}))')
        wf(n,f"AF{x}",f'=IF(AA{x}="","",IFERROR(MATCH(AA{x},{rngA("E")},0),0))'); wf(n,f"AG{x}",f'=IF(AA{x}="","",COUNTIF({rngA("E")},AA{x}))')
# liste des absents possibles
n.write_string(87,35,"Aucun")
for i in range(20): wf(n,f"AJ{89+i}",f'=Z{90+i}'); wf(n,f"AJ{109+i}",f'=Z{112+i}')
def player_rows(r0,b,tc,oc,title):
    bar(n,r0-2,title,1,14)
    n.write_row(r0-1,1,["Éq.","Joueur","Matchs","MIN","PTS","REB","AST","PRA","PTS (5 d.)","PRA (5 d.)","PTS (10 d.)","PRA (10 d.)","Contre l'adversaire : matchs · PTS · REB · AST (moy.)","Stat. choisie : moy. saison · % seuil saison · % seuil 10 d."],f_h); n.set_row(r0-1,46)
    for k in range(1,9):
        x=r0+k; ix=f'T{x}'
        wf(n,f"T{x}",f'=IFERROR(MATCH({k},$AE${b}:$AE${b+19},0),"")')
        wf(n,f"U{x}",f'=IF(T{x}="","",INDEX($AB${b}:$AB${b+19},T{x}))'); wf(n,f"V{x}",f'=IF(T{x}="","",INDEX($AC${b}:$AC${b+19},T{x}))')
        wf(n,f"W{x}",f'=IF(T{x}="","",INDEX($AF${b}:$AF${b+19},T{x}))'); wf(n,f"X{x}",f'=IF(T{x}="","",INDEX($AG${b}:$AG${b+19},T{x}))')
        wf(n,f"B{x}",f'=IF(T{x}="","",${tc[0]}${tc[1:]})',f_cc); wf(n,f"C{x}",f'=IF(T{x}="","",INDEX($Z${b}:$Z${b+19},T{x}))',f_c); wf(n,f"D{x}",f'=IF(T{x}="","",V{x})',f_cc)
        def av(L,m=None):
            if m is None: return f'=IF(OR(T{x}="",N(V{x})=0),"",ROUND(AVERAGE(INDEX({rngH(L)},U{x}):INDEX({rngH(L)},U{x}+V{x}-1)),1))'
            return f'=IF(OR(T{x}="",N(V{x})=0),"",ROUND(AVERAGE(INDEX({rngH(L)},U{x}+V{x}-MIN({m},V{x})):INDEX({rngH(L)},U{x}+V{x}-1)),1))'
        for c_,L in(("E","M"),("F","N"),("G","O"),("H","R"),("I","AF")): wf(n,f"{c_}{x}",av(L),f_cc)
        wf(n,f"J{x}",av("N",5),f_cc); wf(n,f"K{x}",av("AF",5),f_cc); wf(n,f"L{x}",av("N",10),f_cc); wf(n,f"M{x}",av("AF",10),f_cc)
        AD_=f'${oc[0]}${oc[1:]}'
        bA=lambda L:f'INDEX({rngA(L)},W{x}):INDEX({rngA(L)},W{x}+X{x}-1)'; bH=lambda L:f'INDEX({rngH(L)},U{x}):INDEX({rngH(L)},U{x}+V{x}-1)'
        nvs=f'(IF(N(X{x})=0,0,COUNTIF({bA("H")},{AD_}))+IF(N(V{x})=0,0,COUNTIF({bH("H")},{AD_})))'
        def sv(L): return f'ROUND((IF(N(X{x})=0,0,SUMIFS({bA(L)},{bA("H")},{AD_}))+IF(N(V{x})=0,0,SUMIFS({bH(L)},{bH("H")},{AD_})))/{nvs},1)'
        wf(n,f"N{x}",f'=IF(T{x}="","",IF({nvs}=0,"0 match",{nvs}&" · "&{sv("N")}&" · "&{sv("O")}&" · "&{sv("R")}))',f_cc)
        dyn=lambda a,b_:f'INDEX(INDEX({fH2},0,$X$31),{a}):INDEX(INDEX({fH2},0,$X$31),{b_})'
        wf(n,f"O{x}",f'=IF(OR(T{x}="",N(V{x})=0),"",ROUND(AVERAGE({dyn(f"U{x}",f"U{x}+V{x}-1")}),1)&" · "&ROUND(COUNTIF({dyn(f"U{x}",f"U{x}+V{x}-1")},">="&$X$32)/V{x}*100,0)&" % · "&ROUND(COUNTIF({dyn(f"U{x}+V{x}-MIN(10,V{x})",f"U{x}+V{x}-1")},">="&$X$32)/MIN(10,V{x})*100,0)&" %")',f_cc)
player_rows(58,90,"T30","U30","COMPARAISON DES JOUEURS — équipe à domicile (8 joueurs les plus utilisés en 2026-27)")
player_rows(69,112,"U30","T30","COMPARAISON DES JOUEURS — équipe à l'extérieur (8 joueurs les plus utilisés en 2026-27)")
# simulateur
bar(n,79,"SIMULATEUR D'ABSENCES (indicatif)",1,14)
n.merge_range(80,1,80,14,"⚠ « Absent » = aucune minute enregistrée pour ce match alors que le joueur appartient à l'équipe cette saison : absence, inactivité ou DNP ne sont PAS distingués (aucune liste d'inactifs fiable dans les sources). C'est une association statistique, pas une causalité ; sous 5 matchs par groupe, aucune conclusion fiable. L'absence du joueur ciblé lui-même est exclue (seuls ses matchs joués comptent).",f_warn); n.set_row(80,58)
n.write(81,1,"Équipe du joueur ciblé",f_lbl); wf(n,"C82",'=$V$30',f_in); n.data_validation(81,2,81,2,{"validate":"list","source":"=$V$30:$W$30"})
n.write(82,1,"Joueur ciblé",f_lbl); wf(n,"C83",'=IF($C$82=$V$30,$C$59,$C$70)',f_in)
n.data_validation(82,2,82,2,{"validate":"list","source":f"=OFFSET({LQ}$B$2,MATCH($C$82,{LROW('A')},0)-1,0,COUNTIF({LROW('A')},$C$82),1)"})
for i in range(3):
    n.write(83+i,1,f"Joueur absent {i+1}",f_lbl); n.write_string(83+i,2,"Aucun",f_in); n.data_validation(83+i,2,83+i,2,{"validate":"list","source":"=$AJ$88:$AJ$128"})
n.write(86,1,"Saison de l'échantillon",f_lbl); n.write_string(86,2,"Toutes les saisons",f_in); n.data_validation(86,2,86,2,{"validate":"list","source":f"={LQ}$W$2:$W$5"})
n.write(87,1,"(statistique et seuil : ceux de la fiche, cellules C31 et C32 ; saison régulière uniquement)",f_sub)
n.write_row(88,2,["Indicateur","Absents sélectionnés","Présents","Écart"],f_h)
ks=wsKS; KR0=18; KR1=KR0+399
ks.write(0,0,"CALCUL SIM — zone technique du simulateur d'absences",f_b)
sp=[("ID joueur ciblé",f'=IFERROR(INDEX({LROW("C")},MATCH({N_}$C$83,{LROW("B")},0)),0)'),("Début ARCHIVES",f'=IFERROR(MATCH(B2,{rngA("E")},0),0)'),("Nb ARCHIVES",f'=COUNTIF({rngA("E")},B2)'),("Début HISTORIQUE",f'=IFERROR(MATCH(B2,{rngH("E")},0),0)'),("Nb HISTORIQUE",f'=COUNTIF({rngH("E")},B2)'),("Total","=B4+B6"),("Col. statistique",f'={N_}$X$31'),("Seuil",f'={N_}$C$32'),
    ("Saison",f'=IF({N_}$C$87="Toutes les saisons","Toutes",{N_}$C$87)')]
for i,(l,fm) in enumerate(sp): ks.write(1+i,0,l); wf(ks,f"B{2+i}",fm)
for i in range(3): ks.write(10+i,0,f"ID absent {i+1}"); wf(ks,f"B{11+i}",f'=IF(OR({N_}$C${84+i}="Aucun",{N_}$C${84+i}=""),0,IFERROR(INDEX({LROW("C")},MATCH({N_}$C${84+i},{LROW("B")},0)),0))')
ks.write(13,0,"Nb absents sélectionnés"); wf(ks,"B14",'=COUNTIF(B11:B13,">0")')
ks.write_row(16,0,["k","rang","ligne","arch.","Date","ID_Match","Saison","Comp.","Équipe","Adversaire","Stat","MIN","PTS","REB","AST","PR","PA","RA","PRA","abs.1","abs.2","abs.3","inclus","groupe"],f_h)
cm=[("L",13),("M",14),("N",15),("O",18),("P",29),("Q",30),("R",31),("S",32)]
for k in range(1,401):
    x=KR0+k-1
    wf(ks,f"A{x}",f"={k}"); wf(ks,f"B{x}",f'=IF(A{x}<=$B$7,A{x},"")'); wf(ks,f"C{x}",f'=IF(B{x}="","",IF(B{x}<=$B$4,$B$3+B{x}-1,$B$5+B{x}-$B$4-1))'); wf(ks,f"D{x}",f'=IF(B{x}="","",IF(B{x}<=$B$4,1,0))')
    pk=lambda c:f'=IF(B{x}="","",IF(D{x}=1,INDEX({fA2},C{x},{c}),INDEX({fH2},C{x},{c})))'
    for col,c in(("E",1),("F",2),("G",3),("H",4),("I",7),("J",8)): wf(ks,f"{col}{x}",pk(c))
    wf(ks,f"K{x}",f'=IF(B{x}="","",IF(D{x}=1,INDEX({fA2},C{x},$B$8),INDEX({fH2},C{x},$B$8)))')
    for col,c in cm: wf(ks,f"{col}{x}",pk(c))
    wf(ks,f"W{x}",f'=IF(B{x}="","",IF(AND(OR($B$10="Toutes",G{x}=$B$10),H{x}="Saison régulière"),1,0))')
    for j,col in enumerate(("T","U","V")):
        idc=f"$B${11+j}"
        wf(ks,f"{col}{x}",f'=IF(OR(W{x}<>1,{idc}=0),"-",IF(COUNTIFS({rngA("B")},F{x},{rngA("E")},{idc})+COUNTIFS({rngH("B")},F{x},{rngH("E")},{idc})>0,"P",IF(COUNTIFS({rngA("C")},G{x},{rngA("E")},{idc},{rngA("G")},I{x})+COUNTIFS({rngH("C")},G{x},{rngH("E")},{idc},{rngH("G")},I{x})+COUNTIFS({rngA("C")},G{x},{rngA("E")},{idc},{rngA("G")},J{x})+COUNTIFS({rngH("C")},G{x},{rngH("E")},{idc},{rngH("G")},J{x})>0,"A","n.a.")))')
    wf(ks,f"X{x}",f'=IF(OR(W{x}<>1,$B$14=0),"",IF(COUNTIF(T{x}:V{x},"A")=$B$14,"ABS",IF(COUNTIF(T{x}:V{x},"P")=$B$14,"PRES","")))')
KX=lambda c:f"{KSq}${c}${KR0}:${c}${KR1}"
sim=[("Matchs dans le groupe",None),("MIN","L"),("PTS","M"),("REB","N"),("AST","O"),("PR","P"),("PA","Q"),("RA","R"),("PRA","S"),("Stat. choisie : moyenne","K"),("Stat. choisie : % de matchs ≥ seuil","SEUIL")]
for i,(lab,c) in enumerate(sim):
    x=90+i; n.write(89+i,2,lab,f_lbl)
    for col,g in(("D","ABS"),("E","PRES")):
        if c is None: wf(n,f"{col}{x}",f'=IF($B$14=0,"",COUNTIF({KX("X")},"{g}"))'.replace("$B$14",f"{KSq}$B$14"),f_cc)
        elif c=="SEUIL": wf(n,f"{col}{x}",f'=IF(N({col}$90)=0,"",COUNTIFS({KX("X")},"{g}",{KX("K")},">="&$C$32)/{col}$90)',f_pc)
        else: wf(n,f"{col}{x}",f'=IFERROR(ROUND(AVERAGEIFS({KX(c)},{KX("X")},"{g}"),1),"")',f_cc)
    if c=="SEUIL": wf(n,f"F{x}",f'=IF(OR(D{x}="",E{x}=""),"",D{x}-E{x})',F(border=1,border_color=LG,align="center",num_format="+0%;-0%;0%"))
    elif c is not None: wf(n,f"F{x}",f'=IF(OR(D{x}="",E{x}=""),"",D{x}-E{x})',F(border=1,border_color=LG,align="center",num_format="+0.0;-0.0;0.0"))
    else: n.write_blank(89+i,5,None,f_c)
wf(n,"C102",f'=IF({KSq}$B$14=0,"Choisissez au moins un joueur absent.",IF(OR(N(D90)<5,N(E90)<5),"Échantillon insuffisant (moins de 5 matchs dans un groupe) : le simulateur ne peut pas produire de conclusion fiable.","Écart indicatif entre deux groupes de matchs : association historique, pas causalité."))',F(bold=True,font_color="#8A4B00"))
n.write(103,2,"Les matchs où l'absence d'un joueur sélectionné ne peut pas être établie (joueur hors des équipes concernées cette saison) sont exclus des deux groupes.",f_sub)
# ===================== TABLEAU DE BORD =====================
ws=wsDB; hdr_title(ws,"TABLEAU DE BORD — NBA ANALYTICS 2026-2027",14)
_fb=F(bold=True,font_size=14,font_color="white",bg_color="#C62828",align="center",valign="vcenter",border=2,border_color="#7F0000")
ws.merge_range(4,4,5,7,"▶ ACTUALISER LES DONNÉES",_fb)
ws.write_url(4,4,"external:ACTUALISER.bat",_fb,"▶ ACTUALISER LES DONNÉES","Lance ACTUALISER.bat (dossier du classeur) : télécharge matchs + absences officielles, régénère et ouvre le nouveau classeur")
_ai=(f" · Absences officielles : rapport du {D['ABSMETA']['paris']:%d/%m %H:%M} (Paris)" if D.get("ABSMETA") else " · Absences officielles : aucun rapport lu")
ws.merge_range(6,4,9,11,"Matchs intégrés jusqu'au "+D["J"].date.max().strftime("%d/%m/%Y")+_ai+" · Classeur généré le "+pd.Timestamp.now().strftime("%d/%m/%Y à %H:%M")+". AVANT de cliquer : enregistrez (Ctrl+S). Le clic ouvre une fenêtre noire (5 à 15 min) puis le nouveau classeur daté s'ouvre ; vos absences saisies sont reprises.",F(text_wrap=True,valign="top",font_color="#555555",italic=True,font_size=9))
ws.set_column(1,1,22); ws.set_column(2,2,28); ws.set_column(3,3,28); ws.set_column(4,8,12); ws.set_column(26,40,8,None,{"hidden":True})
for i,(lab,sh) in enumerate([("Calculateur",SH_C),("Analyse du match","ANALYSE DU MATCH"),("Cotes et seuils","COTES ET SEUILS"),("Stats équipes",SHN["SE"]),("Tendances nuit","TENDANCES DE LA NUIT"),("Tendances",SHN["TP"]),("Absences",SHN["AB"]),("Cotes à envoyer","COTES À M'ENVOYER")]):
    ws.write_url(2,1+i if i<8 else 1+i,"internal:'"+sh.replace("'","''")+"'!A1",f_link,lab)
ws.set_column(9,12,12)
