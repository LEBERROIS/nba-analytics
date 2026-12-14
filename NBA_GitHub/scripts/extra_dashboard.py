# ===================== TABLEAU DE BORD : présentation de la soirée (remplace l'ancien contenu) =====================
SHCT="CALCUL TABLEAU"; wsCT=wb.add_worksheet(SHCT); wsCT.hide(); CTq=q(SHCT); ct=wsCT
N_=q(SH_N); LQ=q(SH_L); ABq=q(SHN["AB"]); RGq=q(SHRG); CLq=q(SHN["CL"])
ws=wsDB; ws.hide_gridlines(2)
SEASq=f"{LQ}$P$2"
def ctw(cell,fm,fmt=None): wf(ct,cell,fm,fmt)
# ---------- paramètres observés (saison en cours, saison régulière) ----------
ct.write(0,0,"CALCUL TABLEAU — aides du TABLEAU DE BORD (masqué)",f_b)
def lieu_dom(): return f'({eqc("Saison")}={SEASq})*({eqc("Compétition")}="Saison régulière")*({eqc("Lieu")}="Domicile")'
def all_rs(): return f'({eqc("Saison")}={SEASq})*({eqc("Compétition")}="Saison régulière")'
ct.write(1,15,"Avantage du terrain (pts)",f_txt); ctw("R2",f'=IFERROR((SUMIFS({eqc("PTS éq.")},{eqc("Saison")},{SEASq},{eqc("Compétition")},"Saison régulière",{eqc("Lieu")},"Domicile")-SUMIFS({eqc("PTS conc.")},{eqc("Saison")},{SEASq},{eqc("Compétition")},"Saison régulière",{eqc("Lieu")},"Domicile"))/COUNTIFS({eqc("Saison")},{SEASq},{eqc("Compétition")},"Saison régulière",{eqc("Lieu")},"Domicile"),0)')
ct.write(2,15,"Écart-type de la marge (pts)",f_txt); ct.write_array_formula("R3:R3",'{=IFERROR(STDEV(IF('+lieu_dom()+f',{eqc("PTS éq.")}-{eqc("PTS conc.")})),12)'+'}')
ct.write(3,15,"Écart-type du total du match",f_txt); ct.write_array_formula("R4:R4",'{=IFERROR(STDEV(IF('+lieu_dom()+f',{eqc("PTS éq.")}+{eqc("PTS conc.")})),20)'+'}')
ct.write(4,15,"Écart-type des points d'une équipe",f_txt); ct.write_array_formula("R5:R5",'{=IFERROR(STDEV(IF('+all_rs()+f',{eqc("PTS éq.")})),12)'+'}')
ct.write(5,15,"Cote équitable minimale (réglage)",f_txt)
ct.write(6,15,"Probabilité maximale correspondante",f_txt); ctw("R7",'=1/MAX(1.05,N(R6))')
ct.write(7,15,"z (queue)",f_txt); ctw("R8",'=NORMSINV(1-R7)')
ct.write(8,15,"Rythme moyen de la ligue",f_txt); ctw("R9",f'={RGq}${RGC("PACE","v")}$36')
# ---------- matchs de la nuit (16 emplacements) ----------
ct.write_row(1,0,["i","Domicile","Extérieur","Abr. dom.","Abr. ext.","Heure","Pts dom (croisé)","Pts ext (croisé)","Pts dom (+terrain)","Pts ext (−terrain)","Écart attendu (dom − ext)","Total attendu","P(victoire dom.)","Rythme","Absents dom. (majeurs)","Absents ext. (majeurs)","","","Incertains dom.","Incertains ext."],f_h)
for i in range(1,17):
    x=2+i; r_=9+i
    ct.write_number(x-1,0,i)
    ctw(f"B{x}",f'=IF({N_}$C${r_}="","",{N_}$C${r_})'); ctw(f"C{x}",f'=IF({N_}$H${r_}="","",{N_}$H${r_})')
    ctw(f"D{x}",f'=IF({N_}$Q${r_}="","",{N_}$Q${r_})'); ctw(f"E{x}",f'=IF({N_}$R${r_}="","",{N_}$R${r_})'); ctw(f"F{x}",f'=IF({N_}$B${r_}="","",{N_}$B${r_})')
    ctw(f"G{x}",f'=IF(OR(B{x}="",{N_}$W${r_}=""),"",{N_}$W${r_})'); ctw(f"H{x}",f'=IF(OR(B{x}="",{N_}$X${r_}=""),"",{N_}$X${r_})')
    ctw(f"I{x}",f'=IF(G{x}="","",G{x}+$R$2/2)'); ctw(f"J{x}",f'=IF(H{x}="","",H{x}-$R$2/2)')
    ctw(f"K{x}",f'=IF(I{x}="","",I{x}-J{x})'); ctw(f"L{x}",f'=IF(I{x}="","",I{x}+J{x})')
    ctw(f"M{x}",f'=IF(K{x}="","",NORMSDIST(K{x}/$R$3))'); ctw(f"N{x}",f'=IF(B{x}="","",IF({N_}$V${r_}="","",{N_}$V${r_}))')
    for col,tm in(("O","B"),("P","C")):
        ct.write_array_formula(f"{col}{x}:{col}{x}",'{=IF('+tm+str(x)+'="","",_xlfn.TEXTJOIN(", ",TRUE,IF(($A$402:$A$901='+tm+str(x)+')*($F$402:$F$901=1),$B$402:$B$901,"")))}')
    for col,tm in(("S","B"),("T","C")):
        ct.write_array_formula(f"{col}{x}:{col}{x}",'{=IF('+tm+str(x)+'="","",_xlfn.TEXTJOIN(", ",TRUE,IF(($A$402:$A$901='+tm+str(x)+')*($G$402:$G$901=1),$B$402:$B$901,"")))}')
# absents « majeurs » : top 7 des minutes de l'équipe (le statut de titulaire n'existe pas dans les sources)
ct.write_row(400,0,["Équipe","Joueur","Statut","ID","Rang minutes équipe","Out/Doubtful majeur","Incertain majeur"],f_h)
for k in range(500):
    x=402+k; r_=5+k
    ctw(f"A{x}",f'=IF({ABq}$B${r_}="","",{ABq}$B${r_})'); ctw(f"B{x}",f'=IF(A{x}="","",{ABq}$C${r_})'); ctw(f"C{x}",f'=IF(A{x}="","",{ABq}$F${r_})')
    ctw(f"D{x}",f'=IF(B{x}="","",IFERROR(INDEX({LQ}$C$2:$C$2000,MATCH(B{x},{LQ}$B$2:$B$2000,0)),0))')
    ctw(f"E{x}",f'=IF(D{x}="","",IFERROR(INDEX({LQ}$BJ$2:$BJ$2000,MATCH(D{x},{LQ}$C$2:$C$2000,0)),99))')
    ctw(f"F{x}",f'=IF(E{x}="",0,IF(AND(N(E{x})<=7,OR(C{x}="Absent (Out)",C{x}="Très incertain (Doubtful)")),1,0))')
    ctw(f"G{x}",f'=IF(E{x}="",0,IF(AND(N(E{x})<=7,C{x}="Incertain (Questionable)"),1,0))')
# ---------- 10 variantes de pari par match ----------
V0=30
ct.write_row(V0-2,0,["Match i","Variante","Groupe","μ","σ","Sens (+1 plus / −1 moins)","Ligne","Probabilité","Libellé","Valide","Score","Lecture"],f_h)
VAR=[(1,"win_d",1),(2,"win_e",1),(3,"hc_d",2),(4,"hc_e",2),(5,"tot_o",3),(6,"tot_u",3),(7,"td_o",4),(8,"td_u",4),(9,"te_o",5),(10,"te_u",5)]
GL={1:"Vainqueur",2:"Handicap",3:"Total du match",4:"Total équipe à domicile",5:"Total équipe à l'extérieur"}
for i in range(1,17):
    m=2+i
    for v,code,g in VAR:
        x=V0+(i-1)*10+v-1; ct.write_number(x-1,0,i); ct.write_string(x-1,1,code); ct.write_number(x-1,2,g)
        dom,ext=f"$B${m}",f"$C${m}"
        if code in("win_d","win_e"):
            ctw(f"H{x}",f'=IF($B${m}="","",{"$M$"+str(m)  if code=="win_d" else "1-$M$"+str(m)})')
            nm=dom if code=="win_d" else ext
            ctw(f"I{x}",f'=IF(H{x}="","","Vainqueur : "&{nm})')
            ctw(f"J{x}",f'=IF(H{x}="",0,IF(AND(H{x}>0,1/H{x}>=$R$6-0.0000001),1,0))')
            ctw(f"L{x}",f'=IF(H{x}="","","écart attendu : "&{dom}&" "&TEXT($K${m},"+0.0;-0.0"))')
        else:
            if code=="hc_d": mu=f"$K${m}"; sd="$R$3"; over=True
            elif code=="hc_e": mu=f"-$K${m}"; sd="$R$3"; over=True
            elif code=="tot_o": mu=f"$L${m}"; sd="$R$4"; over=True
            elif code=="tot_u": mu=f"$L${m}"; sd="$R$4"; over=False
            elif code=="td_o": mu=f"$I${m}"; sd="$R$5"; over=True
            elif code=="td_u": mu=f"$I${m}"; sd="$R$5"; over=False
            elif code=="te_o": mu=f"$J${m}"; sd="$R$5"; over=True
            else: mu=f"$J${m}"; sd="$R$5"; over=False
            ctw(f"D{x}",f'=IF($B${m}="","",{mu})'); ctw(f"E{x}",f'=IF($B${m}="","",{sd})'); ct.write_number(x-1,5,1 if over else -1)
            vv=f"(D{x}+IF(F{x}=1,1,-1)*E{x}*$R$8)"
            if over: ctw(f"G{x}",f'=IF(D{x}="","",IF(INT({vv})+0.5>={vv},INT({vv})+0.5,INT({vv})+1.5))')
            else: ctw(f"G{x}",f'=IF(D{x}="","",IF(INT({vv})+0.5<={vv},INT({vv})+0.5,INT({vv})-0.5))')
            ctw(f"H{x}",f'=IF(G{x}="","",IF(F{x}=1,1-NORMSDIST((G{x}-D{x})/E{x}),NORMSDIST((G{x}-D{x})/E{x})))')
            ctw(f"J{x}",f'=IF(H{x}="",0,IF(AND(H{x}>0,1/H{x}>=$R$6-0.0000001),1,0))')
            if code in("hc_d","hc_e"):
                nm=dom if code=="hc_d" else ext
                ctw(f"I{x}",f'=IF(G{x}="","",{nm}&" "&IF(G{x}<0,"+"&TEXT(-G{x},"0.0"),"−"&TEXT(G{x},"0.0"))&" (handicap)")')
                ctw(f"L{x}",f'=IF(G{x}="","","écart attendu : "&{nm}&" "&TEXT(D{x},"+0.0;-0.0"))')
            elif code in("tot_o","tot_u"):
                ctw(f"I{x}",f'=IF(G{x}="","","Total du match : "&IF(F{x}=1,"plus","moins")&" de "&TEXT(G{x},"0.0")&" pts")')
                ctw(f"L{x}",f'=IF(G{x}="","","total attendu ≈ "&TEXT(D{x},"0"))')
            else:
                nm=dom if code in("td_o","td_u") else ext
                ctw(f"I{x}",f'=IF(G{x}="","",{nm}&" : "&IF(F{x}=1,"plus","moins")&" de "&TEXT(G{x},"0.0")&" pts")')
                ctw(f"L{x}",f'=IF(G{x}="","",{nm}&" attendu ≈ "&TEXT(D{x},"0")&" pts")')
        ctw(f"K{x}",f'=IF(J{x}=1,H{x}+ROW()/1000000000,"")')
VE=V0+160-1
# ---------- meilleur pari par (match, groupe) puis classement ----------
G0=210
ct.write_row(G0-2,0,["Match i","Groupe","Meilleur score","Ligne variante","Libellé","Probabilité","Lecture","Match","Score global","Rang"],f_h)
for i in range(1,17):
    for g in range(1,6):
        x=G0+(i-1)*5+g-1; ct.write_number(x-1,0,i); ct.write_number(x-1,1,g)
        ctw(f"C{x}",f'=IF($B${2+i}="","",IFERROR(_xlfn.MAXIFS($K${V0}:$K${VE},$A${V0}:$A${VE},A{x},$C${V0}:$C${VE},B{x}),""))')
        ctw(f"D{x}",f'=IF(OR(C{x}="",C{x}=0),"",MATCH(C{x},$K${V0}:$K${VE},0))')
        for col,src in(("E","I"),("F","H"),("G","L")): ctw(f"{col}{x}",f'=IF(D{x}="","",INDEX(${src}${V0}:${src}${VE},D{x}))')
        ctw(f"H{x}",f'=IF(D{x}="","",$C${2+i}&" – "&$B${2+i}&"  ("&TEXT($F${2+i},"hh:mm")&")")')
        ctw(f"I{x}",f'=IF(D{x}="","",F{x}+(1000-ROW())/1000000000)')
GE=G0+80-1
for i in range(1,17):
    for g in range(1,6):
        x=G0+(i-1)*5+g-1; ctw(f"J{x}",f'=IF(I{x}="","",RANK(I{x},$I${G0}:$I${GE}))')
# ====================================================================== AFFICHAGE
f_nt=F(italic=True,font_color="#555555",font_size=9,text_wrap=True,valign="vcenter")
f_sm=F(text_wrap=True,valign="vcenter",border=1,border_color=LG,font_size=9)
f_big=F(bold=True,border=1,border_color=LG,align="center",num_format="0%")
f_cod=F(border=1,border_color=LG,align="center",num_format="0.00")
ws.set_column(0,0,2); ws.set_column(1,1,16); ws.set_column(2,3,24); ws.set_column(4,4,24); ws.set_column(5,5,11); ws.set_column(6,6,14); ws.set_column(7,7,10); ws.set_column(8,11,24); ws.set_column(26,60,8,None,{"hidden":True})
bar(ws,10,"LA SOIRÉE NBA : matchs, vainqueur estimé et déroulement probable",1,11)
ws.merge_range(11,1,11,11,"",f_nt); wf(ws,"B12",f'="Nuit NBA du "&IF({N_}$C$4="","—",TEXT({N_}$C$4,"dd/mm/yyyy"))&" · "&{N_}$C$6&" match(s) · heures de France · estimations à partir des moyennes de la saison (attaque et défense croisées, avantage du terrain observé : "&TEXT({CTq}$R$2,"+0.0")&" pt), pas des probabilités garanties"',f_nt)
ws.write_row(12,1,["Heure (France)","Domicile","Extérieur","Vainqueur estimé","Chances","Score probable","Total","Résumé du match probable (estimation)"],f_h)
ws.merge_range(12,8,12,11,"Résumé du match probable (estimation)",f_h); ws.set_row(12,30)
for i in range(1,16):
    x=14+i-1; m=2+i; r_=x-1; ws.set_row(r_,46)
    wf(ws,f"B{x}",f'=IF({CTq}$B${m}="","",{CTq}$F${m})',F(num_format="hh:mm",border=1,border_color=LG,align="center",valign="vcenter"))
    wf(ws,f"C{x}",f'=IF({CTq}$B${m}="","",{CTq}$B${m})',F(border=1,border_color=LG,valign="vcenter")); wf(ws,f"D{x}",f'=IF({CTq}$B${m}="","",{CTq}$C${m})',F(border=1,border_color=LG,valign="vcenter"))
    wf(ws,f"E{x}",f'=IF({CTq}$M${m}="","",IF({CTq}$M${m}>=0.5,{CTq}$B${m},{CTq}$C${m}))',F(bold=True,border=1,border_color=LG,valign="vcenter"))
    wf(ws,f"F{x}",f'=IF({CTq}$M${m}="","",MAX({CTq}$M${m},1-{CTq}$M${m}))',F(bold=True,border=1,border_color=LG,align="center",valign="vcenter",num_format="0%"))
    wf(ws,f"G{x}",f'=IF({CTq}$I${m}="","",ROUND({CTq}$I${m},0)&" – "&ROUND({CTq}$J${m},0))',F(border=1,border_color=LG,align="center",valign="vcenter"))
    wf(ws,f"H{x}",f'=IF({CTq}$L${m}="","",ROUND({CTq}$L${m},0))',F(border=1,border_color=LG,align="center",valign="vcenter"))
    eq=f'IF(ABS({CTq}$K${m})<3,"match très serré",IF(ABS({CTq}$K${m})<7,"avantage modéré pour "&E{x},"net avantage pour "&E{x}))'
    ry=f'IF({CTq}$N${m}="","",IF({CTq}$N${m}>={CTq}$R$9+1.5," · rythme plutôt rapide (≈"&TEXT({CTq}$N${m},"0")&" poss.)",IF({CTq}$N${m}<={CTq}$R$9-1.5," · rythme plutôt lent (≈"&TEXT({CTq}$N${m},"0")&" poss.)"," · rythme moyen")))'
    ab=(f'IF(LEN({CTq}$O${m})+LEN({CTq}$P${m})=0,"",". Absents majeurs : "&IF(LEN({CTq}$O${m})=0,"",{CTq}$B${m}&" : "&{CTq}$O${m})&IF(AND(LEN({CTq}$O${m})>0,LEN({CTq}$P${m})>0)," | ","")&IF(LEN({CTq}$P${m})=0,"",{CTq}$C${m}&" : "&{CTq}$P${m}))')
    ic=(f'IF(LEN({CTq}$S${m})+LEN({CTq}$T${m})=0,"",". Incertains (majeurs) : "&IF(LEN({CTq}$S${m})=0,"",{CTq}$B${m}&" : "&{CTq}$S${m})&IF(AND(LEN({CTq}$S${m})>0,LEN({CTq}$T${m})>0)," | ","")&IF(LEN({CTq}$T${m})=0,"",{CTq}$C${m}&" : "&{CTq}$T${m}))')
    ws.merge_range(r_,8,r_,11,"",f_sm)
    wf(ws,f"I{x}",f'=IF({CTq}$M${m}="","",PROPER(LEFT({eq},1))&MID({eq},2,200)&" ("&TEXT(MAX({CTq}$M${m},1-{CTq}$M${m}),"0%")&" pour "&E{x}&")"&{ry}&" · total ≈ "&ROUND({CTq}$L${m},0)&{ab}&{ic})',f_sm)
ws.merge_range(29,1,29,11,"Lecture : « Chances » = probabilité estimée de victoire d'après l'écart de points attendu et la dispersion réelle des résultats de la saison. Aucune absence n'est prise en compte dans le calcul : elle est seulement signalée (joueurs majeurs = top 7 des minutes de l'équipe ; le statut de titulaire n'existe pas dans les données). Estimations, pas des cotes ni des probabilités garanties.",f_nt); ws.set_row(29,34)
# ---------- top 15 paris d'équipe ----------
bar(ws,31,"MON TOP 15 DES PARIS D'ÉQUIPE DE LA SOIRÉE (estimation à partir de l'historique, sans cotes de bookmaker)",1,11)
ws.merge_range(32,1,32,2,"Cote équitable minimale",f_lbl); ws.write_number(32,3,1.40,F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,num_format="0.00",align="center"))
ws.merge_range(32,4,32,11,"← un seul pari par match et par type (vainqueur, handicap, total du match, total de chaque équipe), le plus sûr dont la cote équitable (1 ÷ probabilité estimée) est au moins égale à ce minimum ; classement du plus sûr au moins sûr.",f_nt)
wf(ct,"R6","="+q("TABLEAU DE BORD")+"$D$33")
ws.write_row(33,1,["Rang","Match","","Pari","Probabilité","Cote équitable","","Estimation de base"],f_h); ws.merge_range(33,2,33,3,"Match",f_h); ws.merge_range(33,5,33,5,"Probabilité estimée",f_h) if False else None
ws.write(33,5,"Probabilité",f_h); ws.write(33,6,"Cote équitable",f_h); ws.write(33,7,"",f_h); ws.merge_range(33,8,33,11,"Estimation de base",f_h)
ws.write(33,4,"Pari",f_h)
for k in range(1,16):
    x=35+k-1; r_=x-1
    wf(ct,f"L{G0+k-1}",f'=IFERROR(MATCH({k},$J${G0}:$J${GE},0),"")') if False else None
    ix=f'MATCH({k},{CTq}$J${G0}:$J${GE},0)'; g=lambda c:f'INDEX({CTq}${c}${G0}:${c}${GE},{ix})'
    ws.set_row(r_,28)
    wf(ws,f"B{x}",f'=IFERROR(IF({ix}>0,{k},""),"")',F(border=1,border_color=LG,align="center",valign="vcenter"))
    ws.merge_range(r_,2,r_,3,"",f_sm); wf(ws,f"C{x}",f'=IFERROR({g("H")},"")',f_sm)
    wf(ws,f"E{x}",f'=IFERROR({g("E")},"")',F(bold=True,border=1,border_color=LG,text_wrap=True,valign="vcenter",font_size=9))
    wf(ws,f"F{x}",f'=IFERROR({g("F")},"")',F(bold=True,border=1,border_color=LG,align="center",valign="vcenter",num_format="0%"))
    wf(ws,f"G{x}",f'=IFERROR(1/{g("F")},"")',F(border=1,border_color=LG,align="center",valign="vcenter",num_format="0.00"))
    ws.write_blank(r_,7,None,f_sm); ws.merge_range(r_,8,r_,11,"",f_sm); wf(ws,f"I{x}",f'=IFERROR({g("G")},"")',f_sm)
pct_cf(ws,"F35:F49")
ws.merge_range(49,1,49,11,"Méthode : loi normale autour des points attendus de chaque équipe, avec les écarts-types observés cette saison (marge, total du match, points d'une équipe). Les lignes (handicaps, totaux) sont choisies automatiquement ; Winamax peut proposer d'autres lignes. Les cotes équitables n'incluent AUCUNE marge de bookmaker. Envoyez-moi des captures de cotes d'équipe (onglet COTES À M'ENVOYER) pour que je les compare.",f_nt); ws.set_row(49,34)
# ---------- classements ----------
bar(ws,51,"CLASSEMENTS DES CONFÉRENCES (saison régulière en cours)",1,11)
ws.write(52,1,"Rang",f_h); ws.merge_range(52,2,52,3,"Conférence Est",f_h); ws.write(52,4,"V",f_h); ws.write(52,5,"D",f_h); ws.write(52,6,"% V",f_h)
ws.write(52,7,"Rang",f_h); ws.merge_range(52,8,52,9,"Conférence Ouest",f_h); ws.write(52,10,"V",f_h); ws.write(52,11,"D",f_h)
ws.write(52,12,"% V",f_h)
ws.set_column(12,12,10)
for k in range(1,16):
    x=54+k-1; r_=x-1; er=10+k; wr=30+k
    ws.write_number(r_,1,k,f_cc); ws.merge_range(r_,2,r_,3,"",f_c); wf(ws,f"C{x}",f"={CLq}$C${er}",f_c)
    wf(ws,f"E{x}",f"={CLq}$D${er}",f_cc); wf(ws,f"F{x}",f"={CLq}$E${er}",f_cc); wf(ws,f"G{x}",f"={CLq}$F${er}",f_pc)
    ws.write_number(r_,7,k,f_cc); ws.merge_range(r_,8,r_,9,"",f_c); wf(ws,f"I{x}",f"={CLq}$C${wr}",f_c)
    wf(ws,f"K{x}",f"={CLq}$D${wr}",f_cc); wf(ws,f"L{x}",f"={CLq}$E${wr}",f_cc); wf(ws,f"M{x}",f"={CLq}$F${wr}",f_pc)
pct_cf(ws,"G54:G68"); pct_cf(ws,"M54:M68")
ws.freeze_panes(10,0)
