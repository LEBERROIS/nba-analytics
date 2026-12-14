# ===================== ANALYSE DU MATCH (cockpit de la soirée) =====================
wsAM=wb.add_worksheet("ANALYSE DU MATCH"); ws=wsAM
ws.hide_gridlines(2); ws.set_tab_color("#C62828")
N_=q(SH_N); ABq=q(SHN["AB"]); HQ=q(SH_H); LQ=q(SH_L)
# ---- colonnes : B rang | C joueur éq.1 | D-K stats (4+4 en miroir) | L joueur éq.2 || M marge | N-V zone de droite
for c,w in((0,2),(1,5),(2,26),(11,26),(12,2),(13,5),(14,22),(15,7),(16,20),(17,8),(18,8),(19,8),(20,7),(21,34)): ws.set_column(c,c,w)
ws.set_column(3,10,10)
ws.set_column(26,95,9,None,{"hidden":True})
ws.set_row(1,30); ws.write(1,1,"ANALYSE DU MATCH — choisir un match de la nuit, une statistique, et lire les données",f_t)
for c in range(2,22): ws.write_blank(1,c,None,f_t)
f_in0=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True)
f_inp=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,num_format="0%")
f_in2=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,num_format="0.00")
f_dyn=F(bold=True,font_size=12,font_color=NAVY)
f_txt=F(text_wrap=True,valign="top",border=1,border_color=LG,bg_color="#F7F9FC")
f_lec=F(text_wrap=True,valign="vcenter",border=1,border_color=LG,bg_color="#F7F9FC",font_size=9)
f_hint=F(italic=True,font_color="#555555",font_size=9,text_wrap=True,valign="top")
# ---------------- saisies ----------------
lab=[("Match de la nuit",4),("Statistique",5),("Seuil (≥) pour les % du top 8",6),("Équipe (tableau des seuils)",7),("Joueur (tableau des seuils)",8),("Cote minimale (top 10)",9),("Échantillon min. (matchs)",10)]
for t,r in lab: ws.write(r-1,2,t,f_lbl)
ws.merge_range(3,3,3,10,"",f_in0); ws.write_formula(3,3,"=$AA$2",f_in0)
ws.data_validation(3,3,3,3,{"validate":"list","source":f"=OFFSET($AA$2,0,0,MAX(1,{N_}$C$6),1)"})
ws.write_string(4,3,"PTS",f_in0); ws.data_validation(4,3,4,3,{"validate":"list","source":f"={LQ}$Y$2:$Y$9"})
ws.write_number(5,3,20,f_in0); ws.data_validation(5,3,5,3,{"validate":"list","source":f"=OFFSET({LQ}$AA$3,0,MATCH($D$5,{LQ}$AA$1:$AT$1,0)-1,INDEX({LQ}$AA$2:$AT$2,MATCH($D$5,{LQ}$AA$1:$AT$1,0)),1)","error_type":"warning","input_title":"Seuil","input_message":"Sert aux % du top 8 (au moins N)."})
ws.merge_range(6,3,6,5,"",f_in0); ws.write_formula(6,3,"=$AD$5",f_in0); ws.data_validation(6,3,6,3,{"validate":"list","source":"=$AD$5:$AD$6","input_title":"Équipe","input_message":"Choisir l'équipe d'abord, puis le joueur."})
ws.merge_range(7,3,7,5,"",f_in0); ws.write_formula(7,3,'=IFERROR(IF($D$7=$AD$5,INDEX($AF$30:$AF$49,MATCH(1,$AK$30:$AK$49,0)),INDEX($AF$50:$AF$69,MATCH(1,$AK$50:$AK$69,0))),"")',f_in0)
ws.data_validation(7,3,7,3,{"validate":"list","source":f"=OFFSET({LQ}$B$2,MATCH($D$7,{LQ}$A$2:$A$2000,0)-1,0,COUNTIF({LQ}$A$2:$A$2000,$D$7),1)"})
ws.write_number(8,3,1.8,f_in2); ws.data_validation(8,3,8,3,{"validate":"decimal","criteria":">=","value":1.01,"input_title":"Cote minimale","input_message":"Cote ESTIMÉE minimale : du plus sûr au moins sûr."})
ws.write_number(9,3,8,f_in0); ws.data_validation(9,3,9,3,{"validate":"integer","criteria":"between","minimum":1,"maximum":60})
# bascules des statistiques du top 10 : colonnes G à J, à côté des cases jaunes
ws.merge_range(4,6,4,9,"Stats du top 10 (Oui / Non)",f_sec)
TOG=[]
for s_,st_ in enumerate(STATS):
    rr,cc=(5,6+s_) if s_<4 else (7,6+s_-4)
    ws.write(rr,cc,st_,f_h); ws.write_string(rr+1,cc,"Oui",f_in0)
    ws.data_validation(rr+1,cc,rr+1,cc,{"validate":"list","source":["Oui","Non"],"input_title":"Top 10","input_message":"Une ligne par joueur : son pari le plus sûr parmi les statistiques Oui."})
    TOG.append(f"{CN(cc)}{rr+2}")
ws.write_url(11,2,"internal:'COTES ET SEUILS'!A1",F(font_color='blue',underline=1,bold=True),"→ Top de toute la soirée : onglet COTES ET SEUILS")

# ---------------- aides cachées ----------------
for i in range(1,17):
    x=9+i
    wf(ws,f"AA{1+i}",f'=IF({N_}$C${x}="","",{N_}$C${x}&" vs "&{N_}$H${x}&" — "&TEXT(HOUR({N_}$B${x}),"00")&":"&TEXT(MINUTE({N_}$B${x}),"00")&" (France)")')
wf(ws,"AD2",'=IFERROR(MATCH($D$4,$AA$2:$AA$17,0),0)')
for cell,col in(("AD3","Q"),("AD4","R"),("AD5","C"),("AD6","H")): wf(ws,cell,f'=IF($AD$2=0,"",INDEX({N_}${col}$10:${col}$25,$AD$2))')
wf(ws,"AD7",f'=MATCH($D$5,{HQ}$A$4:${LASTC}$4,0)'); wf(ws,"AD8",f'={N_}$C$4')
ws.merge_range(2,3,2,10,"",f_dyn); ws.write_formula(2,3,'=IF($AD$2=0,"Aucun match pour la date choisie dans MATCHS DE LA NUIT",$AD$5&"  vs  "&$AD$6)',f_dyn)
ws.write(2,2,"Rencontre",f_lbl)
dyn=lambda a,b:f'INDEX(INDEX({fH2},0,$AD$7),{a}):INDEX(INDEX({fH2},0,$AD$7),{b})'
def build_block(b0,tc):
    st,cnt=f"AR{b0-1}",f"AS{b0-1}"
    wf(ws,st,f'=IFERROR(MATCH({tc},{LROW("A")},0),1)'); wf(ws,cnt,f'=IF({tc}="",0,MIN(20,COUNTIFS({LROW("A")},{tc},{LROW("E")},1)))')
    for i in range(1,21):
        x=b0+i-1
        wf(ws,f"AF{x}",f'=IF({i}>${cnt[:2]}${cnt[2:]},"",INDEX({LROW("B")},${st[:2]}${st[2:]}+{i}-1))')
        wf(ws,f"AG{x}",f'=IF(AF{x}="","",INDEX({LROW("C")},${st[:2]}${st[2:]}+{i}-1))')
        wf(ws,f"AH{x}",f'=IF(AF{x}="","",IFERROR(MATCH(AG{x},{rngH("E")},0),0))'); wf(ws,f"AI{x}",f'=IF(AF{x}="","",COUNTIF({rngH("E")},AG{x}))')
        wf(ws,f"AJ{x}",f'=IF(OR(AF{x}="",N(AI{x})=0),"",AVERAGE({dyn(f"AH{x}",f"AH{x}+AI{x}-1")}))')
        wf(ws,f"AK{x}",f'=IF(AJ{x}="","",RANK(AJ{x},AJ${b0}:AJ${b0+19})+COUNTIF(AJ${b0}:AJ{x},AJ{x})-1)')
        wf(ws,f"AT{x}",f'=IF(AF{x}="","",IFERROR(INDEX({ABq}$F$5:$F$504,MATCH(AF{x},{ABq}$C$5:$C$504,0)),""))')
        wf(ws,f"AL{x}",f'=IF(AT{x}="","",IFERROR(MID(AT{x},FIND("(",AT{x})+1,FIND(")",AT{x})-FIND("(",AT{x})-1),AT{x}))')
build_block(30,"$AD$5"); build_block(50,"$AD$6")
# ---------------- Top 8 en miroir parfait : JOUEUR 1 | stats 1 | stats 2 (miroir) | JOUEUR 2 ----------------
f_t8=F(border=1,border_color=LG,align="center",valign="vcenter",num_format="0.0")
f_t8b=F(border=1,border_color=LG,align="center",valign="vcenter",num_format="0.0",bold=True)
f_t8p=F(border=1,border_color=LG,align="center",valign="vcenter",num_format="0%")
f_ccv=F(border=1,border_color=LG,align="center",valign="vcenter")
f_t8n=F(border=1,border_color=LG,valign="vcenter",bold=True,font_size=10)
f_t8nr=F(border=1,border_color=LG,valign="vcenter",bold=True,font_size=10,align="right")
f_h9=F(bold=True,font_color="white",bg_color="#274C77",text_wrap=True,align="center",valign="vcenter",border=1,border_color=LG,font_size=9)
ws.merge_range(12,1,12,11,"",f_sec); wf(ws,"B13",'="TOP 8 DES JOUEURS — "&$D$5&" — "&$AD$5&" — "&$AD$5&" à gauche, "&$AD$6&" à droite (moyenne de la saison)"',f_sec)
ws.write(13,1,"Rang",f_h)
ws.write_formula(13,2,'=IF($AD$5="","Joueur",$AD$5)',f_h); ws.write_formula(13,11,'=IF($AD$6="","Joueur",$AD$6)',f_h)
for c,t in zip(range(3,7),["Moy. saison","Moy. 10 d.","% ≥ seuil saison","% ≥ seuil 10 d."]): ws.write(13,c,t,f_h9)
for c,t in zip(range(7,11),["% ≥ seuil 10 d.","% ≥ seuil saison","Moy. 10 d.","Moy. saison"]): ws.write(13,c,t,f_h9)
ws.set_row(13,30)
def side8(r0,b0,namec,cols,ax,fn):
    # cols = (moy saison, moy 10 d., % saison, % 10 d.) : lettres de colonnes
    for k in range(1,9):
        x=r0+k+1
        a,y,z=ax
        wf(ws,f"{a}{x}",f'=IFERROR(MATCH({k},AK${b0}:AK${b0+19},0),"")')
        wf(ws,f"{y}{x}",f'=IF({a}{x}="","",INDEX(AH${b0}:AH${b0+19},{a}{x}))'); wf(ws,f"{z}{x}",f'=IF({a}{x}="","",INDEX(AI${b0}:AI${b0+19},{a}{x}))')
        ok=f'OR({a}{x}="",N({z}{x})=0)'
        nm=f'INDEX(AF${b0}:AF${b0+19},{a}{x})'; stt=f'INDEX(AL${b0}:AL${b0+19},{a}{x})'
        wf(ws,f"{namec}{x}",f'=IF({a}{x}="","",{nm}&IF(OR({stt}="",{stt}="Probable",{stt}="Disponible (Available)"),""," ("&{stt}&")"))',fn)
        cs_,c10,ps,p10=cols
        wf(ws,f"{cs_}{x}",f'=IF({ok},"",ROUND(INDEX(AJ${b0}:AJ${b0+19},{a}{x}),1))',f_t8b)
        wf(ws,f"{c10}{x}",f'=IF({ok},"",ROUND(AVERAGE({dyn(f"{y}{x}+{z}{x}-MIN(10,{z}{x})",f"{y}{x}+{z}{x}-1")}),1))',f_t8)
        wf(ws,f"{ps}{x}",f'=IF({ok},"",COUNTIF({dyn(f"{y}{x}",f"{y}{x}+{z}{x}-1")},">="&$D$6)/{z}{x})',f_t8p)
        wf(ws,f"{p10}{x}",f'=IF({ok},"",COUNTIF({dyn(f"{y}{x}+{z}{x}-MIN(10,{z}{x})",f"{y}{x}+{z}{x}-1")},">="&$D$6)/MIN(10,{z}{x}))',f_t8p)
for k in range(1,9): ws.write_number(13+k,1,k,f_ccv); ws.set_row(13+k,26)
side8(13,30,"C",("D","E","F","G"),("BM","BN","BO"),f_t8n)
side8(13,50,"L",("K","J","I","H"),("BP","BQ","BR"),f_t8nr)
pct_cf(ws,"F15:G22"); pct_cf(ws,"H15:I22")
for rg_ in("C15:C22","L15:L22"):
    ws.conditional_format(rg_,{"type":"text","criteria":"containing","value":"(Out)","format":cf["r"]})
    ws.conditional_format(rg_,{"type":"text","criteria":"containing","value":"(Doubtful)","format":cf["y"]})
    ws.conditional_format(rg_,{"type":"text","criteria":"containing","value":"(Questionable)","format":cf["y"]})
ws.merge_range(22,1,22,11,"Moyennes de la saison régulière en cours ; statut officiel entre parenthèses s'il n'est pas « probable ». Les % comptent les matchs où la statistique atteint le seuil choisi ; sous 10 matchs, prudence.",f_hint)
# ---------------- tableau de tous les seuils (joueur choisi), lignes 26 à 44 ----------------
T0=26
wf(ws,"CA2",f'=IFERROR(INDEX({LROW("C")},MATCH($D$8,{LROW("B")},0)),0)')
wf(ws,"CA3",f'=IF(CA2=0,0,IFERROR(MATCH(CA2,{rngH("E")},0),0))'); wf(ws,"CA4",f'=IF(CA2=0,0,COUNTIF({rngH("E")},CA2))')
wf(ws,"CA6",f'=IFERROR(MATCH($D$5,{LQ}$AA$1:$AH$1,0),1)'); wf(ws,"CA7",f'=INDEX({LQ}$AA$2:$AH$2,CA6)')
wf(ws,"CA8",f'=IFERROR(MATCH($D$6,INDEX({LQ}$AA$3:$AH$40,0,CA6),0),1)'); wf(ws,"CA9",'=MAX(1,MIN(CA8-5,CA7-15))')
ws.merge_range(T0-1,1,T0-1,11,"",f_sec); wf(ws,f"B{T0}",'="TOUS LES SEUILS — "&$D$5&" — "&IF($D$8="","(choisir un joueur dans la case jaune en haut)",$D$8)',f_sec)
ws.write(T0,1,"",f_h); ws.write_row(T0,2,["Pari","% saison","% 10 derniers","Cote équitable","Cote estimée","Réussites / matchs"],f_h); ws.merge_range(T0,8,T0,10,"Lecture",f_h); ws.set_row(T0,32)
f_cd2=F(border=1,border_color=LG,align="center",num_format="0.00"); f_lf=F(border=1,border_color=LG,valign="vcenter")
f_lw=F(border=1,border_color=LG,valign="vcenter",text_wrap=True,font_size=9)
for i in range(1,17):
    x=T0+1+i; sx="$AD$7"
    wf(ws,f"CB{x}",f'=IF($CA$9+{i}-1>$CA$7,"",INDEX({LQ}$AA$3:$AH$40,$CA$9+{i}-1,$CA$6))')
    t=f"$CB{x}"
    wf(ws,f"C{x}",f'=IF({t}="","","+"&SUBSTITUTE(({t}-0.5)&"",".",",")&" "&$D$5&"  (≥"&{t}&")")',f_lf)
    wf(ws,f"D{x}",f'=IF(OR({t}="",$CA$4=0),"",COUNTIF({RNG(sx,"$CA$3","$CA$3+$CA$4-1")},">="&{t})/$CA$4)',f_t8p)
    wf(ws,f"E{x}",f'=IF(OR({t}="",$CA$4=0),"",COUNTIF({RNG(sx,"$CA$3+$CA$4-MIN(10,$CA$4)","$CA$3+$CA$4-1")},">="&{t})/MIN(10,$CA$4))',f_t8p)
    wf(ws,f"F{x}",f'=IF(OR(D{x}="",N(D{x})=0),"",1/D{x})',f_cd2)
    wf(ws,f"G{x}",f'=IF(OR(D{x}="",N(D{x})=0),"",MAX(1.01,1/({CALP(f"D{x}","$CA$4")}*(1+N({COq}$D$6)))))',f_cd2)
    wf(ws,f"H{x}",f'=IF(D{x}="","",ROUND(D{x}*$CA$4,0)&" / "&$CA$4)',f_cc)
    ws.merge_range(x-1,8,x-1,10,"",f_c)
    wf(ws,f"I{x}",f'=IF(D{x}="","",IF(N(D{x})=0,"jamais atteint cette saison",IF($CA$4<10,"échantillon court ("&$CA$4&" matchs)","")))',f_c)
TA,TB=T0+2,T0+17
ws.conditional_format(f"C{TA}:H{TB}",{"type":"formula","criteria":f'=$CB{TA}=$D$6',"format":wb.add_format({"bold":True,"bg_color":"#FFF2CC"})})
pct_cf(ws,f"D{TA}:E{TB}")
ws.merge_range(T0+17,1,T0+17,11,"Saison régulière en cours. « +9,5 PTS (≥10) » = au moins 10 points. Cote équitable = 1 ÷ fréquence ; cote estimée = calage sur de vraies cotes Winamax (écart typique ≈ 25 %, bien plus sur les seuils rares). Une fréquence passée n'est pas une probabilité.",f_hint)
ws.set_row(T0+17,30)
# ---------------- Confrontation des équipes (en bas) : valeurs et rangs, saison / 10 derniers matchs ----------------
RGq=q(SHRG); C0=46
wf(ws,"BK2",f'=IFERROR(MATCH($AD$3,{RGq}$A$5:$A$34,0),0)'); wf(ws,"BK3",f'=IFERROR(MATCH($AD$4,{RGq}$A$5:$A$34,0),0)')
f_rk=F(border=1,border_color=LG,align="center",valign="vcenter",bold=True,num_format="0")
f_vl=F(border=1,border_color=LG,align="center",valign="vcenter",num_format="0.0")
f_vlb=F(border=1,border_color=LG,align="center",valign="vcenter",num_format="0.0",bold=True,bg_color="#F2F7FD")
f_ind=F(bold=True,bg_color=GRY,border=1,border_color=LG,valign="vcenter")
ws.merge_range(C0-1,1,C0-1,10,"CONFRONTATION DES ÉQUIPES — rang sur 30 (1er = meilleur) et valeur",f_sec)
ws.merge_range(C0,1,C0+1,2,"Indicateur (saison régulière)",f_h)
ws.merge_range(C0,3,C0,6,"",f_h); ws.write_formula(C0,3,'=IF($AD$5="","",$AD$5&" (dom.)")',f_h)
ws.merge_range(C0,7,C0,10,"",f_h); ws.write_formula(C0,7,'=IF($AD$6="","",$AD$6&" (ext.)")',f_h)
for c,t in zip(range(3,11),["Rang 10 d.","Rang saison","Valeur 10 d.","Valeur saison","Valeur saison","Valeur 10 d.","Rang saison","Rang 10 d."]): ws.write(C0+1,c,t,f_h9)
ws.set_row(C0+1,28)
for j,(code,lab,kind,col,order) in enumerate(RGS):
    x=C0+3+j
    ws.merge_range(x-1,1,x-1,2,lab,f_ind)
    for (cr10,cr,cv10,cv),m in((("D","E","F","G"),"$BK$2"),(("K","J","I","H"),"$BK$3")):
        gi=lambda k:f'=IF({m}=0,"",INDEX({RGq}${RGC(code,k)}$5:${RGC(code,k)}$34,{m}))'
        wf(ws,f"{cr10}{x}",gi("r10"),f_rk); wf(ws,f"{cr}{x}",gi("r"),f_rk); wf(ws,f"{cv10}{x}",gi("v10"),f_vl); wf(ws,f"{cv}{x}",gi("v"),f_vlb)
    wf(ws,f"CP{x}",f'=IF(E{x}="","",31-E{x})'); wf(ws,f"CQ{x}",f'=IF(J{x}="","",31-J{x})')
    # copies cachées (valeur, rang saison, rang 10 d.) qui alimentent la lecture automatique
    y=16+j
    for (hv,hr,h10),m in((("CH","CI","CJ"),"$BK$2"),(("CL","CM","CN"),"$BK$3")):
        wf(ws,f"{hv}{y}",f'=IF({m}=0,"",INDEX({RGq}${RGC(code,"v")}$5:${RGC(code,"v")}$34,{m}))')
        wf(ws,f"{hr}{y}",f'=IF({m}=0,"",INDEX({RGq}${RGC(code,"r")}$5:${RGC(code,"r")}$34,{m}))')
        wf(ws,f"{h10}{y}",f'=IF({m}=0,"",INDEX({RGq}${RGC(code,"r10")}$5:${RGC(code,"r10")}$34,{m}))')
    wf(ws,f"CK{y}",f'="{lab}"')
XA,XB=C0+3,C0+2+len(RGS)
cs={"type":"3_color_scale","min_type":"num","min_value":1,"mid_type":"num","mid_value":15.5,"max_type":"num","max_value":30,"min_color":"#63BE7B","mid_color":"#FFEB84","max_color":"#F8696B"}
for rg_ in(f"D{XA}:E{XB}",f"J{XA}:K{XB}"): ws.conditional_format(rg_,cs)
ws.merge_range(XB,1,XB,10,"Stats concédées et pertes de balle : 1er = celle qui en concède ou en perd le moins. Estimations : moyennes de la saison régulière ; sans avantage du terrain ni absences.",f_hint)
ws.set_row(XB,26)
# graphique : classement saison des deux équipes (barre longue = mieux classé)
chC=wb.add_chart({"type":"bar"})
chC.add_series({"name":f"='ANALYSE DU MATCH'!$D${C0+1}","categories":f"='ANALYSE DU MATCH'!$B${XA}:$B${XB}","values":f"='ANALYSE DU MATCH'!$CP${XA}:$CP${XB}","fill":{"color":"#274C77"},"gap":50})
chC.add_series({"name":f"='ANALYSE DU MATCH'!$H${C0+1}","categories":f"='ANALYSE DU MATCH'!$B${XA}:$B${XB}","values":f"='ANALYSE DU MATCH'!$CQ${XA}:$CQ${XB}","fill":{"color":"#F28E2B"}})
chC.set_title({"name":"Classement de la saison parmi 30 équipes — barre longue = mieux classé","name_font":{"size":10}})
chC.set_y_axis({"reverse":True,"num_font":{"size":8}}); chC.set_x_axis({"min":0,"max":30,"visible":False,"major_gridlines":{"visible":False}})
chC.set_legend({"position":"bottom"}); chC.set_size({"width":860,"height":410})
ws.insert_chart(C0-1,11,chC,{"x_offset":10,"y_offset":2,"object_position":2})
# estimations du match (rythme, points, total) : moyennes croisées corrigées de la moyenne de la ligue
PACEc,PTSc,PTCc=RGC("PACE","v"),RGC("PTS","v"),RGC("PTSC","v")
IX=lambda c,m:f'INDEX({RGq}${c}$5:${c}$34,{m})'
LGP=lambda c:f'{RGq}${c}$36'
wf(ws,"BK4",f'=IF(OR($BK$2=0,$BK$3=0),"",{IX(PACEc,"$BK$2")}+{IX(PACEc,"$BK$3")}-{LGP(PACEc)})')
wf(ws,"BK5",f'=IF(OR($BK$2=0,$BK$3=0),"",{IX(PTSc,"$BK$2")}+{IX(PTCc,"$BK$3")}-{LGP(PTSc)})')
wf(ws,"BK6",f'=IF(OR($BK$2=0,$BK$3=0),"",{IX(PTSc,"$BK$3")}+{IX(PTCc,"$BK$2")}-{LGP(PTSc)})')
wf(ws,"BK7",'=IF(OR(BK5="",BK6=""),"",BK5+BK6)')
wf(ws,"BK8",f'=IFERROR(SQRT({IX(HS,"$BK$2")}^2+{IX(HS,"$BK$3")}^2),"")')
# ---- ancien tableau de statistiques, conservé en colonnes masquées BE / BG : alimente forme, bilan et confrontations de la lecture automatique
for i,(lab_,fn) in enumerate(rowsF):
    x=15+i
    wf(ws,f"BE{x}",f'=IF($AD$3="","",{fn("$AD$3","$AD$4","Domicile")[1:]})',f_cc); wf(ws,f"BG{x}",f'=IF($AD$4="","",{fn("$AD$4","$AD$3","Extérieur")[1:]})',f_cc)
# ---------------- Lecture automatique : zone en haut à droite (colonnes L à V, lignes 3 à 10) ----------------
ws.merge_range(2,11,2,21,"LECTURE AUTOMATIQUE DU MATCH — règles simples sur les moyennes de la saison : ni prévision, ni probabilité",f_sec)
def txt2(r,formula,h=20):
    ws.merge_range(r-1,11,r-1,21,"",f_lec); ws.set_row(r-1,h); ws.write_formula(r-1,11,formula,f_lec)
dom,ext='$AD$5','$AD$6'
rN,rP=16+RGI["NET"],16+RGI["PACE"]
txt2(4,f'=IF($AD$2=0,"Choisissez un match.","Forme (5 derniers) : "&{dom}&" "&BE26&"  |  "&{ext}&" "&BG26&"   ·   Bilan : "&{dom}&" à dom. "&BE27&" ; "&{ext}&" à l\'ext. "&BG27&"   ·   Face à face : "&BE28)')
txt2(5,f'=IF(OR($AD$2=0,$BK$5=""),"","Points attendus : "&{dom}&" "&TEXT($BK$5,"0")&" – "&TEXT($BK$6,"0")&" "&{ext}&"   ·   total ≈ "&TEXT($BK$7,"0")&IF($BK$8="",""," (de "&TEXT($BK$7-$BK$8,"0")&" à "&TEXT($BK$7+$BK$8,"0")&")"))')
txt2(6,f'=IF(OR($AD$2=0,$BK$5=""),"","Rapport de force : "&IF(ABS($BK$5-$BK$6)<3,"équilibré",IF($BK$5>$BK$6,{dom},{ext})&IF(ABS($BK$5-$BK$6)<7," léger avantage"," net avantage")&" ("&TEXT(ABS($BK$5-$BK$6),"0.0")&" pts)")&"   ·   Net rating, rang : "&{dom}&" "&CI{rN}&"e / "&{ext}&" "&CM{rN}&"e")')
txt2(7,f'=IF(OR($AD$2=0,$BK$4=""),"","Rythme : "&{dom}&" "&TEXT(CH{rP},"0.0")&" ("&CI{rP}&"e) / "&{ext}&" "&TEXT(CL{rP},"0.0")&" ("&CM{rP}&"e) → probable "&TEXT($BK$4,"0.0")&" possessions (ligue "&TEXT({LGP(PACEc)},"0.0")&") : "&IF($BK$4>={LGP(PACEc)}+1.5,"plutôt rapide",IF($BK$4<={LGP(PACEc)}-1.5,"plutôt lent","dans la moyenne")))')
ab=lambda tc,st:f'_xlfn.TEXTJOIN(", ",TRUE,IF(({ABq}$B$5:$B$504={tc})*({st}),{ABq}$C$5:$C$504,""))'
outc=lambda tc:f'({ABq}$F$5:$F$504="Absent (Out)")'; wch=lambda tc:f'(({ABq}$F$5:$F$504="Très incertain (Doubtful)")+({ABq}$F$5:$F$504="Incertain (Questionable)"))'
for cell,tc,kind in(("BB2",dom,"out"),("BB3",dom,"w"),("BB4",ext,"out"),("BB5",ext,"w")):
    ws.write_array_formula(cell+":"+cell,'{=IFERROR('+ab(tc,outc(tc) if kind=="out" else wch(tc))+',"")}')
txt2(8,f'=IF($AD$2=0,"",IF(COUNTIF({ABq}$B$5:$B$504,{dom})+COUNTIF({ABq}$B$5:$B$504,{ext})=0,"Absences : aucun joueur listé dans le rapport officiel (match non couvert ou pas encore déclaré).","Absences — "&{dom}&" : OUT "&IF(LEN(BB2)=0,"aucun",BB2)&IF(LEN(BB3)=0,""," ; à surveiller "&BB3)&"   |   "&{ext}&" : OUT "&IF(LEN(BB4)=0,"aucun",BB4)&IF(LEN(BB5)=0,""," ; à surveiller "&BB5)))',h=32)
# points forts / faibles / chocs attaque-défense (rangs de la saison)
for cell,col,cond in(("BB6","CI","<=5"),("BB7","CI",">=26"),("BB8","CM","<=5"),("BB9","CM",">=26")):
    ws.write_array_formula(cell+":"+cell,'{=IFERROR(_xlfn.TEXTJOIN(", ",TRUE,IF(ISNUMBER('+col+'16:'+col+'30)*('+col+'16:'+col+'30'+cond+'),CK16:CK30&" ("&'+col+'16:'+col+'30&"e)","")),"")}')
pairs=[("PTS","PTSC","points"),("REB","REBC","rebonds"),("AST","ASTC","passes"),("3PM","3PMC","tirs à 3 points")]
def clash(att_col,def_col,att_t,def_t):
    parts=[]
    for a_,d_,lab_ in pairs:
        ra,rd=16+RGI[a_],16+RGI[d_]
        parts.append(f'IF(AND(ISNUMBER({att_col}{ra}),ISNUMBER({def_col}{rd})),IF(AND({att_col}{ra}<=10,{def_col}{rd}>=21),{att_t}&" : attaque "&"{lab_} ("&{att_col}{ra}&"e) face à la défense perméable de "&{def_t}&" ("&{def_col}{rd}&"e)",""),"")')
    return '=_xlfn.TEXTJOIN(" ; ",TRUE,'+",".join(parts)+')'
wf(ws,"BB10",clash("CI","CM",dom,ext)); wf(ws,"BB11",clash("CM","CI",ext,dom))
txt2(9,f'=IF($AD$2=0,"","Points forts (top 5) : "&{dom}&" "&IF(BB6="","aucun",BB6)&"  |  "&{ext}&" "&IF(BB8="","aucun",BB8)&"   ·   Points faibles (26e et +) : "&{dom}&" "&IF(BB7="","aucun",BB7)&"  |  "&{ext}&" "&IF(BB9="","aucun",BB9))',h=32)
txt2(10,f'=IF($AD$2=0,"","Chocs attaque / défense (top 10 face à 21e–30e) : "&IF(AND(BB10="",BB11=""),"aucun net",_xlfn.TEXTJOIN(" ; ",TRUE,BB10,BB11)))',h=32)
_CTb=q("CALCUL TABLEAU")
_mu='($BK$5-$BK$6+N('+_CTb+'$R$2))'; _sd='MAX(1,N('+_CTb+'$R$3))'
def _pb(k,side): return (f'(1-NORMSDIST(({k}-0.5-{_mu})/{_sd}))' if side=="d" else f'NORMSDIST((-{k}+0.5-{_mu})/{_sd})')
ws.set_row(10,24)
for _k,(_c,_f) in enumerate((("BT2","h15"),("BT3","a15"),("BT4","h20"),("BT5","a20"))):
    _kk=15 if _f.endswith("15") else 20; _sd_="d" if _f[0]=="h" else "e"
    wf(ws,_c,f'=IF(OR($AD$2=0,$BK$5=""),"",{_pb(_kk,_sd_)})')
f_bo=F(font_size=9,bold=True,align="center",valign="vcenter",border=1,border_color=LG)
wf(ws,"L11",'=IF($AD$2=0,"","Risque de « blow out » (écart final, estimation) :")',f_lec)
ws.merge_range(10,13,10,15,"",f_bo); wf(ws,"N11",f'=IF($BT$2="","",IF($BT$2>=0.6,"⚠ ","")&{dom}&" gagne de 15 pts ou plus : "&TEXT($BT$2,"0%"))',f_bo)
ws.merge_range(10,16,10,18,"",f_bo); wf(ws,"Q11",f'=IF($BT$3="","",IF($BT$3>=0.6,"⚠ ","")&{ext}&" gagne de 15 pts ou plus : "&TEXT($BT$3,"0%"))',f_bo)
ws.merge_range(10,19,10,21,"",f_bo); wf(ws,"T11",f'=IF($BT$4="","",IF(MAX($BT$4,$BT$5)>=0.6,"⚠ ","")&"20 pts ou plus : "&{dom}&" "&TEXT($BT$4,"0%")&" | "&{ext}&" "&TEXT($BT$5,"0%"))',f_bo)
for _rg,_ref in (("N11:P11","$BT$2"),("Q11:S11","$BT$3"),("T11:V11","MAX($BT$4,$BT$5)")):
    ws.conditional_format(_rg,{"type":"formula","criteria":f'=AND(ISNUMBER({_ref}),{_ref}>=0.7)',"format":wb.add_format({"bg_color":"#C00000","font_color":"#FFFFFF","bold":True}),"stop_if_true":True})
    ws.conditional_format(_rg,{"type":"formula","criteria":f'=AND(ISNUMBER({_ref}),{_ref}>=0.6)',"format":wb.add_format({"bg_color":"#F4B183","font_color":"#7F2704","bold":True}),"stop_if_true":True})
    ws.conditional_format(_rg,{"type":"formula","criteria":f'=AND(ISNUMBER({_ref}),{_ref}>=0.4)',"format":wb.add_format({"bg_color":"#FFF2CC"}),"stop_if_true":True})

# ---------------- TOP 10 des paris du match (cote minimale choisie, statistiques au choix) ----------------
SHCA="CALCUL ANALYSE"; wsCA=wb.add_worksheet(SHCA); wsCA.hide(); ca=wsCA; CAq=q(SHCA); AMq=q("ANALYSE DU MATCH")
ca.write(0,0,"CALCUL ANALYSE — aides du top 10 de l'onglet ANALYSE DU MATCH (masqué)",f_b)
ca.write(1,0,"marge supplémentaire",f_txt); wf(ca,"B2",f"=MAX(0,N({COq}$D$6))")
ca.write(2,0,"cote minimale",f_txt); wf(ca,"B3",f"=MAX(1.01,N({AMq}$D$9))")
ca.write(3,0,"échantillon minimum",f_txt); wf(ca,"B4",f"=MAX(1,N({AMq}$D$10))")
ca.write(4,0,"probabilité maximale",f_txt); wf(ca,"B5","=1/((1+B2)*B3)")
ca.write(5,0,"fréquence maximale",f_txt); wf(ca,"B6",f"={CALINV('B5')}")
for s_,st_ in enumerate(ST8):
    ca.write(7+s_,0,"inclus : "+st_,f_txt); wf(ca,f"B{8+s_}",f"={AMq}${TOG[STATS.index(st_)][0]}${TOG[STATS.index(st_)][1:]}")
SXR=21   # ligne (1-based) des index de colonnes
for s_,st_ in enumerate(ST8): wf(ca,f"{CN(14+s_)}{SXR}",f'=MATCH("{st_}",{HDRNAMES},0)')
ca.write(SXR-1,13,"Colonne de la stat. dans HISTORIQUE :",f_txt)
for c_,h_ in enumerate(["Slot","Côté","Rang joueur","","Équipe","Abr.","Adversaire","Abr. adv.","Joueur","ID","Ligne HIST.","Matchs","Statut officiel","Match"]): ca.write(SXR,c_,h_,f_h)
for c_,h_ in enumerate(["Meilleur score","Idx stat","Clé","Rang","Stat","Seuil","% saison","% 10 d."]): ca.write(SXR,54+c_,h_,f_h)
for j in range(1,21):
    x=SXR+1+j; side=(j-1)//10; r=(j-1)%10+1
    tm,ab,op,ao=(("$AD$5","$AD$3","$AD$6","$AD$4") if side==0 else ("$AD$6","$AD$4","$AD$5","$AD$3"))
    ca.write_number(x-1,0,j); ca.write_number(x-1,1,side); ca.write_number(x-1,2,r)
    wf(ca,f"E{x}",f'=IF({AMq}$AD$2=0,"",{AMq}{tm})'); wf(ca,f"F{x}",f'=IF(E{x}="","",{AMq}{ab})'); wf(ca,f"G{x}",f'=IF(E{x}="","",{AMq}{op})'); wf(ca,f"H{x}",f'=IF(E{x}="","",{AMq}{ao})')
    wf(ca,f"I{x}",f'=IF(E{x}="","",IF({r}>MIN(10,COUNTIFS({LROW("A")},E{x},{LROW("F")},1)),"",INDEX({LROW("B")},MATCH(E{x},{LROW("A")},0)+{r}-1)))')
    wf(ca,f"J{x}",f'=IF(I{x}="","",INDEX({LROW("C")},MATCH(E{x},{LROW("A")},0)+{r}-1))')
    wf(ca,f"K{x}",f'=IF(J{x}="","",IFERROR(MATCH(J{x},{rngH("E")},0),0))'); wf(ca,f"L{x}",f'=IF(J{x}="","",COUNTIF({rngH("E")},J{x}))')
    wf(ca,f"M{x}",f'=IF(I{x}="","",IFERROR(INDEX({ABq}$F$5:$F$504,MATCH(I{x},{ABq}$C$5:$C$504,0)),""))')
    for s,st_ in enumerate(ST8):
        cN,cT,cF,c10,cS=(CN(14+8*i+s) for i in range(5)); ix=f"${CN(14+s)}${SXR}"
        full=RNG(ix,f"$K{x}",f"$K{x}+$L{x}-1"); last=RNG(ix,f"$K{x}+$L{x}-MIN(10,$L{x})",f"$K{x}+$L{x}-1")
        kk=f"MAX(0,INT(($L{x}+2)*$B$6-1+0.000000001))"
        wf(ca,f"{cN}{x}",f'=IF(OR($J{x}="",$L{x}="",$B${8+s}<>"Oui",N($L{x})<$B$4,N($K{x})=0,$M{x}="Absent (Out)"),"",IF({kk}>=$L{x},0,LARGE({full},{kk}+1)+1))')
        lst=f"{LQ}${CN(26+s)}$3:${CN(26+s)}${2+len(THR_P[st_])}"
        wf(ca,f"{cT}{x}",f'=IF({cN}{x}="","",IF(COUNTIF({lst},">="&{cN}{x})=0,"",INDEX({lst},COUNTIF({lst},"<"&{cN}{x})+1)))')
        wf(ca,f"{cF}{x}",f'=IF({cT}{x}="","",COUNTIF({full},">="&{cT}{x})/$L{x})')
        wf(ca,f"{c10}{x}",f'=IF({cT}{x}="","",COUNTIF({last},">="&{cT}{x})/MIN(10,$L{x}))')
        wf(ca,f"{cS}{x}",f'=IF({cF}{x}="","",IF({cF}{x}<0.04,"",{cF}{x}*1000000+{c10}{x}*1000+$L{x}/100))')
    sA,sZ=CN(46),CN(53)
    wf(ca,f"BC{x}",f'=IF(COUNT({sA}{x}:{sZ}{x})=0,"",MAX({sA}{x}:{sZ}{x}))'); wf(ca,f"BD{x}",f'=IF(BC{x}="","",MATCH(BC{x},{sA}{x}:{sZ}{x},0))')
    wf(ca,f"BE{x}",f'=IF(BC{x}="","",BC{x}+(100-A{x})/1000000)'); wf(ca,f"BF{x}",f'=IF(BE{x}="","",RANK(BE{x},$BE${SXR+2}:$BE${SXR+21}))')
    wf(ca,f"BG{x}",f'=IF(BD{x}="","",INDEX(${sA}${SXR}:${sZ}${SXR},BD{x}))')   # (col. stat) remplacé ci-dessous par le nom
    wf(ca,f"BI{x}",f'=IF(BD{x}="","",INDEX($O$100:$V$100,BD{x}))')
    wf(ca,f"BJ{x}",f'=IF(BD{x}="","",INDEX({CN(22)}{x}:{CN(29)}{x},BD{x}))'); wf(ca,f"BK{x}",f'=IF(BD{x}="","",INDEX({CN(30)}{x}:{CN(37)}{x},BD{x}))'); wf(ca,f"BL{x}",f'=IF(BD{x}="","",INDEX({CN(38)}{x}:{CN(45)}{x},BD{x}))')
for s_,st_ in enumerate(ST8): ca.write_string(99,14+s_,st_)
ca.write(99,13,"Noms des statistiques :",f_txt)
# ---- affichage : TOP 10 DES PARIS DU MATCH, zone de droite (colonnes N à V, lignes 13 à 25)
ws=wsAM
f_lw=F(border=1,border_color=LG,valign="vcenter",text_wrap=True,font_size=9)
f_ccv=F(border=1,border_color=LG,align="center",valign="vcenter")
f_cdv=F(border=1,border_color=LG,align="center",valign="vcenter",num_format="0.00")
ws.merge_range(12,13,12,21,"",f_sec); wf(ws,"N13",'="TOP 10 DES PARIS DU MATCH — "&$AD$5&" – "&$AD$6&" : du plus sûr au moins sûr, cote estimée ≥ "&TEXT($D$9,"0.00")',f_sec)
ws.write_row(13,13,["Rang","Joueur","Équipe","Pari","% saison","% 10 d.","Cote estimée","Matchs","Points d'attention"],f_h)
for k in range(1,11):
    x=14+k; ws.set_row(x-1,26)
    wf(ws,f"CC{x}",f'=IFERROR(MATCH({k},{CAq}$BF${SXR+2}:$BF${SXR+21},0),"")')
    g=lambda c:f'INDEX({CAq}${c}${SXR+2}:${c}${SXR+21},$CC{x})'
    wf(ws,f"N{x}",f'=IF($CC{x}="","",{k})',f_ccv); wf(ws,f"O{x}",f'=IF($CC{x}="","",{g("I")})',f_t8n)
    wf(ws,f"P{x}",f'=IF($CC{x}="","",{g("F")})',f_ccv)
    wf(ws,f"Q{x}",f'=IF($CC{x}="","","+"&SUBSTITUTE(({g("BJ")}-0.5)&"",".",",")&" "&{g("BI")}&" (≥"&{g("BJ")}&")")',f_lw)
    wf(ws,f"R{x}",f'=IF($CC{x}="","",{g("BK")})',f_t8p); wf(ws,f"S{x}",f'=IF($CC{x}="","",{g("BL")})',f_t8p)
    wf(ws,f"T{x}",f'=IF($CC{x}="","",MAX(1.01,1/({CALP(f"R{x}",g("L"))}*(1+{CAq}$B$2))))',f_cdv); wf(ws,f"U{x}",f'=IF($CC{x}="","",{g("L")})',f_ccv)
    rk=f'INDEX({CPq}$K$360:$R$389,MATCH({g("H")},{CPq}$A$360:$A$389,0),MATCH({g("BI")},{CPq}$K$359:$R$359,0))'
    wf(ws,f"CD{x}",f'=IF($CC{x}="","",IFERROR("Déf. adverse : "&{rk}&"e/30"&IF({rk}<=8," (solide)",IF({rk}>=23," (perméable)","")),""))')
    wf(ws,f"CE{x}",f'=IF($CC{x}="","",IF(OR({g("M")}="",{g("M")}="Disponible (Available)",{g("M")}="Probable"),"","Statut : "&{g("M")}))')
    wf(ws,f"CF{x}",f'=IF($CC{x}="","",IF(N({g("L")})<15,"Échantillon : "&{g("L")}&" matchs",""))')
    wf(ws,f"V{x}",f'=IF($CC{x}="","",_xlfn.TEXTJOIN(" · ",TRUE,CD{x},CE{x},CF{x}))',f_lw)
pct_cf(ws,"R15:S24")
ws.merge_range(24,13,24,21,"Un pari par joueur : le palier le plus fréquent dont la cote ESTIMÉE reste au moins égale à la cote minimale. Cotes estimées (pas celles des bookmakers) ; fréquence passée ≠ probabilité.",f_hint)
ws.set_row(24,26)
ws.merge_range(65,1,65,21,"Sources et limites : moyennes et fréquences = journal des matchs 2026-27 (saison régulière) ; statuts = rapport officiel de blessures NBA lu à la dernière actualisation (il peut avoir changé depuis). Les cotes ne sont pas récupérées automatiquement : toutes les cotes sont des estimations. Aucune donnée n'est inventée ; sous 10 matchs, prudence.",f_hint)
ws.set_row(65,26)

