MARK=["PTS","REB","AST","3PM","PR","PA","RA","PRA"]
_g=H.groupby("id").MIN.agg(["size","mean"]); hp=_g[(_g["size"]>=MIN_MATCHS_JOUEUR)&(_g["mean"]>=MIN_MPG_PARIS)].index.tolist(); pn=PL.set_index("id")
HP=[(i,pn.loc[i,"joueur"],pn.loc[i,"abbr"]) for i in hp if i in pn.index]
