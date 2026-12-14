# ===================== CALCULATEUR : bloc « attendu » + tableau de tous les seuils =====================
KMAX=400; C=q(SH_C); K=q(SH_K); R0c=18; R1c=417
Pk=lambda c:f"{K}${c}${R0c}:${c}${R1c}"
kw=wsK
hdrA=f"{q(SH_A)}$A$4:${LASTC}$4"
SE=f"{q(SH_L)}$P$2"
def kf(cell,fm,fmt=None): wf(kw,cell,fm,fmt)
kw.write(0,92,"ATTENDU — aides (masqué)",f_b)
# --- scalaires
kw.write(1,92,"Abr. équipe du joueur",f_txt); kf("CQ2",f'=IFERROR(INDEX({q(SH_L)}$G$2:$G$31,MATCH({C}$C$5,{q(SH_L)}$H$2:$H$31,0)),"")')
kw.write(2,92,"Dernière date jouée (toutes équipes)",f_txt); kf("CQ3",f'=MAX({rngH("A")})')
kw.write(3,92,"Prochaine date (domicile)",f_txt); kf("CQ4",f'=IF(CQ2="",0,_xlfn.MINIFS({rM("C")},{rM("H")},CQ2,{rM("C")},">"&CQ3))')
kw.write(4,92,"Prochaine date (extérieur)",f_txt); kf("CQ5",f'=IF(CQ2="",0,_xlfn.MINIFS({rM("C")},{rM("I")},CQ2,{rM("C")},">"&CQ3))')
kw.write(5,92,"Prochaine date",f_txt); kf("CQ6",'=IF(AND(CQ4=0,CQ5=0),0,IF(CQ4=0,CQ5,IF(CQ5=0,CQ4,MIN(CQ4,CQ5))))')
kw.write(6,92,"Adversaire (abr.)",f_txt)
kw.write_array_formula("CQ7:CQ7",'{=IF(CQ6=0,"",IFERROR(IF(CQ4=CQ6,INDEX('+rM("I")+',MATCH(1,('+rM("H")+'=CQ2)*('+rM("C")+'=CQ6),0)),INDEX('+rM("H")+',MATCH(1,('+rM("I")+'=CQ2)*('+rM("C")+'=CQ6),0))),""))}')
kw.write(7,92,"Lieu du prochain match",f_txt); kf("CQ8",'=IF(CQ6=0,"",IF(CQ4=CQ6,"domicile","extérieur"))')
kw.write(8,92,"Adversaire (nom)",f_txt); kf("CQ9",f'=IF(CQ7="","",IFERROR(INDEX({q(SH_L)}$H$2:$H$31,MATCH(CQ7,{q(SH_L)}$G$2:$G$31,0)),CQ7))')
kw.write(9,92,"Rythme équipe du joueur",f_txt); kf("CQ10",f'=IFERROR(INDEX({RGq}${RGC("PACE","v")}$5:${RGC("PACE","v")}$34,MATCH(CQ2,{RGq}$A$5:$A$34,0)),"")')
kw.write(10,92,"Rythme adversaire",f_txt); kf("CQ11",f'=IF(CQ7="","",IFERROR(INDEX({RGq}${RGC("PACE","v")}$5:${RGC("PACE","v")}$34,MATCH(CQ7,{RGq}$A$5:$A$34,0)),""))')
kw.write(11,92,"Facteur de rythme du match",f_txt); kf("CQ12",f'=IF(OR(CQ10="",CQ11=""),1,((CQ10+CQ11)/2)/CQ10)')
kw.write(12,92,"Matchs saison régulière du joueur (n)",f_txt); kf("CQ13","=SUM(CK18:CK417)")
# --- 10 derniers matchs de l'équipe : le joueur a-t-il joué ?
kw.write(14,92,"10 derniers matchs de l'équipe (dates)",f_txt)
for k in range(1,11):
    r=15+k-1
    kw.write_array_formula(f"CQ{r}:CQ{r}",'{=IF($CQ$2="","",IFERROR(LARGE(IF(('+eqc("Équipe")+'=$CQ$2)*('+eqc("Saison")+'='+SE+')*('+eqc("Compétition")+'="Saison régulière"),'+eqc("Date")+'),'+str(k)+'),""))}')
    kf(f"CR{r}",f'=IF(CQ{r}="","",IF(COUNTIF({Pk("E")},CQ{r})>0,1,0))')
kw.write(14,93,"a joué",f_txt)
kw.write(25,92,"Matchs manqués sur les 10 derniers",f_txt); kf("CQ26",'=IF(COUNT(CR15:CR24)=0,"",COUNT(CR15:CR24)-SUM(CR15:CR24))')
kw.write(26,92,"A manqué le dernier match",f_txt); kf("CQ27",'=IF(CR15="","",IF(CR15=0,1,0))')
# --- valeurs par match, 8 statistiques (colonnes CC..CJ), drapeau saison (CK), rang récence (CL)
ST8c=["PTS","REB","AST","3PM","PRA","PR","PA","RA"]
for s,st in enumerate(ST8c):
    col=CN(80+s); kw.write(R0c-2,80+s,"val "+st,f_h); kf(f"{col}2",f'=MATCH("{st}",{hdrA},0)'); kw.write(0,80+s,st,f_txt)
for k in range(1,KMAX+1):
    x=R0c+k-1
    for s,st in enumerate(ST8c):
        col=CN(80+s)
        kf(f"{col}{x}",f'=IF(B{x}="","",IF(D{x}=1,INDEX({fA2},C{x},{col}$2),INDEX({fH2},C{x},{col}$2)))')
    kf(f"CK{x}",f'=IF(B{x}="","",IF(AND(F{x}={SE},G{x}="Saison régulière"),1,0))')
    kf(f"CL{x}",f'=IF(CK{x}=1,SUM(CK{x}:CK${R1c}),"")')
kw.write(R0c-2,88,"saison rég. en cours",f_h); kw.write(R0c-2,89,"rang récence",f_h)
# --- tableau des 8 statistiques (CT..DD), lignes 20..27
kw.write_row(18,97,["Stat","N","Moy. saison","Moy. 10 d.","P25","P75","Attendu neutre","Facteur concessions","Facteur total","Attendu ajusté"],f_h)
for s,st in enumerate(ST8c):
    x=20+s; col=CN(80+s); V=f"${col}${R0c}:${col}${R1c}"
    kw.write_string(x-1,97,st)
    kf(f"CU{x}","=$CQ$13")
    kf(f"CV{x}",f'=IF(CU{x}=0,"",AVERAGEIFS({V},$CK${R0c}:$CK${R1c},1))')
    kf(f"CW{x}",f'=IF(CU{x}=0,"",AVERAGEIFS({V},$CL${R0c}:$CL${R1c},"<=10"))')
    kw.write_array_formula(f"CX{x}:CX{x}",f'{{=IF(CU{x}<5,"",PERCENTILE(IF($CK${R0c}:$CK${R1c}=1,{V}),0.25))}}')
    kw.write_array_formula(f"CY{x}:CY{x}",f'{{=IF(CU{x}<5,"",PERCENTILE(IF($CK${R0c}:$CK${R1c}=1,{V}),0.75))}}')
    kf(f"CZ{x}",f'=IF(CU{x}<5,"",0.5*CV{x}+0.5*CW{x})')
    cc=eqc(st+" conc.")
    oc=f'AVERAGEIFS({cc},{eqc("Équipe")},$CQ$7,{eqc("Saison")},{SE},{eqc("Compétition")},"Saison régulière")'
    lc=f'AVERAGEIFS({cc},{eqc("Saison")},{SE},{eqc("Compétition")},"Saison régulière")'
    kf(f"DA{x}",f'=IF(OR($CQ$7="",$CQ$11="",$CQ$11=0),1,IFERROR(({oc}/$CQ$11)/({lc}/{RGq}${RGC("PACE","v")}$36),1))')
    kf(f"DB{x}",f'=MAX(0.9,MIN(1.1,1+0.5*($CQ$12*DA{x}-1)))')
    kf(f"DC{x}",f'=IF(CZ{x}="","",CZ{x}*DB{x})')
# --- affichage : bloc ATTENDU (E4:J24)
f_t2=F(bold=True,font_color="#FFFFFF",bg_color=NAVY,align="left",valign="vcenter")
ws=wsC
ws.merge_range(3,4,3,9,"ATTENDU AU PROCHAIN MATCH (estimation)",f_sec)
ws.write(4,4,"Statistique",f_h); ws.write(5-1,5,"Attendu (neutre)",f_h); ws.write(4,6,"Attendu (ajusté)",f_h); ws.merge_range(4,7,4,8,"Fourchette habituelle",f_h); ws.write(4,9,"Matchs",f_h); ws.set_row(4,32)
f_att=F(bold=True,font_size=12,font_color=NAVY,border=1,border_color=LG,align="center",num_format="0.0")
for s,st in enumerate(ST8c):
    r=5+s; x=20+s
    ws.write(r,4,st,f_lbl)
    wf(ws,f"F{r+1}",f'=IF({K}$CZ${x}="","",{K}$CZ${x})',f_cn1)
    wf(ws,f"G{r+1}",f'=IF({K}$DC${x}="","",{K}$DC${x})',f_att)
    ws.merge_range(r,7,r,8,"",f_cc); wf(ws,f"H{r+1}",f'=IF({K}$CX${x}="","échantillon insuffisant",ROUND({K}$CX${x},0)&" à "&ROUND({K}$CY${x},0))',f_cc)
    wf(ws,f"J{r+1}",f'={K}$CU${x}',f_cc)
ws.merge_range(13,4,14,9,"",F(text_wrap=True,valign="top",font_size=9,font_color="#1B3A6B",bg_color="#EAF1FB",border=1,border_color=LG))
wf(ws,"E14",f'=IF({K}$CQ$13<5,"Échantillon insuffisant : "&{K}$CQ$13&" match(s) joué(s) cette saison par ce joueur (saison régulière) : pas d\'estimation fiable.",IF({K}$CQ$7="","Prochain match non trouvé dans le calendrier : « ajusté » = « neutre ». ","Prochain match : "&{K}$CQ$9&" ("&{K}$CQ$8&", le "&TEXT({K}$CQ$6,"dd/mm/yyyy")&"). Ajusté = style du match (rythme des deux équipes) et ce que l\'adversaire concède en tout (sans distinction de poste, non disponible), réduit de moitié et limité à ±10 %. ")&IF(N({K}$CQ$26)>=3,"⚠ A manqué "&{K}$CQ$26&" des 10 derniers matchs de son équipe. ",IF(N({K}$CQ$27)=1,"⚠ N\'a pas joué le dernier match de son équipe. ","")))',F(text_wrap=True,valign="top",font_size=9,font_color="#1B3A6B",bg_color="#EAF1FB",border=1,border_color=LG))
ws.merge_range(15,4,17,9,"Attendu = moyenne pondérée à 50/50 de la moyenne de la saison régulière en cours et des 10 derniers matchs. Fourchette = du 25e au 75e centile des matchs de la saison : la moitié des matchs se situe dans cette zone. Ignore les filtres Lieu et Adversaire. Estimation statistique, pas une garantie.",F(italic=True,font_color="#555555",font_size=9,text_wrap=True,valign="top"))
# --- tableau de tous les seuils (L4:R25)
ws.merge_range(3,11,3,17,"TOUS LES SEUILS DE LA STATISTIQUE CHOISIE (fréquence historique et cotes estimées)",f_sec)
ws.write_row(4,11,["Pari","% saison","% 10 derniers","Cote équitable","Cote estimée","Réussites / matchs","Matchs"],f_h)
kw.write(30,92,"Colonne de la stat (liste seuils)",f_txt); kf("CQ31",f'=MATCH({C}$C$7,{q(SH_L)}$AA$1:$AH$1,0)')
kw.write(31,92,"Nb de paliers",f_txt); kf("CQ32",f'=INDEX({q(SH_L)}$AA$2:$AH$2,CQ31)')
kw.write(32,92,"Rang du seuil choisi",f_txt); kf("CQ33",f'=IFERROR(MATCH({C}$C$8,INDEX({q(SH_L)}$AA$3:$AH$40,0,CQ31),0),1)')
kw.write(33,92,"Premier palier affiché",f_txt); kf("CQ34",'=MAX(1,MIN(CQ33-5,CQ32-15))')
kw.write(34,92,"n échantillon",f_txt); kf("CQ35",f'=COUNTIFS({Pk("K")},1)')
kw.write(35,92,"n 10 derniers",f_txt); kf("CQ36",f'=COUNTIFS({Pk("O")},"<=10")')
for i in range(1,17):
    x=5+i; kx=36+i
    kf(f"DE{kx}",f'=IF(CQ$34+{i}-1>CQ$32,"",INDEX({q(SH_L)}$AA$3:$AH$40,CQ$34+{i}-1,CQ$31))')
    t=f"{K}$DE${kx}"
    wf(ws,f"L{x}",f'=IF({t}="","","+"&SUBSTITUTE(({t}-0.5)&"",".",",")&" "&$C$7&"  (≥"&{t}&")")',f_c)
    wf(ws,f"M{x}",f'=IF(OR({t}="",{K}$CQ$35=0),"",COUNTIFS({Pk("K")},1,{Pk("J")},">="&{t})/{K}$CQ$35)',f_pcc)
    wf(ws,f"N{x}",f'=IF(OR({t}="",{K}$CQ$36=0),"",COUNTIFS({Pk("O")},"<=10",{Pk("J")},">="&{t})/{K}$CQ$36)',f_pcc)
    wf(ws,f"O{x}",f'=IF(OR(M{x}="",N(M{x})=0),"",1/M{x})',f_cod)
    wf(ws,f"P{x}",f'=IF(OR(M{x}="",N(M{x})=0),"",MAX(1.01,1/({CALP("M"+str(x),K+"$CQ$35")}*(1+N({COq}$D$6)))))',f_cod)
    wf(ws,f"Q{x}",f'=IF(M{x}="","",ROUND(M{x}*{K}$CQ$35,0)&" / "&{K}$CQ$35)',f_cc)
    wf(ws,f"R{x}",f'=IF(M{x}="","",{K}$CQ$35)',f_cc)
pct_cf(ws,"M6:N21")
ws.conditional_format("L6:R21",{"type":"formula","criteria":f'=$L6="+"&SUBSTITUTE(({C}$C$8-0.5)&"",".",",")&" "&$C$7&"  (≥"&{C}$C$8&")"',"format":wb.add_format({"bold":True,"bg_color":"#FFF2CC","border":2,"border_color":"#2F5597"})})
ws.merge_range(21,11,23,17,"Lecture : « +9,5 PTS (≥10) » = au moins 10 points, comme sur les sites de paris. Les fréquences portent sur l'échantillon défini par les filtres à gauche (saison, compétition, lieu, adversaire) : « % saison » = tout l'échantillon, « % 10 derniers » = ses 10 matchs les plus récents. Cote équitable = 1 ÷ fréquence (sans marge) ; cote estimée = calage sur de vraies cotes Winamax (écart typique ≈ 25 %, bien plus sur les seuils rares). Fréquence passée ≠ probabilité.",F(italic=True,font_color="#555555",font_size=9,text_wrap=True,valign="top"))
ws.set_column(11,11,24)
