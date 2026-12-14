# -*- coding: utf-8 -*-
"""Blessés de longue durée (et tous les joueurs « Out ») depuis le flux public d'ESPN.
Complète le rapport officiel NBA, qui ne couvre que les équipes ayant un match proche.
Usage : python export_absences_espn.py [dossier_de_sortie]   ->   absences_espn.csv
Source non officielle : ESPN peut modifier ce flux sans prévenir."""
import sys, csv, datetime as dt
from pathlib import Path
try:
    import requests
except ImportError as e:
    sys.exit(f"Module manquant : {e}. Lancez : py -m pip install requests")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT.mkdir(parents=True, exist_ok=True)
URLS = ["https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries",
        "https://site.web.api.espn.com/apis/site/v2/sports/basketball/nba/injuries"]
COLS = ["equipe", "joueur", "statut_espn", "retour", "raison", "maj", "source"]

def parse_espn(js):
    rows = []
    for t in js.get("injuries", []) or []:
        team = t.get("displayName") or (t.get("team") or {}).get("displayName") or ""
        for i in t.get("injuries", []) or []:
            a = i.get("athlete") or {}
            det = i.get("details") or {}
            ret = det.get("returnDate") or ""
            typ = " ".join(x for x in [det.get("type") or (i.get("type") or {}).get("description") or "", det.get("detail") or "", det.get("side") or ""] if x).strip()
            com = (i.get("shortComment") or i.get("longComment") or "").strip()
            rows.append(dict(equipe=team, joueur=(a.get("displayName") or a.get("fullName") or "").strip(),
                             statut_espn=i.get("status") or (i.get("type") or {}).get("description") or "",
                             retour=str(ret)[:10], raison=(typ + (" : " + com if com and typ else com))[:300],
                             maj=str(i.get("date") or "")[:10], source="ESPN"))
    return [r for r in rows if r["joueur"] and r["equipe"]]

if __name__ == "__main__":
    js = None
    for u in URLS:
        try:
            r = requests.get(u, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200:
                js = r.json(); print("Source :", u); break
            print("  HTTP", r.status_code, u)
        except Exception as e:
            print("  échec", u, e)
    if js is None: sys.exit("ESPN injoignable : absences ESPN non mises à jour.")
    rows = parse_espn(js)
    if not rows: sys.exit("ATTENTION : aucune ligne lue dans le flux ESPN (format modifié ?). Absences ESPN non mises à jour.")
    with open(OUT / "absences_espn.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    from collections import Counter
    print(f"ESPN : {len(rows)} lignes joueurs, {len(set(r['equipe'] for r in rows))} équipes")
    print("  Statuts :", dict(Counter(r["statut_espn"] for r in rows)))
