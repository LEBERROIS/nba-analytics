# ===================== COTES ET SEUILS (calculateur de cote + tops de la soirée) =====================
# Onglet visible "COTES ET SEUILS" + onglet masqué "CALCUL PARIS" (candidats, rangs défensifs, rôles des absents).
# Tout est ESTIMATION fondée sur la fréquence historique 2026-27 (saison régulière) : ce ne sont pas des cotes de bookmaker.
SHCP="CALCUL PARIS"; SHCO="COTES ET SEUILS"
wsCO=wb.add_worksheet(SHCO); wsCP=wb.add_worksheet(SHCP); wsCP.hide()
CPq=q(SHCP); COq=q(SHCO); N_=q(SH_N); ABq=q(SHN["AB"]); HQ=q(SH_H); LQ=q(SH_L)
ST8=STATS                                   # PTS, REB, AST, 3PM, PR, PA, RA, PRA
LBL={"PTS":"points concédés","REB":"rebonds concédés","AST":"passes concédées","3PM":"3PM concédés","PR":"points + rebonds concédés","PA":"points + passes concédés","RA":"rebonds + passes concédés","PRA":"PRA concédé"}
HDRNAMES=f"{HQ}$A$4:${LASTC}$4"
def RNG(sidx,a,b): return f"INDEX(INDEX({fH2},0,{sidx}),{a}):INDEX(INDEX({fH2},0,{sidx}),{b})"
cp=wsCP
# ------------------------------------------------------------------ CALCUL PARIS : liste des matchs
cp.write(0,0,"CALCUL PARIS — aides de l'onglet COTES ET SEUILS (masqué)",f_b)
for i in range(1,17):
    x=9+i
    wf(cp,f"A{1+i}",f'=IF({N_}$C${x}="","",{N_}$C${x}&" vs "&{N_}$H${x}&" — "&TEXT(HOUR({N_}$B${x}),"00")&":"&TEXT(MINUTE({N_}$B${x}),"00")&" (France)")')
    wf(cp,f"B{1+i}",f'=IF({N_}$C${x}="","",{N_}$C${x})'); wf(cp,f"C{1+i}",f'=IF({N_}$H${x}="","",{N_}$H${x})')
    wf(cp,f"D{1+i}",f'=IF({N_}$Q${x}="","",{N_}$Q${x})'); wf(cp,f"E{1+i}",f'=IF({N_}$R${x}="","",{N_}$R${x})')
# ------------------------------------------------------------------ scalaires (colonne L)

def CALP(f,n):
    # probabilité calibrée sur 760 cotes Winamax réelles (3 matchs, 12/12/2026) : logit(p)=0.3938+0.8876*x-0.0442*x^2, x=logit((k+1)/(n+2))
    fs=f"MIN(0.98,MAX(0.02,(({f})*({n})+1)/(({n})+2)))"; x=f"LN({fs}/(1-{fs}))"
    return f"(1/(1+EXP(-(0.3938+0.8876*{x}+(-0.0442)*{x}^2))))"
def CALINV(p):
    y=f"LN(({p})/(1-({p})))"
    return f"(1/(1+EXP(-((-0.8876+SQRT(MAX(0,0.8876^2-4*(-0.0442)*(0.3938-{y}))))/(2*(-0.0442))))))"
SC={}; _r=[1]
def sc(name,formula,label=None):
    _r[0]+=1; r=_r[0]; cp.write(r-1,10,label or name,f_txt); wf(cp,f"L{r}",formula); SC[name]=f"$L${r}"; return SC[name]
S=lambda n:SC[n]
sc("marge",f"=MAX(0,N({COq}$D$6))"); sc("cotemin",f"=MAX(1.01,N({COq}$D$7))"); sc("minN",f"=MAX(1,N({COq}$D$8))")
sc("pmax",f"=1/((1+{S('marge')})*{S('cotemin')})"); sc("fmax",f"={CALINV(S('pmax'))}")
sc("thrP",f"=N({COq}$O$6)"); sc("thrR",f"=N({COq}$O$7)"); sc("thrA",f"=N({COq}$O$8)"); sc("thrF",f"=N({COq}$O$9)")
sc("idxFGA",f'=MATCH("FGA",{HDRNAMES},0)')
sc("m1",f"=IFERROR(MATCH({COq}$AE$2,$A$2:$A$17,0),0)")
wf(cp,"G2",f'=IF({S("m1")}=0,"",INDEX($B$2:$B$17,{S("m1")}))'); wf(cp,"G3",f'=IF({S("m1")}=0,"",INDEX($C$2:$C$17,{S("m1")}))')
sc("T1",f'=IF({S("m1")}=0,"",IF(OR({COq}$AE$3=$G$2,{COq}$AE$3=$G$3),{COq}$AE$3,$G$2))')
sc("cnt",f'=IF({S("T1")}="",0,MIN(20,COUNTIFS({LROW("A")},{S("T1")},{LROW("E")},1)))')
sc("start",f'=IFERROR(MATCH({S("T1")},{LROW("A")},0),1)')
for i in range(1,21): wf(cp,f"I{1+i}",f'=IF({i}>{S("cnt")},"",INDEX({LROW("B")},{S("start")}+{i}-1))')
sc("P1",f'=IF(COUNTIF($I$2:$I$21,{COq}$AE$4)>0,{COq}$AE$4,$I$2)')
sc("ID1",f'=IFERROR(INDEX({LROW("C")},{S("start")}-1+MATCH({S("P1")},$I$2:$I$21,0)),0)')
sc("S1",f'=IF(ISNUMBER(MATCH({COq}$AE$5,{LQ}$AA$1:$AH$1,0)),{COq}$AE$5,"PTS")')
sc("sidx",f'=MATCH({S("S1")},{HDRNAMES},0)'); sc("scol",f'=MATCH({S("S1")},{LQ}$AA$1:$AH$1,0)'); sc("pcount",f'=INDEX({LQ}$AA$2:$AH$2,{S("scol")})')
sc("Th",f'=IF(ISNUMBER({COq}$AE$6),{COq}$AE$6,"")')
sc("st1",f'=IFERROR(MATCH({S("ID1")},{rngH("E")},0),0)'); sc("n1",f'=IF({S("ID1")}=0,0,COUNTIF({rngH("E")},{S("ID1")}))')
a_,b_=f'{S("st1")}',f'{S("st1")}+{S("n1")}-1'; a10=f'{S("st1")}+{S("n1")}-MIN(10,{S("n1")})'
sc("freq1",f'=IF(OR({S("n1")}=0,{S("Th")}=""),"",COUNTIF({RNG(S("sidx"),a_,b_)},">="&{S("Th")})/{S("n1")})')
sc("f10_1",f'=IF(OR({S("n1")}=0,{S("Th")}=""),"",COUNTIF({RNG(S("sidx"),a10,b_)},">="&{S("Th")})/MIN(10,{S("n1")}))')
sc("thrIdx",f'=IFERROR(MATCH({S("Th")},INDEX({LQ}$AA$3:$AH$40,0,{S("scol")}),0),1)'); sc("first",f'=MAX(1,MIN({S("thrIdx")}-5,{S("pcount")}-15))')
sc("m3",f"=IFERROR(MATCH({COq}$AE$7,$A$2:$A$17,0),0)")
# ------------------------------------------------------------------ matrice des candidats (320 joueurs de la nuit : 16 matchs x 2 équipes x 10 joueurs)
R0=30; NS=320
cp.write(26,13,"Colonne de la statistique dans HISTORIQUE :",f_txt)
G={k:CN(14+8*i) for i,k in enumerate(["N0","T","f","f10","sc"])}          # O, W, AE, AM, AU
for s,st_ in enumerate(ST8):
    wf(cp,f"{CN(14+s)}28",f'=MATCH("{st_}",{HDRNAMES},0)')
    for g_,lab in(("N0","N0 "),("T","Seuil "),("f","% saison "),("f10","% 10 d. "),("sc","")): cp.write(28,14+8*["N0","T","f","f10","sc"].index(g_)+s,lab+st_ if g_!="sc" else st_,f_h)
hd=["Slot","Match n°","Côté (0=dom.)","Rang joueur","Équipe","Abr.","Adversaire","Abr. adv.","Joueur","ID","Ligne HIST.","Matchs","Statut officiel","Match"]
for c,h in enumerate(hd): cp.write(28,c,h,f_h)
for c,h in enumerate(["Meilleur score","Idx stat","Clé nuit","Rang nuit","Clé match","Rang match","Stat","Seuil","% saison","% 10 d."]): cp.write(28,54+c,h,f_h)
for j in range(1,NS+1):
    x=R0-1+j; m=(j-1)//20+1; side=((j-1)%20)//10; r=(j-1)%10+1
    cn,co=("C","H") if side==0 else ("H","C"); ab,ao=("Q","R") if side==0 else ("R","Q")
    cp.write_number(x-1,0,j); cp.write_number(x-1,1,m); cp.write_number(x-1,2,side); cp.write_number(x-1,3,r)
    wf(cp,f"E{x}",f'=IFERROR(IF({m}>{N_}$C$6,"",INDEX({N_}${cn}$10:${cn}$25,{m})),"")'); wf(cp,f"F{x}",f'=IF(E{x}="","",INDEX({N_}${ab}$10:${ab}$25,{m}))')
    wf(cp,f"G{x}",f'=IF(E{x}="","",INDEX({N_}${co}$10:${co}$25,{m}))'); wf(cp,f"H{x}",f'=IF(E{x}="","",INDEX({N_}${ao}$10:${ao}$25,{m}))')
    wf(cp,f"I{x}",f'=IF(E{x}="","",IF({r}>MIN(10,COUNTIFS({LROW("A")},E{x},{LROW("F")},1)),"",INDEX({LROW("B")},MATCH(E{x},{LROW("A")},0)+{r}-1)))')
    wf(cp,f"J{x}",f'=IF(I{x}="","",INDEX({LROW("C")},MATCH(E{x},{LROW("A")},0)+{r}-1))')
    wf(cp,f"K{x}",f'=IF(J{x}="","",IFERROR(MATCH(J{x},{rngH("E")},0),0))'); wf(cp,f"L{x}",f'=IF(J{x}="","",COUNTIF({rngH("E")},J{x}))')
    wf(cp,f"M{x}",f'=IF(I{x}="","",IFERROR(INDEX({ABq}$F$5:$F$504,MATCH(I{x},{ABq}$C$5:$C$504,0)),""))')
    wf(cp,f"N{x}",f'=IF(I{x}="","",INDEX($D$2:$D$17,{m})&" – "&INDEX($E$2:$E$17,{m}))')
    for s,st_ in enumerate(ST8):
        cN,cT,cF,c10,cS=(CN(14+8*i+s) for i in range(5)); ix=f"${CN(14+s)}$28"
        full=RNG(ix,f"$K{x}",f"$K{x}+$L{x}-1"); last=RNG(ix,f"$K{x}+$L{x}-MIN(10,$L{x})",f"$K{x}+$L{x}-1")
        kk=f"MAX(0,INT(($L{x}+2)*{S('fmax')}-1+0.000000001))"
        wf(cp,f"{cN}{x}",f'=IF(OR($J{x}="",$L{x}="",N($L{x})<{S("minN")},N($K{x})=0,$M{x}="Absent (Out)"),"",IF({kk}>=$L{x},0,LARGE({full},{kk}+1)+1))')
        lst=f"{LQ}${CN(26+s)}$3:${CN(26+s)}${2+len(THR_P[st_])}"
        wf(cp,f"{cT}{x}",f'=IF({cN}{x}="","",IF(COUNTIF({lst},">="&{cN}{x})=0,"",INDEX({lst},COUNTIF({lst},"<"&{cN}{x})+1)))')
        wf(cp,f"{cF}{x}",f'=IF({cT}{x}="","",COUNTIF({full},">="&{cT}{x})/$L{x})')
        wf(cp,f"{c10}{x}",f'=IF({cT}{x}="","",COUNTIF({last},">="&{cT}{x})/MIN(10,$L{x}))')
        wf(cp,f"{cS}{x}",f'=IF({cF}{x}="","",IF({cF}{x}<0.04,"",{cF}{x}*1000000+{c10}{x}*1000+$L{x}/100))')
    sA,sZ=CN(46),CN(53)
    wf(cp,f"BC{x}",f'=IF(COUNT({sA}{x}:{sZ}{x})=0,"",MAX({sA}{x}:{sZ}{x}))'); wf(cp,f"BD{x}",f'=IF(BC{x}="","",MATCH(BC{x},{sA}{x}:{sZ}{x},0))')
    wf(cp,f"BE{x}",f'=IF(BC{x}="","",BC{x}+(1000-A{x})/1000000)'); wf(cp,f"BF{x}",f'=IF(BE{x}="","",RANK(BE{x},$BE${R0}:$BE${R0+NS-1}))')
    wf(cp,f"BG{x}",f'=IF(AND(BE{x}<>"",{S("m3")}>0,B{x}={S("m3")}),BE{x},"")'); wf(cp,f"BH{x}",f'=IF(BG{x}="","",RANK(BG{x},$BG${R0}:$BG${R0+NS-1}))')
    wf(cp,f"BI{x}",f'=IF(BD{x}="","",INDEX(${sA}$29:${sZ}$29,BD{x}))'); wf(cp,f"BJ{x}",f'=IF(BD{x}="","",INDEX({CN(22)}{x}:{CN(29)}{x},BD{x}))')
    wf(cp,f"BK{x}",f'=IF(BD{x}="","",INDEX({CN(30)}{x}:{CN(37)}{x},BD{x}))'); wf(cp,f"BL{x}",f'=IF(BD{x}="","",INDEX({CN(38)}{x}:{CN(45)}{x},BD{x}))')
RE=R0+NS-1
# ------------------------------------------------------------------ défense adverse : moyenne concédée et rang (30 équipes)
cp.write(356,0,"Défense adverse (saison régulière 2026-27) : moyenne concédée ; rang 1 = concède le moins, 30 = concède le plus",f_b)
for s,st_ in enumerate(ST8): cp.write(357,2+s,LBL[st_],f_txt); cp.write(358,2+s,st_,f_h); cp.write(358,10+s,st_,f_h)
cp.write(358,0,"Abr.",f_h); cp.write(358,1,"Équipe",f_h)
for i in range(30):
    x=360+i; wf(cp,f"A{x}",f'={LQ}$G${2+i}'); wf(cp,f"B{x}",f'={LQ}$H${2+i}')
    for s,st_ in enumerate(ST8):
        c=CN(2+s); k=CN(10+s)
        wf(cp,f"{c}{x}",f'=IFERROR(AVERAGEIFS({eqc(st_+" conc.")},{eqc("Équipe")},$A{x},{eqc("Saison")},{SEAS},{eqc("Compétition")},"Saison régulière"),"")')
        wf(cp,f"{k}{x}",f'=IF({c}{x}="","",RANK({c}{x},{c}$360:{c}$389,1))')
# ------------------------------------------------------------------ absents officiels : rôle du joueur (gros marqueur, etc.)
cp.write(397,0,"Absents officiels : rôle du joueur (moyennes 2026-27 comparées aux seuils réglés dans COTES ET SEUILS)",f_b)
for c,h in enumerate(["Équipe","Joueur","Statut","ID","Ligne","Matchs","PTS moy.","REB moy.","AST moy.","FGA moy.","Rôles","Actif","Abr."]): cp.write(398,c,h,f_h)
ixP,ixR,ixA=f"${CN(14)}$28",f"${CN(15)}$28",f"${CN(16)}$28"
for i in range(500):
    x=400+i; r=5+i
    wf(cp,f"A{x}",f'=IF({ABq}$B${r}="","",{ABq}$B${r})'); wf(cp,f"B{x}",f'=IF(A{x}="","",{ABq}$C${r})'); wf(cp,f"C{x}",f'=IF(A{x}="","",{ABq}$F${r})')
    wf(cp,f"D{x}",f'=IF(B{x}="","",IFERROR(INDEX({LROW("C")},MATCH(B{x},{LROW("B")},0)),0))')
    wf(cp,f"E{x}",f'=IF(OR(D{x}="",N(D{x})=0),"",IFERROR(MATCH(D{x},{rngH("E")},0),0))'); wf(cp,f"F{x}",f'=IF(OR(E{x}="",N(E{x})=0),"",COUNTIF({rngH("E")},D{x}))')
    for c,ix in(("G",ixP),("H",ixR),("I",ixA),("J",S("idxFGA"))):
        wf(cp,f"{c}{x}",f'=IF(F{x}="","",AVERAGE({RNG(ix,f"E{x}",f"E{x}+F{x}-1")}))')
    wf(cp,f"K{x}",f'=IF(F{x}="","",IF(F{x}<5,"",_xlfn.TEXTJOIN(", ",TRUE,IF(G{x}>={S("thrP")},"gros marqueur",""),IF(H{x}>={S("thrR")},"gros rebondeur",""),IF(I{x}>={S("thrA")},"gros passeur",""),IF(J{x}>={S("thrF")},"beaucoup de tirs",""))))')
    wf(cp,f"L{x}",f'=IF(K{x}="",0,IF(OR(C{x}="Absent (Out)",C{x}="Très incertain (Doubtful)"),1,0))')
    wf(cp,f"M{x}",f'=IF(A{x}="","",IFERROR(INDEX({LQ}$G$2:$G$31,MATCH(A{x},{LQ}$H$2:$H$31,0)),""))')

# ====================================================================== ONGLET COTES ET SEUILS
# Mise en page : gauche (B:J) réglages puis combinés A et B ; droite (L:T) seuils « joueur majeur » puis top 15 de la soirée.
ws=wsCO; ws.hide_gridlines(2); ws.set_tab_color("#E65100")
for _c,_w in ((0,2),(1,6),(2,22),(3,14),(4,14),(5,10),(6,10),(7,10),(8,10),(9,36),(10,2),(11,5),(12,20),(13,15),(14,10),(15,8),(16,8),(17,8),(18,7),(19,36)): ws.set_column(_c,_c,_w)
ws.set_column(22,32,9,None,{"hidden":True})
f_in_p=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,num_format="0%",align="center")
f_in_n=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,num_format="0.00",align="center")
f_in_i=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,num_format="0",align="center")
f_in_t=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True)
f_nt=F(italic=True,font_color="#555555",font_size=9,text_wrap=True,valign="vcenter")
f_big=F(bold=True,font_size=12,font_color=NAVY,border=1,border_color=LG,align="center",num_format="0.00")
f_bigp=F(bold=True,font_size=12,font_color=NAVY,border=1,border_color=LG,align="center",num_format="0%")
f_lft=F(border=1,border_color=LG,text_wrap=True,valign="vcenter"); f_cod=F(border=1,border_color=LG,align="center",num_format="0.00")
f_ctr=F(border=1,border_color=LG,align="center"); f_pcc=F(border=1,border_color=LG,align="center",num_format="0%")
f_lbm=F(bold=True,bg_color=GRY,border=1,border_color=LG,valign="vcenter",text_wrap=True)
HD=["Rang","Joueur","Pari","Match","% saison","% 10 derniers","Cote estimée","Matchs","Points d'attention"]
ws.set_row(1,30); ws.merge_range(1,1,1,19,"COTES ET SEUILS — estimer une cote à partir de l'historique, et repérer les paris les plus réguliers de la soirée",f_t)
ws.set_row(2,44); ws.merge_range(2,1,2,19,"Toutes les cotes de cet onglet sont des ESTIMATIONS calculées à partir de la fréquence historique 2026-27 (saison régulière) : ce ne sont pas les cotes de Winamax, Betclic ou d'un autre bookmaker, et une fréquence passée n'est pas une probabilité. Comparez toujours à la cote réellement proposée.",f_warn)
def barL(r,t): ws.merge_range(r,1,r,9,t,f_sec)
def barL2(r,t):
    # barre de titre + interrupteur Oui / Non (J) : « Non » masque le contenu du bloc
    ws.merge_range(r,1,r,7,"",f_sec); wf(ws,f"B{r+1}",f'="{t}"&IF($J${r+1}="Non","  (désactivé)","")',f_sec)
    ws.write(r,8,"Afficher :",F(bold=True,font_color="#FFFFFF",bg_color=NAVY,align="right"))
    ws.write_string(r,9,"Oui",F(bold=True,bg_color="#FFF6D6",border=1,border_color="#C9A400",align="center"))
    ws.data_validation(r,9,r,9,{"validate":"list","source":["Oui","Non"],"input_title":"Afficher ce combiné","input_message":"Non = le bloc est masqué (la place reste réservée)."})
def barR(r,t): ws.merge_range(r,11,r,19,t,f_sec)
def inp(r,label,val,fmt,note=None,col2=3):
    ws.merge_range(r,1,r,2,label,f_lbm)
    isf=isinstance(val,str) and val.startswith("=")
    if col2>3: ws.merge_range(r,3,r,col2,"" if (isf or not isinstance(val,str)) else val,fmt)
    if isf: ws.write_formula(r,3,val,fmt)
    elif not isinstance(val,str): ws.write_number(r,3,val,fmt)
    elif col2<=3: ws.write_string(r,3,val,fmt)
    if note: ws.merge_range(r,col2+1,r,9,note,f_nt)
barL(4,"RÉGLAGES COMMUNS (cases jaunes)")
inp(5,"Marge supplémentaire",0.0,f_in_p,"Les cotes estimées sont calées sur 321 vraies cotes Winamax et incluent déjà leur marge. Cette case en ajoute une en plus (0 par défaut).")
inp(6,"Cote minimum (estimée)",1.30,f_in_n,"Top 15 et combinés : seules les lignes dont la cote estimée atteint ce minimum sont retenues.")
inp(7,"Échantillon min. (matchs)",8,f_in_i,f"En dessous, un joueur n'est pas retenu. Seuls les joueurs à {MIN_MPG_PARIS} min de moyenne ou plus sont proposés (réglable dans cfg.py).")
for _r in (5,6,7): ws.set_row(_r,26)
ws.data_validation(5,3,5,3,{"validate":"decimal","criteria":"between","minimum":0,"maximum":1})
# seuils « joueur majeur » : coin droit, à la hauteur des réglages
barR(4,"SEUILS « JOUEUR MAJEUR » (moyennes 2026-27)")
for _i,(_lab,_v) in enumerate((("Gros marqueur : points ≥",18),("Gros rebondeur : rebonds ≥",8),("Gros passeur : passes ≥",5),("Beaucoup de tirs : tirs tentés ≥",14))):
    ws.merge_range(5+_i,11,5+_i,13,_lab,f_lbm); ws.write_number(5+_i,14,_v,f_in_i)
ws.merge_range(5,15,8,19,"Servent à signaler une absence importante (mention « joueur majeur absent ») dans les tops. Seuls les absents Out ou Doubtful sont signalés.",f_nt)
ws.set_row(8,18); ws.set_row(9,6)
# anciennes cases du calculateur de cote (retiré de cet onglet, présent dans CALCULATEUR) : valeurs fixes cachées pour les aides
wf(ws,"AE2",f"={CPq}$A$2"); wf(ws,"AE3",f"={CPq}$G$2"); wf(ws,"AE4",f"={CPq}$I$2"); ws.write_string(4,30,"PTS"); ws.write_number(5,30,20); wf(ws,"AE7",f"={CPq}$A$2")
cpS=lambda n:f"{CPq}{S(n)}"
def top_table(r0,nrow,rankcol,title_txt):
    ws.write_row(r0,11,HD,f_h); ws.set_row(r0,30)
    for k in range(1,nrow+1):
        x=r0+1+k; ws.set_row(x-1,26)
        wf(ws,f"W{x}",f'=IFERROR(MATCH({k},{CPq}${rankcol}${R0}:${rankcol}${RE},0),"")')
        g=lambda col:f'INDEX({CPq}${col}${R0}:${col}${RE},$W{x})'
        wf(ws,f"L{x}",f'=IF($W{x}="","",{k})',f_ctr); wf(ws,f"M{x}",f'=IF($W{x}="","",{g("I")})',f_lft)
        wf(ws,f"N{x}",f'=IF($W{x}="","","+"&SUBSTITUTE(({g("BJ")}-0.5)&"",".",",")&" "&{g("BI")}&" (≥"&{g("BJ")}&")")',f_ctr); wf(ws,f"O{x}",f'=IF($W{x}="","",{g("N")})',f_ctr)
        wf(ws,f"P{x}",f'=IF($W{x}="","",{g("BK")})',f_pcc); wf(ws,f"Q{x}",f'=IF($W{x}="","",{g("BL")})',f_pcc)
        wf(ws,f"R{x}",f'=IF($W{x}="","",MAX(1.01,1/({CALP(f"P{x}",g("L"))}*(1+{cpS("marge")}))))',f_cod); wf(ws,f"S{x}",f'=IF($W{x}="","",{g("L")})',f_ctr)
        # morceaux du texte d'attention (colonnes masquées X, Y, Z, AA)
        rk=f'INDEX({CPq}$K$360:$R$389,MATCH({g("H")},{CPq}$A$360:$A$389,0),MATCH({g("BI")},{CPq}$K$359:$R$359,0))'
        wf(ws,f"X{x}",f'=IF($W{x}="","",IFERROR("Déf. adverse : "&{rk}&"e/"&COUNT({CPq}$C$360:$C$389)&IF({rk}<=8," (solide)",IF({rk}>=23," (perméable)",""))&" aux "&INDEX({CPq}$C$358:$J$358,MATCH({g("BI")},{CPq}$K$359:$R$359,0)),""))')
        wf(ws,f"Y{x}",f'=IF($W{x}="","",IF(OR({g("M")}="",{g("M")}="Disponible (Available)",{g("M")}="Probable"),"","Statut : "&{g("M")}))')
        ws.write_array_formula(f"Z{x}:Z{x}",f'{{=IF($W{x}="","",_xlfn.TEXTJOIN(", ",TRUE,IF(({CPq}$L$400:$L$899=1)*((({CPq}$A$400:$A$899={g("E")})+({CPq}$A$400:$A$899={g("G")}))>0)*({CPq}$B$400:$B$899<>{g("I")}),"Absent : "&{CPq}$B$400:$B$899&" ("&{CPq}$K$400:$K$899&", "&{CPq}$M$400:$M$899&")","")))}}')
        wf(ws,f"AA{x}",f'=IF($W{x}="","",IF(N({g("L")})<15,"Échantillon : "&{g("L")}&" matchs",""))')
        wf(ws,f"T{x}",f'=IF($W{x}="","",_xlfn.TEXTJOIN(" · ",TRUE,X{x},Y{x},Z{x},AA{x}))',f_lft)
    pct_cf(ws,f"P{r0+2}:Q{r0+1+nrow}")
# ---- top 15 de la soirée (zone de droite)
barR(10,"TOP 15 DES PARIS LES PLUS RÉGULIERS DE LA SOIRÉE (un pari par joueur)")
ws.merge_range(11,11,11,19,"",f_nt); wf(ws,"L12",f'="Pour chaque joueur : le palier le plus fréquent dont la cote estimée reste au moins égale à "&TEXT({cpS("cotemin")},"0.00")&". Classement : % saison, puis % 10 derniers, puis nombre de matchs. Joueurs Out exclus. Pour un seul match : onglet ANALYSE DU MATCH."',f_nt)
ws.set_row(11,30)
top_table(12,15,"BF","")
ws.merge_range(28,11,28,19,"Aucune donnée n'est inventée. Absences = rapport officiel NBA lu à la dernière actualisation (peut avoir changé). Défense adverse : rang de l'adversaire sur la statistique concédée (1 = concède le moins).",f_nt); ws.set_row(28,26)
# Les anciens tableaux 1 (calculateur de cote) et 3 (top 10 d'un match) sont supprimés de cet onglet : ils sont dans CALCULATEUR et ANALYSE DU MATCH.
# colonne N0 de la mise en page : les anciennes valeurs « Table 3 » (rang BH) restent calculées dans CALCUL PARIS mais ne sont plus affichées.

# ------------------------------------------------------------------ TABLEAU 4 : combiné (« my match ») — estimation
_r2=[1]
def sc2(name,formula):
    _r2[0]+=1; r_=_r2[0]; cp.write(r_-1,68,name,f_txt); wf(cp,f"BR{r_}",formula); SC[name]=f"$BR${r_}"; return SC[name]
_gg=H.groupby("id").MIN.agg(["size","mean"]); _ok=_gg[(_gg["size"]>=MIN_MATCHS_JOUEUR)&(_gg["mean"]>=MIN_MPG_PARIS)].index
_tm=H.sort_values("date").groupby("id").equipe.last(); _pn=PL.set_index("id").joueur
_lst=sorted([(f"{_pn.get(i,i)} ({_tm.get(i,'')})",int(i)) for i in _ok])
cp.write(0,65,"Joueurs (combiné)",f_b); cp.write(0,66,"ID",f_b)
for k_,(lab_,id_) in enumerate(_lst): cp.write(1+k_,65,lab_); cp.write(1+k_,66,id_)
NL=max(1,len(_lst)); LABL=f"{CPq}$BN$2:$BN${1+NL}"; IDL=f"{CPq}$BO$2:$BO${1+NL}"
barL2(10,"COMBINÉ A — JE COMPOSE MON COMBINÉ")
ws.set_row(11,30); ws.merge_range(11,1,11,9,"Jusqu'à 4 sélections (joueur, statistique, seuil). Cote globale ESTIMÉE de deux façons : produit des cotes (paris supposés indépendants) et fréquence observée sur les matchs où tous ont joué (plus fiable si l'échantillon suffit). Pas des cotes de bookmaker.",f_nt)
for c_,t_ in zip((1,4,5,6,7,8,9),("Joueur (choisir dans la liste)","Stat.","Seuil (+)","% saison","Matchs","Cote estimée","Remarque")):
    if c_==1: ws.merge_range(12,1,12,3,t_,f_lbm)
    else: ws.write(12,c_,t_,f_lbm)
LEGS=[]
for j in range(4):
    r=13+j; ex=r+1   # r = index 0-based, ex = numéro de ligne Excel
    ws.merge_range(r,1,r,3,"",f_in_t); ws.write_string(r,1,(_lst[0][0] if (j==0 and _lst) else ""),f_in_t)
    ws.data_validation(r,1,r,1,{"validate":"list","source":f"={LABL}","error_type":"warning"})
    ws.write_string(r,4,"PTS" if j==0 else "",f_in_t); ws.data_validation(r,4,r,4,{"validate":"list","source":f"={LQ}$Y$2:$Y$9","ignore_blank":True})
    if j==0: ws.write_number(r,5,15,f_in_i)
    else: ws.write_blank(r,5,None,f_in_i)
    idj=sc2(f"cid{j}",f'=IFERROR(INDEX({IDL},MATCH({COq}$B{ex},{LABL},0)),-1)')
    stj=sc2(f"cst{j}",f'=IF(ISNUMBER(MATCH({COq}$E{ex},{LQ}$AA$1:$AH$1,0)),{COq}$E{ex},"PTS")')
    sxj=sc2(f"csx{j}",f'=MATCH({S(f"cst{j}")},{HDRNAMES},0)')
    thj=sc2(f"cth{j}",f'=IF(ISNUMBER({COq}$F{ex}),{COq}$F{ex},999)')
    sj=sc2(f"cs{j}",f'=IF({S(f"cid{j}")}=-1,0,IFERROR(MATCH({S(f"cid{j}")},{rngH("E")},0),0))')
    nj=sc2(f"cn{j}",f'=IF({S(f"cid{j}")}=-1,0,COUNTIF({rngH("E")},{S(f"cid{j}")}))')
    aj=sc2(f"ca{j}",f'=IF(AND({S(f"cn{j}")}>0,{S(f"cth{j}")}<999),1,0)')
    ij=sc2(f"cie{j}",f'=IF({S(f"ca{j}")}=1,{S(f"cid{j}")},-1)')
    fj=sc2(f"cf{j}",f'=IF({S(f"ca{j}")}=1,COUNTIF({RNG(S(f"csx{j}"),S(f"cs{j}"),f"{S(f"cs{j}")}+{S(f"cn{j}")}-1")},">="&{S(f"cth{j}")})/{S(f"cn{j}")},"")')
    wf(ws,f"G{ex}",f'=IF({CPq}{S(f"ca{j}")}=1,{CPq}{S(f"cf{j}")},"")',f_pcc)
    wf(ws,f"H{ex}",f'=IF({CPq}{S(f"ca{j}")}=1,ROUND({CPq}{S(f"cf{j}")}*{CPq}{S(f"cn{j}")},0)&" / "&{CPq}{S(f"cn{j}")},"")',f_ctr)
    wf(ws,f"I{ex}",f'=IF({CPq}{S(f"ca{j}")}=1,MAX(1.01,1/({CALP(CPq+S(f"cf{j}"),CPq+S(f"cn{j}"))}*(1+{cpS("marge")}))),"")',f_cod)
    wf(ws,f"J{ex}",f'=IF({CPq}{S(f"ca{j}")}=1,IF(AND({CPq}{S(f"cf{j}")}=0),"Jamais atteint cette saison",IF({CPq}{S(f"cn{j}")}<{cpS("minN")},"Échantillon court","")),IF(AND({COq}$B{ex}<>"",{CPq}{S(f"cid{j}")}=-1),"Joueur introuvable : choisir dans la liste",""))',f_lft)
    LEGS.append(j)
C0=lambda j,n: f"{CPq}{S(f'{n}{j}')}"
dat1=RNG("1",S("cs0"),f"{S('cs0')}+{S('cn0')}-1"); st1=RNG(S("csx0"),S("cs0"),f"{S('cs0')}+{S('cn0')}-1")
idc=rngH("E"); dc=rngH("A")
def termc(j,hit):
    ie=S(f"cie{j}")
    cr=f'COUNTIFS({idc},{ie},{dc},{dat1}' + (f',INDEX({fH2},0,{S(f"csx{j}")}),">="&{S(f"cth{j}")}' if hit else '') + ')'
    return f"((({ie}=-1)+({cr}>0))>0)"
common="SUMPRODUCT("+"*".join(termc(j,False) for j in (1,2,3))+")"
hits="SUMPRODUCT(("+st1+">="+S("cth0")+")*"+"*".join(termc(j,True) for j in (1,2,3))+")"
def sc_arr(name,label,formula):
    _r2[0]+=1; r_=_r2[0]; cp.write(r_-1,68,label,f_txt); cp.write_array_formula(f"BR{r_}:BR{r_}","{="+formula+"}"); SC[name]=f"$BR${r_}"
sc_arr("ncom","matchs en commun",f"IF({S('ca0')}=1,{common},0)")
sc_arr("nhit","matchs où tout est atteint",f"IF({S('ca0')}=1,{hits},0)")
X=lambda n: f"{CPq}{SC[n]}"
prodf="*".join(f"IF({X(f'ca{j}')}=1,{X(f'cf{j}')},1)" for j in range(4))
prodo="*".join(f"IF({X(f'ca{j}')}=1,MAX(1.01,1/({CALP(X(f'cf{j}'),X(f'cn{j}'))}*(1+{cpS('marge')}))),1)" for j in range(4))
actif="("+"+".join(X(f"ca{j}") for j in range(4))+")"
ws.merge_range(17,1,17,3,"Cote estimée en multipliant les cotes (paris indépendants)",f_lbm); wf(ws,"E18",f'=IF({actif}>=1,{prodo},"")',f_cod)
ws.merge_range(18,1,18,3,"Fréquence si les paris étaient indépendants",f_lbm); wf(ws,"E19",f'=IF({actif}>=1,{prodf},"")',f_pcc)
ws.merge_range(19,1,19,3,"Matchs où tous les joueurs ont joué",f_lbm); wf(ws,"E20",f'={X("ncom")}',f_ctr)
ws.merge_range(20,1,20,3,"… dont tous les seuils atteints",f_lbm); wf(ws,"E21",f'={X("nhit")}',f_ctr); wf(ws,"F21",f'=IF(E20>0,E21/E20,"")',f_pcc)
ws.merge_range(21,1,21,3,"Cote estimée d'après la fréquence observée ensemble",f_lbm); wf(ws,"E22",f'=IF(AND(E20>0,E21>0),MAX(1.01,1/({CALP("E21/E20","E20")}*(1+{cpS("marge")}))),"")',f_cod)
ws.merge_range(22,1,22,9,"",f_lft)
msg=("IF("+X("ca0")+"<>1,\"Remplissez d'abord la sélection 1 (joueur, statistique et seuil).\","
     "IF("+actif+"<2,\"Ajoutez une 2e sélection pour obtenir un combiné.\","
     "IF(E20<"+cpS("minN")+",\"Échantillon trop court (\"&E20&\" match(s) en commun, minimum \"&"+cpS("minN")+"&\") : la cote observée ensemble n'est pas fiable. \",\"\")"
     "&IF(AND(E20>0,E19<>\"\"),IF(E21/E20>E19*1.05,\"Ces paris arrivent plutôt ensemble : le produit des cotes sous-estime la fréquence réelle.\","
     "IF(E21/E20<E19*0.95,\"Ces paris s'excluent plutôt : le produit des cotes surestime la fréquence réelle.\",\"Fréquence observée proche du cas indépendant.\")),\"\")))")
wf(ws,"B23","="+msg,f_lft)
ws.set_row(22,26)
# ------------------------------------------------------------------ TABLEAU 5 : top safe en combiné (recherche automatique selon la cote cherchée)
barL2(24,"COMBINÉ B — LE CLASSEUR CHERCHE UN COMBINÉ POUR UNE COTE TOTALE")
ws.set_row(25,30); ws.merge_range(25,1,25,9,"Cote TOTALE visée et 1, 2 ou 3 joueurs : le classeur teste chaque joueur seul, toutes les paires ou tous les trios parmi les 12 sélections les plus solides de la nuit (hors Out). Même équipe : fréquence observée ensemble ; équipes différentes : produit des fréquences. Cotes ESTIMÉES.",f_nt)
inp(26,"Cote totale recherchée",2.00,f_in_n,"Le combiné affiché a une cote estimée comprise entre cette cote et cette cote × 1,35.")
inp(27,"Nombre de joueurs (1, 2 ou 3)",2,f_in_i,"1 = un seul joueur (pari simple) ; un combiné de 3 joueurs est bien plus risqué qu'un combiné de 2.")
ws.data_validation(27,3,27,3,{"validate":"list","source":[1,2,3]})
inp(28,"Match (vide = soirée)","",f_in_t,"Optionnel : limiter la recherche à un match de la nuit.",col2=5)
ws.data_validation(28,3,28,3,{"validate":"list","source":f"=OFFSET({CPq}$A$2,0,0,MAX(1,{N_}$C$6),1)","ignore_blank":True})
sc2("t5",f"=MAX(1.01,N({COq}$D$27))"); sc2("k5",f"=IF(N({COq}$D$28)=3,3,IF(N({COq}$D$28)=1,1,2))"); sc2("m5",f'=IF(LEN({COq}$D$29)=0,0,IFERROR(MATCH({COq}$D$29,$A$2:$A$17,0),0))')
sc2("p5",f"=(1/({S('t5')}*(1+{S('marge')})))^(1/{S('k5')})"); sc2("fl5",f"={CALINV(S('p5'))}")
# --- matrice des sélections candidates (mêmes 320 emplacements) : seuil le plus fréquent dont la fréquence reste <= fl5
NB=lambda s:CN(80+s); TB=lambda s:CN(88+s); FB=lambda s:CN(96+s); SB=lambda s:CN(104+s)
for s,st_ in enumerate(ST8):
    cp.write(28,80+s,"N0 "+st_,f_h); cp.write(28,88+s,"Seuil "+st_,f_h); cp.write(28,96+s,"% saison "+st_,f_h); cp.write(28,104+s,"Score "+st_,f_h)
for c_,h_ in enumerate(["Meilleur score T5","Idx stat T5","Clé T5","Clé périmètre T5","Rang T5"]): cp.write(28,112+c_,h_,f_h)
for j in range(1,NS+1):
    x=R0-1+j
    for s,st_ in enumerate(ST8):
        ix=f"${CN(14+s)}$28"; full=RNG(ix,f"$K{x}",f"$K{x}+$L{x}-1"); kk=f"INT($L{x}*{S('fl5')}+0.000000001)"
        wf(cp,f"{NB(s)}{x}",f'=IF(OR($J{x}="",$L{x}="",N($L{x})<{S("minN")},N($K{x})=0,$M{x}="Absent (Out)"),"",IF({kk}>=$L{x},0,LARGE({full},{kk}+1)+1))')
        lst=f"{LQ}${CN(26+s)}$3:${CN(26+s)}${2+len(THR_P[st_])}"
        wf(cp,f"{TB(s)}{x}",f'=IF({NB(s)}{x}="","",IF(COUNTIF({lst},">="&{NB(s)}{x})=0,"",INDEX({lst},COUNTIF({lst},"<"&{NB(s)}{x})+1)))')
        wf(cp,f"{FB(s)}{x}",f'=IF({TB(s)}{x}="","",COUNTIF({full},">="&{TB(s)}{x})/$L{x})')
        wf(cp,f"{SB(s)}{x}",f'=IF({FB(s)}{x}="","",IF({FB(s)}{x}<0.5,"",{FB(s)}{x}-1.64*SQRT({FB(s)}{x}*(1-{FB(s)}{x})/$L{x})))')
    a_,z_=SB(0),SB(7)
    wf(cp,f"{CN(112)}{x}",f'=IF(COUNT({a_}{x}:{z_}{x})=0,"",MAX({a_}{x}:{z_}{x}))'); wf(cp,f"{CN(113)}{x}",f'=IF({CN(112)}{x}="","",MATCH({CN(112)}{x},{a_}{x}:{z_}{x},0))')
    wf(cp,f"{CN(114)}{x}",f'=IF({CN(112)}{x}="","",{CN(112)}{x}+(1000-A{x})/1000000)')
    wf(cp,f"{CN(115)}{x}",f'=IF(AND({CN(114)}{x}<>"",OR({S("m5")}=0,B{x}={S("m5")})),{CN(114)}{x},"")')
    wf(cp,f"{CN(116)}{x}",f'=IF({CN(115)}{x}="","",RANK({CN(115)}{x},${CN(115)}${R0}:${CN(115)}${RE}))')
# --- les 12 meilleures sélections
NLG=12; LGc=lambda f_,k:f"${CN(120+f_)}${29+k}"
for c_,h_ in enumerate(["Rang","Slot","ID","Joueur","Équipe","Abr.","Idx stat","Stat","Col. HIST","Seuil","% saison","Matchs","Ligne HIST.","Libellé","Valide"]): cp.write(28,120+c_,h_,f_h)
rkR=f"${CN(116)}${R0}:${CN(116)}${RE}"; col=lambda c_:f"${c_}${R0}:${c_}${RE}"
blk=lambda f_:f"${f_(0)}${R0}:${f_(7)}${RE}"
for k in range(1,NLG+1):
    x=29+k; sl=LGc(1,k)
    cp.write_number(x-1,120,k)
    wf(cp,f"{CN(121)}{x}",f'=IFERROR(MATCH({k},{rkR},0),0)')
    wf(cp,f"{CN(122)}{x}",f'=IF({sl}=0,"",INDEX({col("J")},{sl}))'); wf(cp,f"{CN(123)}{x}",f'=IF({sl}=0,"",INDEX({col("I")},{sl}))')
    wf(cp,f"{CN(124)}{x}",f'=IF({sl}=0,"",INDEX({col("E")},{sl}))'); wf(cp,f"{CN(125)}{x}",f'=IF({sl}=0,"",INDEX({col("F")},{sl}))')
    wf(cp,f"{CN(126)}{x}",f'=IF({sl}=0,"",INDEX({col(CN(113))},{sl}))')
    wf(cp,f"{CN(127)}{x}",f'=IF({sl}=0,"",INDEX({LQ}$AA$1:$AH$1,{LGc(6,k)}))')
    wf(cp,f"{CN(128)}{x}",f'=IF({sl}=0,"",INDEX(${CN(14)}$28:${CN(21)}$28,{LGc(6,k)}))')
    wf(cp,f"{CN(129)}{x}",f'=IF({sl}=0,"",INDEX({blk(TB)},{sl},{LGc(6,k)}))'); wf(cp,f"{CN(130)}{x}",f'=IF({sl}=0,"",INDEX({blk(FB)},{sl},{LGc(6,k)}))')
    wf(cp,f"{CN(131)}{x}",f'=IF({sl}=0,"",INDEX({col("L")},{sl}))'); wf(cp,f"{CN(132)}{x}",f'=IF({sl}=0,"",INDEX({col("K")},{sl}))')
    wf(cp,f"{CN(133)}{x}",f'=IF({sl}=0,"",{LGc(3,k)}&" +"&FIXED({LGc(9,k)}-0.5,1,TRUE)&" "&{LGc(7,k)})')
    wf(cp,f"{CN(134)}{x}",f'=IF({sl}=0,0,1)')
dts=lambda k:RNG("1",LGc(12,k),f"{LGc(12,k)}+{LGc(11,k)}-1"); sts=lambda k:RNG(LGc(8,k),LGc(12,k),f"{LGc(12,k)}+{LGc(11,k)}-1")
def comJ(i,j): return f"(COUNTIFS({idc},{LGc(2,j)},{dc},{dts(i)})>0)"
def hitJ(i,j): return f'(COUNTIFS({idc},{LGc(2,j)},{dc},{dts(i)},INDEX({fH2},0,{LGc(8,j)}),">="&{LGc(9,j)})>0)'
def arr5(addr,formula): cp.write_array_formula(f"{addr}:{addr}","{="+formula+"}")
import itertools
M_=S("marge"); T5=S("t5"); K5=S("k5"); MN=S("minN")
# --- paires
PRs={}; PA=lambda c_,p:f"${CN(140+c_)}${29+p}"
for c_,h_ in enumerate(["i","j","Valide","Même équipe","Matchs communs","Réussites","Fréq. conj.","Matchs min.","Cote est.","Fourchette basse","Retenu","Clé","Rang"]): cp.write(28,140+c_,h_,f_h)
for p,(i,j) in enumerate(itertools.combinations(range(1,NLG+1),2),1):
    x=29+p; PRs[(i,j)]=p; cp.write_number(x-1,140,i); cp.write_number(x-1,141,j)
    wf(cp,f"{CN(142)}{x}",f'={LGc(14,i)}*{LGc(14,j)}'); wf(cp,f"{CN(143)}{x}",f'=IF({PA(2,p)}=1,IF({LGc(4,i)}={LGc(4,j)},1,0),0)')
    arr5(f"{CN(144)}{x}",f'IF({PA(3,p)}=1,SUMPRODUCT(--{comJ(i,j)}),0)')
    arr5(f"{CN(145)}{x}",f'IF({PA(3,p)}=1,SUMPRODUCT(({sts(i)}>={LGc(9,i)})*{hitJ(i,j)}),0)')
    wf(cp,f"{CN(146)}{x}",f'=IF({PA(2,p)}=1,IF({PA(3,p)}=1,IF({PA(4,p)}>0,{PA(5,p)}/{PA(4,p)},""),{LGc(10,i)}*{LGc(10,j)}),"")')
    wf(cp,f"{CN(147)}{x}",f'=IF({PA(2,p)}=1,IF({PA(3,p)}=1,{PA(4,p)},MIN({LGc(11,i)},{LGc(11,j)})),"")')
    LO=lambda i:f"(1/{CALP(LGc(10,i),LGc(11,i))})"
    wf(cp,f"{CN(148)}{x}",f'=IF(N({PA(6,p)})>0,MAX(1.01,IFERROR(IF({PA(3,p)}=1,1/{CALP(PA(6,p),PA(7,p))},{LO(i)}*{LO(j)})/(1+{M_}),1.01)),"")')
    wf(cp,f"{CN(149)}{x}",f'=IF(N({PA(6,p)})>0,{PA(6,p)}-1.64*SQRT({PA(6,p)}*(1-{PA(6,p)})/MAX(1,{PA(7,p)})),"")')
    wf(cp,f"{CN(150)}{x}",f'=IF(AND({K5}=2,N({PA(6,p)})>0,N({PA(7,p)})>={MN},N({PA(8,p)})>={T5},N({PA(8,p)})<={T5}*1.35),1,0)')
    wf(cp,f"{CN(151)}{x}",f'=IF({PA(10,p)}=1,{PA(9,p)}+(1000-{p})/1000000,"")')
    wf(cp,f"{CN(152)}{x}",f'=IF({PA(11,p)}="","",RANK({PA(11,p)},${CN(151)}$30:${CN(151)}$95))')
# --- trios
TA=lambda c_,t:f"${CN(160+c_)}${29+t}"
for c_,h_ in enumerate(["i","j","k","Valide","Tous même équipe","Matchs communs","Réussites","Fréq. conj.","Matchs min.","Cote est.","Fourchette basse","Retenu","Clé","Rang"]): cp.write(28,160+c_,h_,f_h)
NT=len(list(itertools.combinations(range(1,NLG+1),3)))
for t,(i,j,k) in enumerate(itertools.combinations(range(1,NLG+1),3),1):
    x=29+t; cp.write_number(x-1,160,i); cp.write_number(x-1,161,j); cp.write_number(x-1,162,k)
    pij,pik,pjk=PRs[(i,j)],PRs[(i,k)],PRs[(j,k)]
    wf(cp,f"{CN(163)}{x}",f'={LGc(14,i)}*{LGc(14,j)}*{LGc(14,k)}')
    wf(cp,f"{CN(164)}{x}",f'=IF({TA(3,t)}=1,IF(AND({LGc(4,i)}={LGc(4,j)},{LGc(4,j)}={LGc(4,k)}),1,0),0)')
    arr5(f"{CN(165)}{x}",f'IF({TA(4,t)}=1,SUMPRODUCT(--({comJ(i,j)}*{comJ(i,k)})),0)')
    arr5(f"{CN(166)}{x}",f'IF({TA(4,t)}=1,SUMPRODUCT(({sts(i)}>={LGc(9,i)})*{hitJ(i,j)}*{hitJ(i,k)}),0)')
    pj=lambda p:f"${CN(146)}${29+p}"; pn=lambda p:f"${CN(147)}${29+p}"
    wf(cp,f"{CN(167)}{x}",f'=IF({TA(3,t)}=1,IFERROR(IF({TA(4,t)}=1,IF({TA(5,t)}>0,{TA(6,t)}/{TA(5,t)},""),IF({LGc(4,i)}={LGc(4,j)},{pj(pij)}*{LGc(10,k)},IF({LGc(4,i)}={LGc(4,k)},{pj(pik)}*{LGc(10,j)},IF({LGc(4,j)}={LGc(4,k)},{pj(pjk)}*{LGc(10,i)},{LGc(10,i)}*{LGc(10,j)}*{LGc(10,k)})))),""),"")')
    wf(cp,f"{CN(168)}{x}",f'=IF({TA(3,t)}=1,IFERROR(IF({TA(4,t)}=1,{TA(5,t)},IF({LGc(4,i)}={LGc(4,j)},MIN({pn(pij)},{LGc(11,k)}),IF({LGc(4,i)}={LGc(4,k)},MIN({pn(pik)},{LGc(11,j)}),IF({LGc(4,j)}={LGc(4,k)},MIN({pn(pjk)},{LGc(11,i)}),MIN({LGc(11,i)},{LGc(11,j)},{LGc(11,k)}))))),""),"")')
    LO=lambda i:f"(1/{CALP(LGc(10,i),LGc(11,i))})"; PO=lambda p:f"(1/{CALP(pj(p),pn(p))})"
    wf(cp,f"{CN(169)}{x}",f'=IF(N({TA(7,t)})>0,MAX(1.01,IFERROR(IF({TA(4,t)}=1,1/{CALP(TA(7,t),TA(8,t))},IF({LGc(4,i)}={LGc(4,j)},{PO(pij)}*{LO(k)},IF({LGc(4,i)}={LGc(4,k)},{PO(pik)}*{LO(j)},IF({LGc(4,j)}={LGc(4,k)},{PO(pjk)}*{LO(i)},{LO(i)}*{LO(j)}*{LO(k)})))),1.01)/(1+{M_})),"")')
    wf(cp,f"{CN(170)}{x}",f'=IF(N({TA(7,t)})>0,{TA(7,t)}-1.64*SQRT({TA(7,t)}*(1-{TA(7,t)})/MAX(1,N({TA(8,t)}))),"")')
    wf(cp,f"{CN(171)}{x}",f'=IF(AND({K5}=3,N({TA(7,t)})>0,N({TA(8,t)})>={MN},N({TA(9,t)})>={T5},N({TA(9,t)})<={T5}*1.35),1,0)')
    wf(cp,f"{CN(172)}{x}",f'=IF({TA(11,t)}=1,{TA(10,t)}+(1000-{t})/1000000,"")')
    wf(cp,f"{CN(173)}{x}",f'=IF({TA(12,t)}="","",RANK({TA(12,t)},${CN(172)}$30:${CN(172)}${29+NT}))')
# --- un seul joueur (k=1) : les 12 sélections, retenues si leur cote estimée est dans la fourchette
SA=lambda c_,i:f"${CN(195+c_)}${29+i}"
for c_,h_ in enumerate(["i","j","Valide","Fréq.","Matchs","Cote est.","Fourchette basse","Retenu","Clé","Rang"]): cp.write(28,195+c_,h_,f_h)
for i in range(1,NLG+1):
    x=29+i; cp.write_number(x-1,195,i); cp.write_number(x-1,196,0)
    wf(cp,f"{CN(197)}{x}",f'={LGc(14,i)}'); wf(cp,f"{CN(198)}{x}",f'=IF({SA(2,i)}=1,{LGc(10,i)},"")'); wf(cp,f"{CN(199)}{x}",f'=IF({SA(2,i)}=1,{LGc(11,i)},"")')
    wf(cp,f"{CN(200)}{x}",f'=IF(N({SA(3,i)})>0,MAX(1.01,IFERROR(1/({CALP(SA(3,i),SA(4,i))}*(1+{M_})),1.01)),"")')
    wf(cp,f"{CN(201)}{x}",f'=IF(N({SA(3,i)})>0,{SA(3,i)}-1.64*SQRT({SA(3,i)}*(1-{SA(3,i)})/MAX(1,{SA(4,i)})),"")')
    wf(cp,f"{CN(202)}{x}",f'=IF(AND({K5}=1,N({SA(3,i)})>0,N({SA(4,i)})>={MN},N({SA(5,i)})>={T5},N({SA(5,i)})<={T5}*1.35),1,0)')
    wf(cp,f"{CN(203)}{x}",f'=IF({SA(7,i)}=1,{SA(5,i)}+(1000-{i})/1000000,"")')
    wf(cp,f"{CN(204)}{x}",f'=IF({SA(8,i)}="","",RANK({SA(8,i)},${CN(203)}$30:${CN(203)}${29+NLG}))')
# --- 10 meilleurs combinés (lus dans la table des paires, des trios ou des simples selon le choix)
OUTc=lambda c_,o:f"${CN(180+c_)}${29+o}"
for c_,h_ in enumerate(["Rang","Position","i","j","k","Sélections","Fréq. conj.","Matchs min.","Cote est.","Fourchette basse","Remarque"]): cp.write(28,180+c_,h_,f_h)
PRrng=lambda c_:f"${CN(c_)}$30:${CN(c_)}$95"; TRrng=lambda c_:f"${CN(c_)}$30:${CN(c_)}${29+NT}"
LGlab=f"${CN(133)}$30:${CN(133)}${29+NLG}"; LGteam=f"${CN(124)}$30:${CN(124)}${29+NLG}"
SM={140:195,141:196,146:198,147:199,148:200,149:201}
pick=lambda pc,tc,o:f"IF({K5}=1,INDEX(${CN(SM[pc])}$30:${CN(SM[pc])}${29+NLG},{OUTc(1,o)}),IF({K5}=2,INDEX({PRrng(pc)},{OUTc(1,o)}),INDEX({TRrng(tc)},{OUTc(1,o)})))"
for o in range(1,11):
    x=29+o; cp.write_number(x-1,180,o); ps=OUTc(1,o)
    wf(cp,f"{CN(181)}{x}",f'=IF({K5}=1,IFERROR(MATCH({o},${CN(204)}$30:${CN(204)}${29+NLG},0),0),IF({K5}=2,IFERROR(MATCH({o},{PRrng(152)},0),0),IFERROR(MATCH({o},{TRrng(173)},0),0)))')
    wf(cp,f"{CN(182)}{x}",f'=IF({ps}=0,"",{pick(140,160,o)})'); wf(cp,f"{CN(183)}{x}",f'=IF({ps}=0,"",{pick(141,161,o)})')
    wf(cp,f"{CN(184)}{x}",f'=IF({ps}=0,"",IF({K5}=3,INDEX({TRrng(162)},{ps}),0))')
    wf(cp,f"{CN(185)}{x}",f'=IF({ps}=0,"",IF({K5}=1,INDEX({LGlab},{OUTc(2,o)}),INDEX({LGlab},{OUTc(2,o)})&"  +  "&INDEX({LGlab},{OUTc(3,o)})&IF({OUTc(4,o)}>0,"  +  "&INDEX({LGlab},{OUTc(4,o)}),"")))')
    wf(cp,f"{CN(186)}{x}",f'=IF({ps}=0,"",{pick(146,167,o)})'); wf(cp,f"{CN(187)}{x}",f'=IF({ps}=0,"",{pick(147,168,o)})')
    wf(cp,f"{CN(188)}{x}",f'=IF({ps}=0,"",{pick(148,169,o)})'); wf(cp,f"{CN(189)}{x}",f'=IF({ps}=0,"",{pick(149,170,o)})')
    ti,tj=f"INDEX({LGteam},{OUTc(2,o)})",f"INDEX({LGteam},{OUTc(3,o)})"; tk=f"INDEX({LGteam},MAX(1,{OUTc(4,o)}))"
    mode=(f'IF({K5}=1,"Un seul joueur : fréquence observée sur la saison",IF({K5}=2,IF({ti}={tj},"Même équipe : fréquence observée ensemble","Équipes différentes : produit des fréquences (indépendance supposée)"),'
          f'IF(AND({ti}={tj},{tj}={tk}),"Même équipe : fréquence observée ensemble",IF(OR({ti}={tj},{ti}={tk},{tj}={tk}),"2 joueurs de la même équipe (observé) + 1 autre (produit)","Équipes différentes : produit des fréquences (indépendance supposée)"))))')
    wf(cp,f"{CN(190)}{x}",f'=IF({ps}=0,"",{mode}&IF(N({OUTc(7,o)})<12," · échantillon court ("&{OUTc(7,o)}&" matchs)",""))')
# --- affichage dans COTES ET SEUILS
ws.set_row(29,30)
ws.write(29,1,"Rang",f_lbm); ws.merge_range(29,2,29,4,"Sélections (joueur, seuil, statistique)",f_lbm)
for c_,h_ in zip((5,6,7,8,9),("Fréq. ensemble","Matchs min.","Cote estimée","Fourchette basse","Remarque")): ws.write(29,c_,h_,f_lbm)
f_wr=F(border=1,border_color=LG,text_wrap=True,valign="vcenter",font_size=9)
for o in range(1,11):
    r=29+o; ex=r+1; ws.set_row(r,26)
    wf(ws,f"B{ex}",f'=IF({CPq}{OUTc(1,o)}=0,"",{o})',f_ctr); ws.merge_range(r,2,r,4,"",f_lft)
    wf(ws,f"C{ex}",f'=IF({CPq}{OUTc(1,o)}=0,"",{CPq}{OUTc(5,o)})',f_lft)
    wf(ws,f"F{ex}",f'=IF({CPq}{OUTc(1,o)}=0,"",{CPq}{OUTc(6,o)})',f_pcc); wf(ws,f"G{ex}",f'=IF({CPq}{OUTc(1,o)}=0,"",{CPq}{OUTc(7,o)})',f_ctr)
    wf(ws,f"H{ex}",f'=IF({CPq}{OUTc(1,o)}=0,"",{CPq}{OUTc(8,o)})',f_big); wf(ws,f"I{ex}",f'=IF({CPq}{OUTc(1,o)}=0,"",{CPq}{OUTc(9,o)})',f_pcc)
    wf(ws,f"J{ex}",f'=IF({CPq}{OUTc(1,o)}=0,"",{CPq}{OUTc(10,o)})',f_wr)
ws.merge_range(40,1,40,9,"",f_nt); ws.set_row(40,30)
wf(ws,"B41",f'=IF({CPq}{OUTc(1,1)}>0,"Les sélections sont les {NLG} plus solides de la nuit pour cette cote (chacune a un seuil dont la fréquence reste compatible avec la cote visée), combinées entre elles. Un combiné reste bien plus risqué que chaque pari seul : la fréquence indiquée est un historique, pas une probabilité. Vérifiez la disponibilité des joueurs (onglet ABSENCES) et la ligne proposée par votre bookmaker.",'
   f'IF(COUNT({CPq}${CN(121)}$30:${CN(121)}${29+NLG})=0,"Aucune sélection candidate pour cette nuit (aucun match choisi, ou aucun joueur ne remplit les critères).","Aucun combiné n\'atteint cette cote avec assez de matchs communs. Essayez une cote plus basse, 2 joueurs au lieu de 3, toute la soirée au lieu d\'un seul match, ou un échantillon minimum plus faible (réglages communs)."))',f_nt)

ws.freeze_panes(3,0); ws.set_landscape(); ws.set_paper(9); ws.fit_to_pages(1,0)

ws.outline_settings(False,False,False,False)

# ---- interrupteurs des combinés : « Non » rend le bloc invisible (texte et cadres blancs)
_off=wb.add_format({"font_color":"#FFFFFF","bg_color":"#FFFFFF","border":1,"border_color":"#FFFFFF"})
ws.conditional_format("B12:J23",{"type":"formula","criteria":'=$J$11="Non"',"format":_off,"stop_if_true":True})
ws.conditional_format("B26:J41",{"type":"formula","criteria":'=$J$25="Non"',"format":_off,"stop_if_true":True})
ws.set_column(19,19,100)
