# ===================== LÉGENDES EN FRANÇAIS (abréviations utilisées dans les onglets) =====================
LEG_ALL=[("PTS","Points marqués"),("REB","Rebonds"),("AST","Passes décisives"),("3PM","Tirs à 3 points réussis"),
 ("PR","Points + rebonds"),("PA","Points + passes décisives"),("RA","Rebonds + passes décisives"),("PRA","Points + rebonds + passes décisives"),
 ("MIN","Minutes jouées"),("V / D","Victoires / défaites"),("% V","Pourcentage de victoires"),("Dom. / DOM","À domicile"),("Ext. / EXT","À l'extérieur"),
 ("10 d.","10 derniers matchs"),("≥ N","« Au moins N » : la statistique atteint ou dépasse N"),("+9,5 (≥10)","Écriture des sites de paris : plus de 9,5 = au moins 10"),
 ("Cote équitable","1 ÷ fréquence observée (sans marge de bookmaker)"),("Cote estimée","Cote calée sur de vraies cotes Winamax (estimation, jamais la cote réelle)"),
 ("Réussites / matchs","Nombre de matchs où le seuil est atteint / nombre de matchs joués"),("Fourchette","Du 25e au 75e centile des matchs : la moitié des matchs s'y trouve"),
 ("conc.","Concédé aux adversaires (points, rebonds… encaissés)"),("Pace","Rythme : possessions par match (estimé)"),("ORtg / DRtg","Efficacité offensive / défensive pour 100 possessions (estimée)"),
 ("Net rating","ORtg − DRtg (estimé)"),("eFG% / TS%","Adresse aux tirs corrigée des 3 points / des lancers francs (estimé)"),("REB% / TOV%","Part des rebonds pris / pertes de balle par possession (estimé)"),
 ("Out","Absent confirmé (rapport officiel NBA)"),("Doubtful","Très incertain"),("Questionable","Incertain"),("Probable","Devrait jouer"),
 ("Est / Ouest","Conférences de la NBA"),("Titulaire / majeur","Joueur dans le top 7 des minutes de son équipe (le statut de titulaire n'existe pas dans les données)")]
def legende(ws,r0,c0,nc=2,keep=None,w=(24,70),title="LÉGENDE DES ABRÉVIATIONS"):
    items=[t for t in LEG_ALL if (keep is None or t[0] in keep)]
    f_a=F(bold=True,border=1,border_color=LG,bg_color=GRY,valign="vcenter",font_size=9); f_b2=F(border=1,border_color=LG,text_wrap=True,valign="vcenter",font_size=9)
    ws.merge_range(r0,c0,r0,c0+nc-1+1,title,f_sec) if False else None
    ws.write(r0,c0,title,f_sec)
    for c in range(c0+1,c0+nc+1): ws.write_blank(r0,c,None,f_sec)
    for i,(a,b) in enumerate(items):
        ws.write(r0+1+i,c0,a,f_a)
        if nc>1: ws.merge_range(r0+1+i,c0+1,r0+1+i,c0+nc,b,f_b2)
        else: ws.write(r0+1+i,c0+1,b,f_b2)
    return r0+1+len(items)
G_ST=["PTS","REB","AST","3PM","PR","PA","RA","PRA"]
legende(wsDB,70,1,nc=4,keep=["V / D","% V","Dom. / DOM","Ext. / EXT","Est / Ouest","Cote équitable","Titulaire / majeur","Out","Doubtful","Questionable"])
legende(wsAM,67,1,nc=5,keep=G_ST+["MIN","10 d.","≥ N","+9,5 (≥10)","Cote équitable","Cote estimée","Réussites / matchs","Pace","ORtg / DRtg","Net rating","conc.","Out","Doubtful","Questionable","Probable","Dom. / DOM","Ext. / EXT"])
legende(wsCO,42,1,nc=5,keep=G_ST+["10 d.","+9,5 (≥10)","Cote équitable","Cote estimée","Réussites / matchs","Out","Doubtful","Questionable","conc."])
legende(wsTN,113,1,nc=5,keep=G_ST+["10 d.","≥ N","Dom. / DOM","Ext. / EXT","Cote estimée","Réussites / matchs"])
legende(wsTP,113,1,nc=5,keep=G_ST+["10 d.","≥ N","Dom. / DOM","Ext. / EXT","Réussites / matchs"])
legende(wsSE,41,1,nc=6,keep=["V / D","% V","PTS","REB","AST","3PM","MIN","conc.","Pace","ORtg / DRtg","Net rating","eFG% / TS%","REB% / TOV%","Est / Ouest"])
legende(wsAB,3,11,nc=2,keep=["Out","Doubtful","Questionable","Probable"])
legende(wsCE,56,1,nc=4,keep=G_ST+["Cote équitable","Cote estimée","≥ N","Out","Doubtful"])
legende(wsC,168,1,nc=6,keep=["3PM","Fourchette","Cote équitable","Cote estimée","Réussites / matchs","+9,5 (≥10)","≥ N","Dom. / DOM","Ext. / EXT","10 d.","Out","Doubtful","Questionable","Probable"],title="LÉGENDE COMPLÉMENTAIRE (attendu, seuils et cotes)")
