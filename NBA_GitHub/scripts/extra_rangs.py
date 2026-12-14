# ===================== CALCUL RANGS (masqué) : valeurs et rangs des 30 équipes, saison et 10 derniers matchs =====================
# Rang 1 = meilleur de la ligue. Pour les statistiques « concédées » et les pertes de balle, 1 = celle qui en concède/perd le moins.
wsRG=wb.add_worksheet(SHRG); wsRG.hide(); rg=wsRG; RGq=q(SHRG)
rg.write(0,0,"CALCUL RANGS — valeur de la saison régulière en cours et des 10 derniers matchs, rang parmi les 30 équipes (masqué ; alimente ANALYSE DU MATCH et MATCHS DE LA NUIT)",f_b)
KEY=lambda x:f'{SEAS}&"|Saison régulière|"&$A{x}'
HF,HC,HS,HM=CN(2+4*len(RGS)),CN(3+4*len(RGS)),CN(4+4*len(RGS)),CN(5+4*len(RGS))     # premier index du bloc, nombre de matchs, écart-type des points, min(10,matchs)
for j,(code,lab,kind,col,order) in enumerate(RGS):
    for k,t in enumerate(["valeur saison","rang saison","valeur 10 d.","rang 10 d."]): rg.write(2,2+4*j+k,t,f_h)
    rg.write(1,2+4*j,code+" — "+lab+(" (1 = le moins)" if order else " (1 = le plus)"),f_b)
for c,t in((HF,"1re ligne du bloc"),(HC,"matchs"),(HS,"écart-type points"),(HM,"min(10,matchs)")): rg.write(f"{c}3",t,f_h)
rg.write(3,0,"Abr.",f_h); rg.write(3,1,"Équipe",f_h)
def BR(colname,a,b): return f"INDEX({eqc(colname)},{a}):INDEX({eqc(colname)},{b})"
for i in range(30):
    x=5+i
    wf(rg,f"A{x}",f'={LQ}$G${2+i}'); wf(rg,f"B{x}",f'={LQ}$H${2+i}')
    wf(rg,f"{HF}{x}",f'=IFERROR(MATCH({KEY(x)},{rE("B")},0),0)'); wf(rg,f"{HC}{x}",f'=COUNTIF({rE("B")},{KEY(x)})'); wf(rg,f"{HM}{x}",f'=MIN(10,{HC}{x})')
    f0,n0,m0=f"${HF}{x}",f"${HC}{x}",f"${HM}{x}"
    full=lambda cn:BR(cn,f0,f"{f0}+{n0}-1"); last=lambda cn:BR(cn,f"{f0}+{n0}-{m0}",f"{f0}+{n0}-1")
    wf(rg,f"{HS}{x}",f'=IF({n0}<3,"",STDEV({full("PTS éq.")}))')
    for j,(code,lab,kind,col,order) in enumerate(RGS):
        cv,cr,cv10,cr10=(CN(2+4*j+k) for k in range(4))
        if kind=="avg":
            wf(rg,f"{cv}{x}",f'=IF({n0}=0,"",AVERAGE({full(col)}))'); wf(rg,f"{cv10}{x}",f'=IF({n0}=0,"",AVERAGE({last(col)}))')
        elif kind=="pace":
            p=lambda rng:f'(SUM({rng("FGA éq.")})-SUM({rng("ORB éq.")})+SUM({rng("TOV éq.")})+0.44*SUM({rng("FTA éq.")}))'
            wf(rg,f"{cv}{x}",f'=IF({n0}=0,"",{p(full)}/{n0})'); wf(rg,f"{cv10}{x}",f'=IF({n0}=0,"",{p(last)}/{m0})')
        else:   # net rating = ORtg - DRtg
            o,d=RGC("ORTG","v"),RGC("DRTG","v"); o10,d10=RGC("ORTG","v10"),RGC("DRTG","v10")
            wf(rg,f"{cv}{x}",f'=IF(OR({o}{x}="",{d}{x}=""),"",{o}{x}-{d}{x})'); wf(rg,f"{cv10}{x}",f'=IF(OR({o10}{x}="",{d10}{x}=""),"",{o10}{x}-{d10}{x})')
        wf(rg,f"{cr}{x}",f'=IF({cv}{x}="","",RANK({cv}{x},{cv}$5:{cv}$34,{order}))'); wf(rg,f"{cr10}{x}",f'=IF({cv10}{x}="","",RANK({cv10}{x},{cv10}$5:{cv10}$34,{order}))')
rg.write(35,1,"Moyenne de la ligue",f_b)
for j in range(len(RGS)):
    for k in (0,2):
        c=CN(2+4*j+k); wf(rg,f"{c}36",f'=IFERROR(AVERAGE({c}5:{c}34),"")')
rg.write(36,1,"(ligne 36 = moyenne des 30 équipes, sert à corriger les croisements attaque/défense et le rythme)",f_txt)
