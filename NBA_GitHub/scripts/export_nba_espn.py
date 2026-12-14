# -*- coding: utf-8 -*-
"""Export de secours : met à jour les 2 CSV du classeur depuis ESPN quand NBA.com ne répond pas
(c'est le cas depuis les serveurs GitHub). Source non officielle, gratuite, sans clé.
- Les lignes déjà présentes (NBA.com) sont conservées ; seuls les derniers jours sont (re)chargés depuis ESPN.
- Chaque joueur ESPN est rapproché de son ID NBA par son nom (+ équipe). Aucun ID n'est inventé :
  un joueur non rapproché est LAISSÉ DE CÔTÉ et listé dans donnees/espn_joueurs_non_rapproches.csv.
Usage : python export_nba_espn.py            (saison 2026-27, saison régulière)"""
import sys, re, json, time, glob, unicodedata, datetime as dt
from pathlib import Path
from cfg import *
import pandas as pd
import requests

SEASON = "2026-27"
BASE_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
ABBR = {"GS": "GSW", "NY": "NYK", "NO": "NOP", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}   # ESPN -> NBA.com
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (NBA-Analytics personnel)"

def getj(url, tries=4):
    for k in range(tries):
        try:
            r = S.get(url, timeout=30)
            if r.status_code == 200: return r.json()
            print(f"  HTTP {r.status_code} : {url}")
        except Exception as e:
            print(f"  erreur réseau ({e.__class__.__name__}) : {url}")
        time.sleep(2 * (k + 1))
    return None

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z]", "", s)

def team(a): return ABBR.get(a, a)
def pair(x):
    try: m, a = str(x).split("-"); return int(m), int(a)
    except Exception: return 0, 0
def num(x):
    try: return int(float(x))
    except Exception: return 0

def parse_summary(js, date, ev):
    """-> (lignes joueurs brutes, lignes équipes brutes) pour un match terminé."""
    box = js.get("boxscore") or {}
    comp = ev["competitions"][0]["competitors"]
    sc = {team(c["team"]["abbreviation"]): num(c.get("score")) for c in comp}
    home = {team(c["team"]["abbreviation"]): c.get("homeAway") == "home" for c in comp}
    teams = {}
    for t in box.get("teams", []):
        st = {x.get("name"): x.get("displayValue") for x in t.get("statistics", [])}
        teams[team(t["team"]["abbreviation"])] = st
    ab = list(sc)
    if len(ab) != 2 or any(a not in teams for a in ab): return [], []
    players, trows = [], []
    for blk in box.get("players", []):
        tm = team(blk["team"]["abbreviation"]); opp = [a for a in ab if a != tm][0]
        for sb in blk.get("statistics", []):
            keys = sb.get("keys", [])
            for a in sb.get("athletes", []):
                if a.get("didNotPlay") or not a.get("stats"): continue
                d = dict(zip(keys, a["stats"]))
                mn = num(d.get("minutes"))
                if mn <= 0: continue
                fgm, fga = pair(d.get("fieldGoalsMade-fieldGoalsAttempted"))
                tpm, tpa = pair(d.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted"))
                ftm, fta = pair(d.get("freeThrowsMade-freeThrowsAttempted"))
                at = a["athlete"]
                players.append(dict(espn_id=str(at.get("id")), Player=at.get("displayName", ""), Date=date, Team=tm, Opp=opp,
                    Points=num(d.get("points")), Rebounds=num(d.get("rebounds")), Assists=num(d.get("assists")),
                    Blocks=num(d.get("blocks")), Steals=num(d.get("steals")), Turnovers=num(d.get("turnovers")),
                    Minutes=mn, FGM=fgm, FGA=fga, **{"3PM": tpm, "3PA": tpa}, FTM=ftm, FTA=fta,
                    **{"Off Reb": num(d.get("offensiveRebounds")), "Def Reb": num(d.get("defensiveRebounds"))},
                    Fouls=num(d.get("fouls")), pos=(at.get("position") or {}).get("abbreviation")))
    for tm in ab:
        opp = [a for a in ab if a != tm][0]; st = teams[tm]; so = teams[opp]
        def g(s_, k): return s_.get(k)
        fgm, fga = pair(g(st, "fieldGoalsMade-fieldGoalsAttempted")); tpm, tpa = pair(g(st, "threePointFieldGoalsMade-threePointFieldGoalsAttempted"))
        ftm, fta = pair(g(st, "freeThrowsMade-freeThrowsAttempted")); oreb = num(g(st, "offensiveRebounds"))
        tov = num(g(st, "totalTurnovers") or g(st, "turnovers"))
        ofgm, ofga = pair(g(so, "fieldGoalsMade-fieldGoalsAttempted")); ofta = pair(g(so, "freeThrowsMade-freeThrowsAttempted"))[1]
        ooreb = num(g(so, "offensiveRebounds")); otov = num(g(so, "totalTurnovers") or g(so, "turnovers"))
        poss = ((fga + 0.44 * fta - oreb + tov) + (ofga + 0.44 * ofta - ooreb + otov)) / 2
        pts, opts = sc[tm], sc[opp]
        trows.append(dict(season=SEASON, team=tm, game_date=date, matchup=f"{tm} {'vs.' if home[tm] else '@'} {opp}", opponent=opp,
            home=home[tm], result="W" if pts > opts else "L", points=pts, opponent_points=opts, point_diff=pts - opts,
            field_goals_made=fgm, field_goal_attempts=fga, field_goal_pct=round(fgm / fga, 3) if fga else 0,
            three_point_makes=tpm, three_point_attempts=tpa, three_point_pct=round(tpm / tpa, 3) if tpa else 0,
            free_throws_made=ftm, free_throw_attempts=fta, offensive_rebounds=oreb,
            defensive_rebounds=num(g(st, "defensiveRebounds")), rebounds=num(g(st, "totalRebounds")),
            assists=num(g(st, "assists")), steals=num(g(st, "steals")), blocks=num(g(st, "blocks")), turnovers=tov,
            effective_fg_pct=round((fgm + 0.5 * tpm) / fga, 4) if fga else 0,
            off_rating_est=round(100 * pts / poss, 4) if poss else 0, def_rating_est=round(100 * opts / poss, 4) if poss else 0))
    return players, trows

def main():
    pf = sorted(glob.glob(str(COUR / f"NBA_players_game_log_{SEASON}_as_of_*.csv")))
    tf = COUR / f"{SEASON}-team-game-results.csv"
    if not pf or not tf.exists(): sys.exit("Aucun export existant à compléter (lancez d'abord un export NBA.com).")
    old_p = pd.read_csv(pf[-1]); old_t = pd.read_csv(tf)
    last = max(old_p.Date.max(), old_t.game_date.max())
    start = (pd.Timestamp(last) - pd.Timedelta(days=1)).date()          # on recharge la veille du dernier jour connu
    today_et = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=5)).date()
    print(f"Source ESPN : matchs du {start} au {today_et} (dernier jour déjà connu : {last})")
    # --- table de rapprochement ID NBA ---
    ids = {}                                                              # (nom normalisé) -> {équipe: ID}
    allp = [old_p[["Player", "ID", "Team"]]]
    for f in glob.glob(str(ARCH / "NBA_players_game_log_*.csv")):
        allp.append(pd.read_csv(f, usecols=["Player", "ID", "Team"]))
    for d in allp:
        for n, i, t in d.drop_duplicates().itertuples(index=False): ids.setdefault(norm(n), {})[t] = int(i)
    mp_file = DATA / "espn_ids.json"
    mp = json.load(open(mp_file)) if mp_file.exists() else {}
    posmap = {}
    for d in [old_p]: posmap.update(dict(zip(d.ID, d.Pos)))
    nstat = {}
    try:
        from nba_api.stats.static import players as sp
        for p in sp.get_players(): nstat.setdefault(norm(p["full_name"]), []).append(int(p["id"]))
    except Exception: pass
    newp, newt, seen = [], [], set(); unmatched = {}
    day = start
    while day <= today_et:
        sb = getj(f"{BASE_URL}/scoreboard?dates={day:%Y%m%d}")
        if sb is None: sys.exit("ESPN ne répond pas.")
        for ev in sb.get("events", []):
            if ev["status"]["type"]["name"] != "STATUS_FINAL" or (ev.get("season") or {}).get("type") != 2: continue
            if ev["id"] in seen: continue
            seen.add(ev["id"])
            js = getj(f"{BASE_URL}/summary?event={ev['id']}")
            if js is None: print("  match ignoré (pas de détail) :", ev["id"]); continue
            p, t = parse_summary(js, day.isoformat(), ev); newp += p; newt += t
        day += dt.timedelta(days=1)
    print(f"  {len(seen)} matchs terminés, {len(newp)} lignes joueurs, {len(newt)} lignes équipes")
    if not newt: print("Rien de nouveau."); return
    rows = []
    for r in newp:
        nid = mp.get(r["espn_id"])
        if nid is None:
            c = ids.get(norm(r["Player"]), {})
            nid = c.get(r["Team"]) or (next(iter(c.values())) if len(set(c.values())) == 1 else None)
            if nid is None:
                s = nstat.get(norm(r["Player"]), [])
                nid = s[0] if len(s) == 1 else None
            if nid is not None: mp[r["espn_id"]] = int(nid)
        if nid is None: unmatched[(r["espn_id"], r["Player"], r["Team"])] = unmatched.get((r["espn_id"], r["Player"], r["Team"]), 0) + 1; continue
        r["ID"] = int(nid); rows.append(r)
    json.dump(mp, open(mp_file, "w"), ensure_ascii=False)
    if unmatched:
        pd.DataFrame([dict(espn_id=k[0], joueur=k[1], equipe=k[2], matchs_ignores=v) for k, v in unmatched.items()]).to_csv(DATA / "espn_joueurs_non_rapproches.csv", index=False)
        print(f"  ATTENTION : {len(unmatched)} joueur(s) sans ID NBA, laissés de côté (donnees/espn_joueurs_non_rapproches.csv)")
    n = pd.DataFrame(rows)
    n["Pos"] = n.ID.map(posmap)
    n["Season"] = SEASON
    n["FD Pts"] = (n.Points + 1.2 * n.Rebounds + 1.5 * n.Assists + 3 * n.Blocks + 3 * n.Steals - n.Turnovers).round(1)
    cols = list(old_p.columns)
    keep = old_p[old_p.Date < start.isoformat()]
    allp_df = pd.concat([keep, n.reindex(columns=cols)], ignore_index=True)
    allp_df = allp_df.sort_values(["ID", "Date"], ascending=[True, False])
    allp_df["Games Ago"] = allp_df.groupby("ID").cumcount() + 1
    allp_df = allp_df.sort_values(["Date", "Player"], ascending=[False, True])
    fn = str(COUR / f"NBA_players_game_log_{SEASON}_as_of_{dt.date.today().isoformat()}.csv")
    allp_df.to_csv(fn, index=False, encoding="utf-8")
    for o in pf:
        if o != fn: Path(o).unlink()
    tt = pd.concat([old_t[old_t.game_date < start.isoformat()], pd.DataFrame(newt).reindex(columns=list(old_t.columns))], ignore_index=True)
    tt = tt.sort_values(["game_date", "team"]); tt.to_csv(tf, index=False, encoding="utf-8")
    print(f"  -> {fn} ({len(allp_df)} lignes) et {tf.name} ({len(tt)} lignes). SOURCE : ESPN (non officielle) pour les derniers jours.")

if __name__ == "__main__":
    main()
