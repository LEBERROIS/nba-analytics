# ===================== TENDANCES DE LA NUIT et TENDANCES PARIS : même tableau (Période 1 / Période 2, cote mélangée) =====================
# Règle : le filtre « fréquence minimum » garde les joueurs dont les DEUX périodes atteignent le seuil ; le classement et la cote estimée
# utilisent le mélange 50/50 des deux fréquences (comme le font les bookmakers : saison et forme récente dans une même estimation).
NQ=q(SH_N); COs=q("COTES ET SEUILS")
f_in_c=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,align="center")
f_in_pc=F(bg_color="#FFF6D6",border=1,border_color="#C9A400",bold=True,align="center",num_format="0%")
f_lb=F(bold=True,bg_color=GRY,border=1,border_color=LG,valign="vcenter")
f_cv=F(align="center",valign="vcenter")
f_cn=F(valign="vcenter")
f_ck=F(align="center",valign="vcenter",num_format="0.00",bold=True)
f_pcn=F(align="center",valign="vcenter",num_format="0.0%")
f_rl=F(italic=True,font_color="#555555",font_size=9,text_wrap=True,valign="top",bg_color="#F7F9FC",border=1,border_color=LG)
def tend_sheet(ws,kind):
    isN=(kind=="N"); NC=12 if isN else 13       # dernière colonne du tableau (index)
    title="TENDANCES DE LA NUIT — joueurs des équipes qui jouent la prochaine nuit NBA" if isN else "TENDANCES PARIS — joueurs atteignant régulièrement un seuil (saison 2026-27, saison régulière)"
    hdr_title(ws,title,16 if isN else NC)
    warn=("Même principe que TENDANCES PARIS, limité aux équipes du programme de la nuit (date choisie dans MATCHS DE LA NUIT, cellule C4). Fréquences historiques, PAS des probabilités ni des conseils de pari. Aucune absence n'est prise en compte : vérifiez la disponibilité des joueurs." if isN else
          "Classement des fréquences historiques observées. Ce n'est PAS une recommandation de pari ni une probabilité : toujours lire la taille de l'échantillon. « vs adversaire » : toutes saisons de l'archive.")
    ws.merge_range(2,1,2,NC,warn,f_warn); ws.set_row(2,32)
    # ---- saisies : à gauche (libellé en C, case en D:E), à droite (libellé en F:H, case en I:J)
    def inL(r,label,val,fmt=f_in_c,dv=None):
        ws.write(r,2,label,f_lb); ws.merge_range(r,3,r,4,"",fmt)
        (ws.write_number if isinstance(val,(int,float)) else ws.write_string)(r,3,val,fmt)
        if dv: ws.data_validation(r,3,r,3,dv)
    def inR(r,label,val,fmt=f_in_c,dv=None,c2=9):
        ws.merge_range(r,5,r,7,label,f_lb); ws.merge_range(r,8,r,c2,"",fmt)
        (ws.write_number if isinstance(val,(int,float)) else ws.write_string)(r,8,val,fmt)
        if dv: ws.data_validation(r,8,r,8,dv)
    inL(3,"Statistique","PTS",dv={"validate":"list","source":f"={LQ}$Y$2:$Y$9"})
    inL(4,"Seuil (≥)",20,dv={"validate":"list","source":f"=OFFSET({LQ}$AA$3,0,MATCH($D$4,{LQ}$AA$1:$AT$1,0)-1,INDEX({LQ}$AA$2:$AT$2,MATCH($D$4,{LQ}$AA$1:$AT$1,0)),1)","error_type":"warning"})
    inR(3,"Matchs minimum",5)
    inR(4,"Fréquence minimum (2 périodes)",0.7,f_in_pc,dv={"validate":"list","source":"=$AY$1:$AY$11","error_type":"information","error_title":"Fréquence minimum","error_message":"Une autre valeur entre 0 % et 100 % est acceptée.","input_title":"Fréquence minimum","input_message":"Seuls les joueurs dont les DEUX périodes atteignent ce % sont listés."})
    for i in range(11): ws.write_number(i,50,i/10,F(num_format="0%"))
    rule=("Règle : le filtre garde les joueurs dont les DEUX périodes atteignent la fréquence minimum. Le classement et la cote estimée utilisent le mélange 50/50 des deux périodes (cote calée sur de vraies cotes Winamax, écart typique ≈ 25 %, pas la cote d'un bookmaker).")
    rule_s=("Filtre : fréquence ≥ minimum sur les DEUX périodes. Classement et cote : mélange 50/50 (cote calée sur de vraies cotes Winamax, écart ≈ 25 %, ≠ cote bookmaker).")
    if isN:
        ws.write(5,2,"Nuit NBA du",f_lb); ws.merge_range(5,3,5,4,"",F(num_format="dd/mm/yyyy",bold=True,border=1,border_color=LG,align="center")); wf(ws,"D6",f'={NQ}$C$4',F(num_format="dd/mm/yyyy",bold=True,border=1,border_color=LG,align="center"))
        ws.merge_range(9,15,9,16,"Matchs de la nuit",f_sec)
        for i in range(1,17):
            wf(ws,f"P{10+i}",f'=IF({NQ}$C${9+i}="","",{NQ}$C${9+i}&" – "&{NQ}$H${9+i})',f_c); wf(ws,f"Q{10+i}",f'=IF({NQ}$B${9+i}="","",{NQ}$B${9+i})',F(num_format="ddd dd/mm hh:mm",border=1,border_color=LG))
        # équipes de la nuit seulement (liste compactée dans BA)
        for i in range(16):
            wf(ws,f"AZ{2+i}",f'=IF({NQ}$Q${10+i}="","",IFERROR(INDEX({LQ}$H$2:$H$31,MATCH({NQ}$Q${10+i},{LQ}$G$2:$G$31,0)),""))')
            wf(ws,f"AZ{18+i}",f'=IF({NQ}$R${10+i}="","",IFERROR(INDEX({LQ}$H$2:$H$31,MATCH({NQ}$R${10+i},{LQ}$G$2:$G$31,0)),""))')
        for k in range(1,33):
            wf(ws,f"BA{1+k}",f'=IFERROR(INDEX($AZ$2:$AZ$33,AGGREGATE(15,6,(ROW($AZ$2:$AZ$33)-1)/($AZ$2:$AZ$33<>""),{k})),"")')
        ws.write_string(0,52,"Toutes")
        _src="=OFFSET($BA$1,0,0,1+COUNTIF($BA$2:$BA$33,\"?*\"),1)"
    else:
        ws.write(5,2,"Adversaire (optionnel)",f_lb); ws.merge_range(5,3,5,4,"",f_in_c); ws.write_string(5,3,"Tous les adversaires",f_in_c); ws.data_validation(5,3,5,3,{"validate":"list","source":f"={LQ}$AX$2:$AX$32"})
        for i in range(30): wf(ws,f"AZ{2+i}",f'={LQ}$H${2+i}')
        ws.write_string(0,51,"Toutes")
        _src="=$AZ$1:$AZ$31"
    inR(5,"Équipe 1 (Toutes = aucune)","Toutes",dv={"validate":"list","source":_src},c2=10)
    inR(6,"Équipe 2 (Toutes = aucune)","Toutes",dv={"validate":"list","source":_src},c2=10)
    ws.merge_range(6,1,8,4,rule_s,f_rl)
    for _r in (6,7,8): ws.set_row(_r,24)
    # choix des deux périodes directement au-dessus des colonnes concernées
    ws.merge_range(7,5,7,6,"Période 1 (à choisir)",F(italic=True,font_size=9,align="center",font_color="#555555")); ws.merge_range(7,7,7,8,"Période 2 (à choisir)",F(italic=True,font_size=9,align="center",font_color="#555555"))
    for c0_,v_ in ((5,"10 derniers matchs"),(7,"Saison complète")):
        ws.merge_range(8,c0_,8,c0_+1,"",f_in_c); ws.write_string(8,c0_,v_,f_in_c)
        ws.data_validation(8,c0_,8,c0_,{"validate":"list","source":f"={LQ}$U$2:$U$5"})
    # ---- cases d'aide cachées (colonnes AW et suivantes)
    wf(ws,"AW3",f'=MATCH($D$4,{q(SH_A)}$A$4:${LASTC}$4,0)')
    wf(ws,"AW4",'=IF($F$9="Saison complète",9999,VALUE(LEFT($F$9,FIND(" ",$F$9)-1)))'); wf(ws,"AW5",'=IF($H$9="Saison complète",9999,VALUE(LEFT($H$9,FIND(" ",$H$9)-1)))')
    if not isN:
        wf(ws,"AW6",f'=IF($D$6="Tous les adversaires","Tous",INDEX({LQ}$G$2:$G$31,MATCH($D$6,{LQ}$H$2:$H$31,0)))')
    wf(ws,"AW7",f'=IF($I$6="Toutes","",INDEX({LQ}$G$2:$G$31,MATCH($I$6,{LQ}$H$2:$H$31,0)))'); wf(ws,"AW8",f'=IF($I$7="Toutes","",INDEX({LQ}$G$2:$G$31,MATCH($I$7,{LQ}$H$2:$H$31,0)))')
    # ---- largeurs
    if isN: widths=[(1,6),(2,26),(3,7),(4,16),(5,11),(6,9),(7,11),(8,9),(9,8),(10,9),(11,10),(12,10),(13,2),(14,2),(15,40),(16,16)]
    else: widths=[(1,6),(2,26),(3,7),(4,14),(5,11),(6,9),(7,11),(8,9),(9,9),(10,9),(11,10),(12,9),(13,10)]
    for c_,w_ in widths: ws.set_column(c_,c_,w_)
    ws.set_column(26,60,8,None,{"hidden":True})
    # ---- aides par joueur (colonnes AA…AT, lignes 60 et suivantes)
    QN=f"{NQ}$Q$10:$Q$25"; RN=f"{NQ}$R$10:$R$25"
    lo,hi=60,60+len(HP)-1
    st=lambda a,b:f'INDEX(INDEX({fH2},0,$AW$3),{a}):INDEX(INDEX({fH2},0,$AW$3),{b})'
    for k,(i_,nm_,ab_) in enumerate(HP):
        x=60+k
        ws.write_number(x-1,26,i_); ws.write_string(x-1,27,nm_); ws.write_string(x-1,28,ab_)
        wf(ws,f"AD{x}",f'=IFERROR(MATCH(AA{x},{rngH("E")},0),0)'); wf(ws,f"AE{x}",f'=COUNTIF({rngH("E")},AA{x})')
        if isN: wf(ws,f"AF{x}",f'=IF(COUNTIF({QN},AC{x})+COUNTIF({RN},AC{x})>0,IF(AND($AW$7="",$AW$8=""),1,IF(OR(AC{x}=$AW$7,AC{x}=$AW$8),1,0)),0)')
        else: wf(ws,f"AF{x}",f'=IF(AND($AW$7="",$AW$8=""),1,IF(OR(AC{x}=$AW$7,AC{x}=$AW$8),1,0))')
        wf(ws,f"AG{x}",f'=MIN(AE{x},$AW$4)'); wf(ws,f"AH{x}",f'=MIN(AE{x},$AW$5)')
        wf(ws,f"AI{x}",f'=IF(OR(AF{x}=0,AE{x}=0),0,COUNTIF({st(f"AD{x}+AE{x}-AG{x}",f"AD{x}+AE{x}-1")},">="&$D$5))')
        wf(ws,f"AJ{x}",f'=IF(OR(AF{x}=0,AE{x}=0),0,COUNTIF({st(f"AD{x}+AE{x}-AH{x}",f"AD{x}+AE{x}-1")},">="&$D$5))')
        wf(ws,f"AK{x}",f'=IF(OR(AF{x}=0,AE{x}<$I$4,AG{x}=0),"",AI{x}/AG{x})'); wf(ws,f"AL{x}",f'=IF(OR(AF{x}=0,AE{x}<$I$4,AH{x}=0),"",AJ{x}/AH{x})')
        wf(ws,f"AM{x}",f'=IF(AND(AK{x}<>"",AL{x}<>""),IF(AND(AK{x}>=$I$5-0.000001,AL{x}>=$I$5-0.000001),1,0),0)')
        wf(ws,f"AN{x}",f'=IF(AM{x}=1,(AK{x}+AL{x})/2,"")'); wf(ws,f"AO{x}",f'=IF(AM{x}=1,ROUND((AG{x}+AH{x})/2,0),"")')
        lieu=f'INDEX({rngH("I")},AD{x}):INDEX({rngH("I")},AD{x}+AE{x}-1)'
        if isN:
            wf(ws,f"AP{x}",f'=IF(AF{x}=0,"",IF(COUNTIF({QN},AC{x})>0,"Domicile","Extérieur"))')
            wf(ws,f"AQ{x}",f'=IF(AF{x}=0,"",IF(AP{x}="Domicile",INDEX({RN},MATCH(AC{x},{QN},0)),INDEX({QN},MATCH(AC{x},{RN},0))))')
            wf(ws,f"AR{x}",f'=IF(OR(AF{x}=0,AE{x}=0),"",COUNTIFS({st(f"AD{x}",f"AD{x}+AE{x}-1")},">="&$D$5,{lieu},AP{x}))'); wf(ws,f"AS{x}",f'=IF(OR(AF{x}=0,AE{x}=0),"",COUNTIF({lieu},AP{x}))')
        else:
            for col,lv in(("AP","Domicile"),("AQ","Extérieur")):
                wf(ws,f"{col}{x}",f'=IF(OR(AE{x}=0,COUNTIF({lieu},"{lv}")=0),"",COUNTIFS({st(f"AD{x}",f"AD{x}+AE{x}-1")},">="&$D$5,{lieu},"{lv}")/COUNTIF({lieu},"{lv}"))')
            nv=f'(COUNTIFS({rngA("E")},AA{x},{rngA("H")},$AW$6)+COUNTIFS({rngH("E")},AA{x},{rngH("H")},$AW$6))'
            hv=f'(COUNTIFS(INDEX({fA2},0,$AW$3),">="&$D$5,{rngA("E")},AA{x},{rngA("H")},$AW$6)+COUNTIFS(INDEX({fH2},0,$AW$3),">="&$D$5,{rngH("E")},AA{x},{rngH("H")},$AW$6))'
            wf(ws,f"AR{x}",f'=IF($AW$6="Tous","",{nv})'); wf(ws,f"AS{x}",f'=IF(OR($AW$6="Tous",N(AR{x})=0),"",{hv}/AR{x})')
        wf(ws,f"AT{x}",f'=IF(AM{x}=1,AN{x}*1000000+AI{x}*1000+AE{x}+(100000-ROW())/1000000,"")')
    # ---- tableau affiché : 100 lignes, 40 visibles, les 60 suivantes derrière un bouton + / −
    H_N=["Rang","Joueur","Équipe","Match de la nuit","Réussites P1","% Période 1","Réussites P2","% Période 2","Lieu","% au lieu du soir","Matchs au lieu","Cote estimée (2 périodes)"]
    H_P=["Rang","Joueur","Équipe","Évolution (P1 vs P2)","Réussites P1","% Période 1","Réussites P2","% Période 2","% domicile","% extérieur","vs adv. (matchs)","vs adv. (%)","Cote estimée (2 périodes)"]
    ws.write_row(9,1,H_N if isN else H_P,f_h); ws.set_row(9,44)
    TOP=40; NMAX=100
    for k in range(1,NMAX+1):
        x=10+k; ix=f'MATCH(LARGE($AT${lo}:$AT${hi},{k}),$AT${lo}:$AT${hi},0)'
        g=lambda col:f'INDEX(${col}${lo}:${col}${hi},{ix})'
        wf(ws,f"B{x}",f'=IF(C{x}="","",{k})',f_cv)
        wf(ws,f"C{x}",f'=IFERROR({g("AB")},"")',f_cn); wf(ws,f"D{x}",f'=IFERROR({g("AC")},"")',f_cv)
        cote=f'=IFERROR(IF(OR({g("AN")}="",N({g("AN")})=0),"",MAX(1.01,1/({CALP(g("AN"),g("AO"))}*(1+N({COs}$D$6))))),"")'
        if isN:
            wf(ws,f"E{x}",f'=IFERROR("vs "&{g("AQ")}&IF({g("AP")}="Domicile"," (dom.)"," (ext.)"),"")',f_cv)
            wf(ws,f"F{x}",f'=IFERROR({g("AI")}&"/"&{g("AG")},"")',f_cv); wf(ws,f"G{x}",f'=IFERROR({g("AK")},"")',f_pcn)
            wf(ws,f"H{x}",f'=IFERROR({g("AJ")}&"/"&{g("AH")},"")',f_cv); wf(ws,f"I{x}",f'=IFERROR({g("AL")},"")',f_pcn)
            wf(ws,f"J{x}",f'=IFERROR(IF({g("AP")}="Domicile","DOM","EXT"),"")',f_cv)
            wf(ws,f"K{x}",f'=IFERROR(IF(N({g("AS")})=0,"",{g("AR")}/{g("AS")}),"")',f_pcn)
            wf(ws,f"L{x}",f'=IFERROR(IF(N({g("AS")})=0,"",{g("AR")}&"/"&{g("AS")}),"")',f_cv)
            wf(ws,f"M{x}",cote,f_ck)
        else:
            wf(ws,f"E{x}",f'=IF(OR(G{x}="",I{x}=""),"",IF(G{x}-I{x}>=0.1,"↑ en hausse",IF(G{x}-I{x}<=-0.1,"↓ en baisse","→ stable")))',f_cv)
            wf(ws,f"F{x}",f'=IFERROR({g("AI")}&"/"&{g("AG")},"")',f_cv); wf(ws,f"G{x}",f'=IFERROR({g("AK")},"")',f_pcn)
            wf(ws,f"H{x}",f'=IFERROR({g("AJ")}&"/"&{g("AH")},"")',f_cv); wf(ws,f"I{x}",f'=IFERROR({g("AL")},"")',f_pcn)
            wf(ws,f"J{x}",f'=IFERROR({g("AP")},"")',f_pcn); wf(ws,f"K{x}",f'=IFERROR({g("AQ")},"")',f_pcn)
            wf(ws,f"L{x}",f'=IFERROR({g("AR")},"")',f_cv); wf(ws,f"M{x}",f'=IFERROR({g("AS")},"")',f_pcn)
            wf(ws,f"N{x}",cote,f_ck)
    for c_ in (("G","I","K") if isN else ("G","I","J","K","M")): pct_cf(ws,f"{c_}11:{c_}{10+NMAX}")
    ws.conditional_format(f"B11:{CN(NC)}{10+NMAX}",{"type":"formula","criteria":'=$C11<>""',"format":wb.add_format({"border":1,"border_color":"#D9DEE7"})})
    for r in range(10+TOP,10+NMAX): ws.set_row(r,None,None,{"level":1,"hidden":True})
    ws.set_row(10+NMAX,22,None,{"collapsed":True})
    ws.outline_settings(True,True,False,False)
    ws.merge_range(10+NMAX,1,10+NMAX,NC,"▲ Top 40 affiché. Pour voir les 60 lignes suivantes (rangs 41 à 100) : cliquer sur le bouton « + » à gauche de cette ligne ; « − » pour les replier.",F(bold=True,font_color="#274C77",bg_color="#EAF1FB",border=1,border_color=LG,valign="vcenter"))
    nt=(f"Cote estimée = calage sur de vraies cotes Winamax appliqué au mélange 50/50 des fréquences des deux périodes (écart typique ≈ 25 %, bien plus sur les seuils rares ; pas la cote d'un bookmaker). Joueurs listés : au moins 3 matchs en 2026-27 avec {MIN_MPG_PARIS} min de moyenne (cfg.py), pour ne lister que des joueurs proposés par les bookmakers ; équipe = dernière équipe connue"+("; adversaire et lieu = programme de la nuit. Une fréquence passée n'est pas une probabilité." if isN else ". Une fréquence passée n'est pas une probabilité."))
    ws.merge_range(11+NMAX,1,11+NMAX,NC,nt,f_sub); ws.set_row(11+NMAX,40)
    ws.freeze_panes(10,0)
tend_sheet(wsTN,"N")
tend_sheet(wsTP,"P")
