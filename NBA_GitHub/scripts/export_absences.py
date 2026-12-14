# -*- coding: utf-8 -*-
"""Rapport officiel de blessures NBA -> CSV.
Source : PDF publiés par la NBA (https://www.nba.com/injury-report), mis à jour toute la journée.
Usage : python export_absences.py [dossier_de_sortie]
Sortie : absences_AAAA-MM-JJ_HHMM.csv + absences_latest.csv (dernier rapport lu)
Colonnes : date_match, heure_ET, match, equipe, joueur_rapport, statut, raison, rapport_date, rapport_heure_ET, url
"""
import sys, re, io, time, csv, datetime as dt
from pathlib import Path
try:
    import requests, pdfplumber
    from zoneinfo import ZoneInfo
except ImportError as e:
    sys.exit(f"Module manquant : {e}. Lancez : py -m pip install requests pdfplumber tzdata")

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_{d}_{h}.pdf"
ET = ZoneInfo("America/New_York")
STATUS = ("Out", "Doubtful", "Questionable", "Probable", "Available")
TEAMS = ["Atlanta Hawks","Boston Celtics","Brooklyn Nets","Charlotte Hornets","Chicago Bulls","Cleveland Cavaliers","Dallas Mavericks","Denver Nuggets","Detroit Pistons","Golden State Warriors","Houston Rockets","Indiana Pacers","LA Clippers","Los Angeles Clippers","Los Angeles Lakers","Memphis Grizzlies","Miami Heat","Milwaukee Bucks","Minnesota Timberwolves","New Orleans Pelicans","New York Knicks","Oklahoma City Thunder","Orlando Magic","Philadelphia 76ers","Phoenix Suns","Portland Trail Blazers","Sacramento Kings","San Antonio Spurs","Toronto Raptors","Utah Jazz","Washington Wizards"]
TEAMRX = "|".join(sorted(map(re.escape, TEAMS), key=len, reverse=True))

def candidates(now_et):
    """URL possibles, du plus récent au plus ancien (pas de 15 minutes, 3 jours en arrière)."""
    t = now_et.replace(minute=(now_et.minute // 15) * 15, second=0, microsecond=0)
    for k in range(0, 3 * 96):
        s = t - dt.timedelta(minutes=15 * k)
        h12 = s.strftime("%I_%M%p")          # ex. 08_30PM (format 2026)
        yield s, BASE.format(d=s.strftime("%Y-%m-%d"), h=h12)
        if s.minute == 0:                    # ancien format horaire : 01PM
            yield s, BASE.format(d=s.strftime("%Y-%m-%d"), h=s.strftime("%I%p"))

def fetch_latest(max_try=400):
    now = dt.datetime.now(ET)
    ses = requests.Session(); ses.headers["User-Agent"] = "Mozilla/5.0"
    n = 0
    for s, url in candidates(now):
        n += 1
        if n > max_try: break
        try:
            r = ses.get(url, timeout=20)
        except Exception as e:
            time.sleep(1); continue
        if r.status_code == 200 and r.content[:4] == b"%PDF":
            return s, url, r.content
    return None, None, None

def parse_text(text):
    """Analyse le texte d'un rapport (une chaîne). Retourne une liste de dictionnaires."""
    rows = []; cur = dict(date="", time="", match="", team=""); last = None
    rx_full = re.compile(rf"^(?P<date>\d\d/\d\d/\d{{4}})\s+(?P<time>\d\d:\d\d) \(ET\)\s+(?P<match>[A-Z]{{3}}@[A-Z]{{3}})\s+(?P<rest>.*)$")
    rx_time = re.compile(rf"^(?P<time>\d\d:\d\d) \(ET\)\s+(?P<match>[A-Z]{{3}}@[A-Z]{{3}})\s+(?P<rest>.*)$")
    rx_team = re.compile(rf"^(?P<team>{TEAMRX})\s+(?P<rest>.*)$")
    rx_pl = re.compile(rf"^(?P<name>[^,]+?, [^,]+?)\s+(?P<st>{'|'.join(STATUS)})\b\s*(?P<reason>.*)$")
    for raw in text.splitlines():
        l = raw.strip()
        if not l or l.startswith("Injury Report:") or l.startswith("Page ") or l.startswith("Game Date"):
            continue
        rest = l
        m = rx_full.match(l)
        if m:
            cur.update(date=m["date"], time=m["time"], match=m["match"]); rest = m["rest"]; last = None
        else:
            m = rx_time.match(l)
            if m:
                cur.update(time=m["time"], match=m["match"]); rest = m["rest"]; last = None
        m = rx_team.match(rest)
        if m:
            cur["team"] = m["team"]; rest = m["rest"]; last = None
        if rest.strip().upper().startswith("NOT YET SUBMITTED"):
            continue
        m = rx_pl.match(rest)
        if m:
            last = dict(date_match=cur["date"], heure_ET=cur["time"], match=cur["match"], equipe=cur["team"],
                        joueur_rapport=m["name"].strip(), statut=m["st"], raison=m["reason"].strip())
            rows.append(last)
        elif last is not None and not rx_team.match(rest):
            last["raison"] = (last["raison"] + " " + rest).strip()      # ligne de raison continuée
    return rows

def pdf_text(content):
    out = []
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for p in pdf.pages:
            out.append(p.extract_text() or "")
    return "\n".join(out)

if __name__ == "__main__":
    print("Recherche du dernier rapport officiel de blessures de la NBA…")
    s, url, content = fetch_latest()
    if content is None:
        sys.exit("Aucun rapport trouvé (NBA.com injoignable ou pas de rapport récent). Les absences ne sont pas mises à jour.")
    (OUT / "dernier_rapport.pdf").write_bytes(content)      # copie du PDF lu (utile en cas de doute)
    rows = parse_text(pdf_text(content))
    if not rows: print("ATTENTION : aucune ligne joueur lue (rapport vide ou format modifié). Voir dernier_rapport.pdf.")
    stamp = s.strftime("%Y-%m-%d_%H%M")
    cols = ["date_match","heure_ET","match","equipe","joueur_rapport","statut","raison","rapport_date","rapport_heure_ET","url"]
    for r in rows:
        r.update(rapport_date=s.strftime("%Y-%m-%d"), rapport_heure_ET=s.strftime("%H:%M"), url=url)
    for fn in (OUT / f"absences_{stamp}.csv", OUT / "absences_latest.csv"):
        with open(fn, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    from collections import Counter
    print(f"Rapport du {s:%d/%m/%Y %H:%M} (heure de l'Est) : {len(rows)} lignes joueurs")
    print("  Statuts :", dict(Counter(r["statut"] for r in rows)))
    print("  Source :", url)
