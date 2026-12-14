# ===================== COTES À M'ENVOYER (remplace MARCHÉS PARIS et SUIVI PARIS) =====================
wsCE=wb.add_worksheet("COTES À M'ENVOYER"); ws=wsCE; ws.hide_gridlines(2); ws.set_tab_color("#E65100")
CPq_=q("CALCUL PARIS")
ws.set_column(0,0,2); ws.set_column(1,1,34); ws.set_column(2,6,16); ws.set_column(7,7,70)
ws.set_row(1,30); ws.merge_range(1,1,1,7,"COTES À M'ENVOYER — ce dont j'ai besoin pour affiner les estimations",f_t)
ws.set_row(2,44); ws.merge_range(2,1,2,7,"Les cotes de ce classeur sont des ESTIMATIONS calées sur de vraies cotes Winamax relevées sur vos captures d'écran. Plus il y en a, de marchés et de situations variés, plus l'estimation est juste. Envoyez des captures de l'application (comme celles déjà envoyées) : je retranscris, je vérifie et je recale. Rien n'est récupéré automatiquement.",f_warn)
ws.merge_range(4,1,4,7,"OÙ EN EST LE CALAGE (760 cotes réelles relevées le 12/12/2026 : 3 matchs, 58 joueurs)",f_sec)
ws.write_row(5,1,["Marché","Cotes relevées","Joueurs","Erreur typique*","Biais**","","Remarque"],f_h)
CAL_ROWS=[("Points (paliers)",218,55,"≈ 36 %","≈ 0 %","Plus d'erreur sur les paliers hauts et les joueurs de banc."),
 ("Points + rebonds + passes (PRA)",139,49,"≈ 23 %","+3 %",""),("Points + rebonds (PR)",122,51,"≈ 24 %","−1 %",""),
 ("Points + passes (PA)",118,48,"≈ 28 %","+3 %",""),("Passes + rebonds (RA)",118,49,"≈ 25 %","+6 %",""),
 ("Rebonds seuls",24,24,"≈ 17 %","−4 %","Peu de cotes : à compléter."),("Passes seules",12,12,"≈ 17 %","0 %","Très peu de cotes : à compléter."),
 ("Paniers à 3 points",9,9,"≈ 12 %","−6 %","Très peu de cotes : à compléter."),
 ("Paris d'équipe (vainqueur, handicap, total)",0,0,"—","—","Aucune cote : le top des paris d'équipe repose uniquement sur l'historique.")]
f_t2=F(border=1,border_color=LG,text_wrap=True,valign="vcenter")
for i,(a,b_,c_,d_,e_,g_) in enumerate(CAL_ROWS):
    r=6+i; ws.write(r,1,a,f_lbl); ws.write(r,2,b_,f_cc); ws.write(r,3,c_,f_cc); ws.write(r,4,d_,f_cc); ws.write(r,5,e_,f_cc); ws.write(r,6,"",f_c); ws.write(r,7,g_,f_t2)
ws.merge_range(15,1,15,7,"* Erreur typique = écart moyen entre la cote estimée et la cote Winamax, en proportion de la cote (écart mesuré sur les cotes déjà utilisées pour le calage ; en prévision sur un nouveau match il peut être un peu plus grand).   ** Biais = sens moyen de l'écart (+ : cote estimée trop haute).",f_nt)
ws.merge_range(17,1,17,7,"CE QUI MANQUE LE PLUS (par ordre d'utilité)",f_sec)
need=[("1. Paliers hauts (cotes ≥ 5)","Erreur la plus forte : environ 65 % sur les paliers où la probabilité est inférieure à 10 %, contre ≈ 15 % sur les paliers faciles. Les captures de paliers élevés (points 30+, PRA 40+…) sont donc les plus utiles."),
 ("2. Joueurs de banc et rôles variés","Les joueurs à faibles minutes sont les plus difficiles à estimer. Envoyez des paliers bas et moyens pour eux."),
 ("3. Rebonds, passes, 3 points seuls","Seulement 9 à 24 cotes par marché : l'estimation y est la moins éprouvée."),
 ("4. Cotes d'équipe","Vainqueur, handicap, total de points du match et d'une équipe : aucune cote relevée à ce jour."),
 ("5. Matchs avec une grosse absence","Quand un titulaire est absent, les cotes de ses coéquipiers changent. Aucun cas de ce type n'a encore été relevé : l'estimation n'en tient donc pas compte (voir le tableau ci-dessous).")]
for i,(a,b_) in enumerate(need):
    ws.write(18+i,1,a,f_lbl); ws.merge_range(18+i,2,18+i,7,b_,f_t2); ws.set_row(18+i,34)
ws.merge_range(24,1,24,7,"MATCHS DE LA PROCHAINE NUIT À CAPTER EN PRIORITÉ (joueurs majeurs déclarés absents ou très incertains)",f_sec)
ws.write_row(25,1,["Match","Heure (France)","Absents majeurs (Out / Doubtful)","","","","Pourquoi capter ce match"],f_h)
NQ_=q(SH_N)
for i in range(1,17):
    r=25+i; x=r+1
    wf(ws,f"B{x}",f'=IF({NQ_}$C${9+i}="","",{NQ_}$C${9+i}&" – "&{NQ_}$H${9+i})',f_lbl)
    wf(ws,f"C{x}",f'=IF({NQ_}$B${9+i}="","",{NQ_}$B${9+i})',F(num_format="hh:mm",border=1,border_color=LG,align="center"))
    ws.merge_range(r,3,r,6,"",f_t2)
    ws.write_array_formula(f"D{x}:D{x}",'{=IF(B'+str(x)+'="","",_xlfn.TEXTJOIN(" · ",TRUE,IF(('+CPq_+'$L$400:$L$899=1)*((('+CPq_+'$A$400:$A$899='+NQ_+'$C$'+str(9+i)+')+('+CPq_+'$A$400:$A$899='+NQ_+'$H$'+str(9+i)+'))>0),'+CPq_+'$B$400:$B$899&" ("&'+CPq_+'$K$400:$K$899&")","")))}',f_t2)
    wf(ws,f"H{x}",f'=IF(B{x}="","",IF(LEN(D{x})>0,"Joueur majeur absent : situation encore jamais relevée. Si Winamax a ouvert les cotes, une capture m\'aiderait à voir comment elles bougent.","Pas d\'absence majeure déclarée : un match de plus pour le calage général (privilégier les marchés peu couverts)."))',f_t2)
    ws.set_row(r,34)
ws.merge_range(43,1,43,7,"COMMENT PRENDRE LES CAPTURES",f_sec)
how=["Mêmes marchés, même ordre que vos premières captures : points (paliers), PRA, PR, PA, RA, puis rebonds, passes décisives et 3 points si disponibles.",
 "Pour chaque marché, au moins les premiers joueurs de chaque équipe (titulaires et 2 ou 3 joueurs de banc), avec le palier bas, le palier moyen et le palier haut.",
 "Les paires « Plus de / Moins de » sont utiles (elles donnent la ligne médiane et la marge de Winamax).",
 "Si possible, la capture du jour du match (les cotes bougent avec les absences) ; indiquez l'heure de la capture et les équipes si elles ne sont pas visibles.",
 "Pas de capture de compte, de solde ou de paris : seules les cotes affichées m'intéressent."]
for i,h_ in enumerate(how): ws.merge_range(44+i,1,44+i,7,h_,f_t2); ws.set_row(44+i,30)
