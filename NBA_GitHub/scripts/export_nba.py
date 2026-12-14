# -*- coding: utf-8 -*-
"""Export NBA 2026-27 -> 2 CSV au format du classeur NBA Analytics.
Usage :  python export_nba.py            (saison 2026-27, saison régulière)
         python export_nba.py 2026-27 "Regular Season"
Sorties (dans le dossier courant) :
   NBA_players_game_log_2026-27_as_of_AAAA-MM-JJ.csv
   2026-27-team-game-results.csv
"""
import sys, time, glob, datetime as dt
from pathlib import Path
from cfg import *
import pandas as pd
from nba_api.stats.endpoints import leaguegamelog

SEASON = sys.argv[1] if len(sys.argv) > 1 else "2026-27"
STYPE  = sys.argv[2] if len(sys.argv) > 2 else "Regular Season"
TODAY  = dt.date.today().isoformat()

def get(player_or_team, tries=5):
    for k in range(tries):
        try:
            time.sleep(1.5)
            r = leaguegamelog.LeagueGameLog(season=SEASON, season_type_all_star=STYPE,
                    player_or_team_abbreviation=player_or_team, timeout=90)
            return r.get_data_frames()[0]
        except Exception as e:
            print(f"  tentative {k+1}/{tries} échouée : {e}")
            time.sleep(8*(k+1))
    sys.exit("Échec : NBA.com ne répond pas. Réessayez plus tard ou depuis un autre réseau.")

# ---------- joueurs ----------
print("Téléchargement des logs joueurs…")
p = get("P")
p["Date"] = pd.to_datetime(p["GAME_DATE"]).dt.strftime("%Y-%m-%d")
p["Opp"]  = p["MATCHUP"].str.replace(r"^.*(vs\.|@)\s*", "", regex=True)
# poste : repris des anciens fichiers du classeur (même ID joueur) s'ils sont présents
pos = {}
for f in glob.glob(str(ARCH/"NBA_players_game_log_*.csv"))+glob.glob(str(COUR/"NBA_players_game_log_*.csv")):
    d = pd.read_csv(f, usecols=["ID", "Pos"]).dropna().drop_duplicates("ID")
    pos.update(dict(zip(d.ID, d.Pos)))
p["Pos"] = p["PLAYER_ID"].map(pos)
p["Season"] = SEASON
p["FD Pts"] = (p.PTS + 1.2*p.REB + 1.5*p.AST + 3*p.BLK + 3*p.STL - p.TOV).round(1)   # formule FanDuel
p = p.sort_values(["PLAYER_ID", "GAME_DATE"], ascending=[True, False])
p["Games Ago"] = p.groupby("PLAYER_ID").cumcount() + 1
out = pd.DataFrame({
    "Date": p.Date, "Player": p.PLAYER_NAME, "ID": p.PLAYER_ID, "Team": p.TEAM_ABBREVIATION,
    "Opp": p.Opp, "Pos": p.Pos, "Season": p.Season, "Points": p.PTS, "Rebounds": p.REB,
    "Assists": p.AST, "Blocks": p.BLK, "Steals": p.STL, "Turnovers": p.TOV,
    "Minutes": p.MIN.round().astype(int), "FGM": p.FGM, "FGA": p.FGA, "3PM": p.FG3M, "3PA": p.FG3A,
    "FTM": p.FTM, "FTA": p.FTA, "Off Reb": p.OREB, "Def Reb": p.DREB, "Fouls": p.PF,
    "FD Pts": p["FD Pts"], "Games Ago": p["Games Ago"]})
out = out.sort_values(["Date", "Player"], ascending=[False, True])
fn = str(COUR / f"NBA_players_game_log_{SEASON}_as_of_{TODAY}.csv")
out.to_csv(fn, index=False, encoding="utf-8"); print(f"  {len(out)} lignes -> {fn}")

# ---------- équipes ----------
print("Téléchargement des matchs d'équipes…")
t = get("T")
opp = t[["GAME_ID", "TEAM_ABBREVIATION", "PTS"]].rename(columns={"TEAM_ABBREVIATION": "opponent", "PTS": "opponent_points"})
t = t.merge(opp, on="GAME_ID"); t = t[t.TEAM_ABBREVIATION != t.opponent]
t["_b"] = t.FGA + 0.44*t.FTA - t.OREB + t.TOV
ob = t[["GAME_ID", "TEAM_ABBREVIATION", "_b"]].rename(columns={"TEAM_ABBREVIATION": "opponent", "_b": "_ob"})
t = t.merge(ob, on=["GAME_ID", "opponent"], how="left")
poss = (t._b + t._ob) / 2                              # possessions estimées : moyenne des deux équipes
res = pd.DataFrame({
    "season": SEASON, "team": t.TEAM_ABBREVIATION, "game_date": pd.to_datetime(t.GAME_DATE).dt.strftime("%Y-%m-%d"),
    "matchup": t.MATCHUP, "opponent": t.opponent,
    "home": ~t.MATCHUP.str.contains("@"), "result": t.WL, "points": t.PTS, "opponent_points": t.opponent_points,
    "point_diff": t.PTS - t.opponent_points, "field_goals_made": t.FGM, "field_goal_attempts": t.FGA,
    "field_goal_pct": t.FG_PCT.round(3), "three_point_makes": t.FG3M, "three_point_attempts": t.FG3A,
    "three_point_pct": t.FG3_PCT.round(3), "free_throws_made": t.FTM, "free_throw_attempts": t.FTA,
    "offensive_rebounds": t.OREB, "defensive_rebounds": t.DREB, "rebounds": t.REB, "assists": t.AST,
    "steals": t.STL, "blocks": t.BLK, "turnovers": t.TOV,
    "effective_fg_pct": ((t.FGM + 0.5*t.FG3M)/t.FGA).round(4),
    "off_rating_est": (100*t.PTS/poss).round(4), "def_rating_est": (100*t.opponent_points/poss).round(4)})
res = res.sort_values(["game_date", "team"])
fn2 = str(COUR / f"{SEASON}-team-game-results.csv")
res.to_csv(fn2, index=False, encoding="utf-8"); print(f"  {len(res)} lignes -> {fn2}")
for old in glob.glob(str(COUR / f"NBA_players_game_log_{SEASON}_as_of_*.csv")):
    if old != fn: Path(old).unlink()                    # on ne garde que l'export du jour
print("Export terminé.")
