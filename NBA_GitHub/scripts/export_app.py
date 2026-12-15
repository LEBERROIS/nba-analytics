# Génère application/data.js (données de l'application téléphone/tablette) à partir des données préparées (temp/final.pkl).
# Aucun calcul de cote « bookmaker » : les cotes affichées par l'application sont des ESTIMATIONS (1 / fréquence, avec marge).
import sys, json, pickle, datetime as dt
import numpy as np, pandas as pd
from cfg import *

SEAS = "2026-27"; PREV = "2025-26"
STATS = ["PTS", "REB", "AST", "3PM", "PR", "PA", "RA", "PRA"]
THR = {"PTS": [10, 15, 20, 25, 30, 35], "REB": list(range(1, 16)), "AST": list(range(1, 16)), "3PM": list(range(1, 11)),
       "PR": list(range(10, 41)), "PA": list(range(10, 41)), "RA": list(range(10, 41)), "PRA": list(range(10, 41))}
# statistiques d'équipe classées : code, libellé, colonne (équipe), colonne (concédé), 1 = plus bas est meilleur
RG = [("PTS", "Points marqués", "PTS", 0), ("PTSC", "Points encaissés", "PTS_c", 1), ("PACE", "Rythme (possessions, est.)", None, 0),
      ("ORTG", "ORtg (est.)", "ORtg_est", 0), ("DRTG", "DRtg (est.)", "DRtg_est", 1), ("NET", "Net rating (est.)", None, 0),
      ("REB", "Rebonds", "REB", 0), ("REBC", "Rebonds concédés", "REB_c", 1), ("AST", "Passes décisives", "AST", 0), ("ASTC", "Passes concédées", "AST_c", 1),
      ("STL", "Interceptions", "STL", 0), ("BLK", "Contres", "BLK", 0), ("3PM", "Tirs à 3 pts réussis", "3PM", 0), ("3PMC", "3 pts concédés", "3PM_c", 1), ("TOV", "Pertes de balle", "TOV", 1)]
# concédé par statistique de pari (rang 1 = concède le moins)
CONC = {"PTS": "PTS_c", "REB": "REB_c", "AST": "AST_c", "3PM": "3PM_c", "PR": "PR_c", "PA": "PA_c", "RA": "RA_c", "PRA": "PRA_c"}

import os
TMPX = Path(os.environ.get("NBA_TMP", str(TMP)))
d = pickle.load(open(TMPX / "final.pkl", "rb"))
J = d["J"]; TG = d["TG"]; MM = d["MM"]; DIM = d["DIM"]; PL = d["PL"]
J = J[J.saison != "2023-24"].copy(); TG = TG[TG.saison != "2023-24"].copy()
J["PR"] = J.PTS + J.REB; J["PA"] = J.PTS + J.AST; J["RA"] = J.REB + J.AST; J["PRA"] = J.PTS + J.REB + J.AST
ab = DIM.abbr.tolist(); nom = dict(zip(DIM.abbr, DIM.nom)); nom = {k: ("Los Angeles Clippers" if v == "LA Clippers" else v) for k, v in nom.items()}
aidx = {a: i for i, a in enumerate(ab)}
EPOCH = pd.Timestamp("2026-01-01")
days = lambda t: int((pd.Timestamp(t) - EPOCH).days)

# ---------------- équipes : valeurs et rangs ----------------
T = TG[(TG.saison == SEAS) & (TG.competition == "Saison régulière")].sort_values(["equipe", "date"])
vals = {}   # vals[abbr][code] = (saison, 10 derniers)
for a, g in T.groupby("equipe"):
    last = g.tail(10)
    v = {}
    for code, lab, col, order in RG:
        if col:
            v[code] = (float(g[col].mean()), float(last[col].mean()))
    pace = lambda x: (x.FGA.sum() - x.ORB.sum() + x.TOV.sum() + 0.44 * x.FTA.sum()) / len(x)
    v["PACE"] = (float(pace(g)), float(pace(last)))
    v["NET"] = (v["ORTG"][0] - v["DRTG"][0], v["ORTG"][1] - v["DRTG"][1])
    v["_n"] = len(g); v["_sd"] = float(g.PTS.std()) if len(g) >= 3 else None
    v["_w"] = int((g.res == "W").sum()); v["_l"] = int((g.res == "L").sum())
    vals[a] = v
teams = {}
for code, lab, col, order in RG:
    for k in (0, 1):
        s = pd.Series({a: vals[a][code][k] for a in vals})
        r = s.rank(ascending=bool(order), method="min")
        for a in vals: vals[a].setdefault("_r" + code, [None, None])[k] = int(r[a])
LG = {code: [float(np.mean([vals[a][code][k] for a in vals])) for k in (0, 1)] for code, *_ in RG}
for a in ab:
    if a not in vals: continue
    v = vals[a]
    teams[a] = {"n": nom[a], "w": v["_w"], "l": v["_l"], "ng": v["_n"], "sd": v["_sd"],
                "s": {code: [round(v[code][0], 2), v["_r" + code][0], round(v[code][1], 2), v["_r" + code][1]] for code, *_ in RG}}
# rangs défensifs par statistique de pari (rang 1 = concède le moins), saison et 10 derniers
dconc = {}
for st, col in CONC.items():
    s0 = T.groupby("equipe")[col].mean(); s1 = T.groupby("equipe").apply(lambda g: g.tail(10)[col].mean())
    r0 = s0.rank(method="min"); r1 = s1.rank(method="min")
    for a in s0.index: dconc.setdefault(a, {})[st] = [round(float(s0[a]), 1), int(r0[a]), int(r1[a])]
for a in teams: teams[a]["dc"] = dconc.get(a, {})
# historique des scores de la saison (domicile 1/0, points marqués, points encaissés) : sert aux fréquences réelles des paris d'équipe
for a in teams:
    _g = T[T.equipe == a].sort_values("date")
    teams[a]["tg"] = [[days(r.date), 1 if r.lieu == "Domicile" else 0, int(r.PTS), int(r.PTS_c), aidx.get(r.adv, -1)] for r in _g.itertuples()]

# ---------------- joueurs ----------------
Hs = J[(J.saison == SEAS) & (J.competition == "Saison régulière")]
g27 = Hs.groupby("id").agg(n=("MIN", "size"), mpg=("MIN", "mean"), ppg=("PTS", "mean"), rpg=("REB", "mean"), apg=("AST", "mean"), fga=("FGA", "mean"))
MIN_G, MIN_M = MIN_MATCHS_JOUEUR, MIN_MINUTES_JOUEUR
keep = g27[(g27.n >= MIN_G) & (g27.mpg >= MIN_M)].index
cur = J[(J.id.isin(keep)) & (J.competition == "Saison régulière") & (J.saison.isin([SEAS, PREV]))].sort_values(["id", "date"])
plast = Hs.sort_values("date").groupby("id").equipe.last()
players = []
for pid, g in cur.groupby("id"):
    a = plast.get(pid)
    if a not in aidx: continue
    r = g27.loc[pid]
    rows = [[days(dte), aidx.get(ad, -1), 1 if lieu == "Domicile" else 0, 0 if sa == SEAS else 1, int(round(mn)), int(p), int(rb), int(asst), int(t3), int(fga)]
            for dte, ad, lieu, sa, mn, p, rb, asst, t3, fga in zip(g.date, g.adv, g.lieu, g.saison, g.MIN, g.PTS, g.REB, g.AST, g["3PM"], g.FGA)]
    nm = PL.loc[PL.id == pid, "joueur"]
    players.append({"id": int(pid), "n": nm.iloc[0] if len(nm) else str(pid), "t": aidx[a], "g": rows,
                    "av": [round(float(r.mpg), 1), round(float(r.ppg), 1), round(float(r.rpg), 1), round(float(r.apg), 1), round(float(r.fga), 1)]})

# ---------------- matchs à venir ----------------
now = pd.Timestamp.now(tz="Europe/Paris").tz_localize(None)
fut = MM[(MM.statut == "À venir")].copy()
fut["when"] = fut.fr_dt.fillna(fut.date + pd.Timedelta(hours=20))
fut = fut[fut.when >= now - pd.Timedelta(hours=4)].sort_values("when")
if len(fut):
    d0 = fut.when.dt.normalize().unique()[:2]   # 2 prochaines journées
    fut = fut[fut.when.dt.normalize().isin(d0)]
games = []
for r in fut.itertuples():
    if r.dom not in aidx or r.ext not in aidx: continue
    games.append({"id": r.id_match, "when": r.when.strftime("%Y-%m-%d %H:%M"), "h": aidx[r.dom], "a": aidx[r.ext],
                  "note": (r.note if isinstance(r.note, str) else ""), "cup": (r.coupe if isinstance(r.coupe, str) else "")})

# ---------------- absences (rapport officiel) ----------------
absn = []
A = None if os.environ.get("NBA_NO_ABS") else d.get("ABS")
if A is not None and len(A):
    for r in A.itertuples():
        absn.append({"m": r.match, "team": r.abbr, "p": (r.joueur if isinstance(r.joueur, str) and r.joueur else r.joueur_rapport),
                     "id": (int(r.id) if r.id == r.id and r.id else 0), "s": r.statut, "r": r.raison, "d": str(r.date_match)})
meta = {} if os.environ.get("NBA_NO_ABS") else (d.get("ABSMETA") or {})
out = {"gen": dt.datetime.now().strftime("%d/%m/%Y %H:%M"), "last": J[J.saison == SEAS].date.max().strftime("%d/%m/%Y"),
       "absrep": (meta["paris"].strftime("%d/%m/%Y %H:%M") if meta and "paris" in meta else ""),
       "epoch": EPOCH.strftime("%Y-%m-%d"), "teams": [{"a": a, **teams.get(a, {"n": nom[a], "s": {}, "dc": {}})} for a in ab],
       "rg": [[c, l, o] for c, l, _, o in RG], "lg": LG, "thr": THR, "stats": STATS,
       "players": players, "games": games, "abs": absn,
       "cfg": {"marge": 0.0, "cotemin": 1.30, "minN": 8, "role": [18, 8, 5, 14]}}
APP = Path(os.environ.get("NBA_APP", str(BASE / "application"))); APP.mkdir(exist_ok=True)
js = "window.NBA=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";"
(APP / "data.js").write_text(js, encoding="utf-8")
print(f"application/data.js : {len(js)/1e6:.2f} Mo, {len(players)} joueurs, {len(games)} matchs, {len(absn)} lignes d'absences")
