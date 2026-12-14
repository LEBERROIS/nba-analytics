# -*- coding: utf-8 -*-
"""Actualisation complète : export NBA -> absences officielles -> reconstruction du classeur.
Lancé par ACTUALISER.bat.  Options : --skip-export  --skip-absences  --classeur <chemin>"""
import sys, os, json, glob, shutil, subprocess, time, datetime as dt
from pathlib import Path
from cfg import *

LOG = BASE / "actualisation_log.txt"
class Tee:
    def __init__(s, f): s.f = f; s.o = sys.__stdout__
    def write(s, x): s.o.write(x); s.f.write(x); s.f.flush()
    def flush(s): s.o.flush(); s.f.flush()
_lf = open(LOG, "w", encoding="utf-8"); sys.stdout = Tee(_lf); sys.stderr = sys.stdout
T0 = time.time()
def step(msg): print(f"\n=== [{time.strftime('%H:%M:%S')}] {msg}", flush=True)
def run(script, *args, fatal=True):
    r = subprocess.run([sys.executable, "-I" if False else "-u", str(HERE / script), *args], cwd=str(HERE), capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout, end=""); 
    if r.stderr.strip(): print(r.stderr, end="")
    if r.returncode != 0:
        print(f"*** {script} a échoué (code {r.returncode})")
        if fatal: sys.exit(1)
        return False
    return True

args = sys.argv[1:]
SKIP_EXPORT = "--skip-export" in args; SKIP_ABS = "--skip-absences" in args
SRC = None
if "--classeur" in args: SRC = Path(args[args.index("--classeur") + 1])

# ---------- 0) saisies de l'utilisateur à conserver ----------
def extract_user(path):
    import openpyxl
    out = {"SUIVI PARIS": {}, "MARCHÉS PARIS": {}, "ABSENCES": []}
    tmp = TMP / "copie_lecture.xlsx"; shutil.copy2(path, tmp)
    wb = openpyxl.load_workbook(tmp, read_only=True, data_only=False)
    def rows(name, c1, c2, r2):
        if name not in wb.sheetnames: return
        for i, row in enumerate(wb[name].iter_rows(min_row=5, max_row=r2, min_col=c1, max_col=c2, values_only=True)):
            yield i + 4, row
    for r, row in rows("SUIVI PARIS", 1, 15, 304):
        d = {c: v for c, v in enumerate(row) if v not in (None, "") and not (isinstance(v, str) and v.startswith("=")) and (c <= 10 or c == 14)}
        if d: out["SUIVI PARIS"][r] = d
    for r, row in rows("MARCHÉS PARIS", 1, 9, 104):
        d = {c: v for c, v in enumerate(row) if v not in (None, "") and not (isinstance(v, str) and v.startswith("="))}
        if d: out["MARCHÉS PARIS"][r] = d
    for r, row in rows("ABSENCES", 2, 10, 504):
        if any(v not in (None, "") for v in row) and not str(row[5] or "").startswith("Rapport officiel"):
            out["ABSENCES"].append(list(row))
    wb.close(); tmp.unlink(missing_ok=True)
    return out
def _enc(o):
    if isinstance(o, (dt.datetime, dt.date)): return {"__dt__": o.isoformat()}
    raise TypeError
def _dec(d): return __import__("pandas").Timestamp(d["__dt__"]) if "__dt__" in d else d
UF = DATA / "saisies_utilisateur.json"
step("Lecture de vos saisies (paris, cotes, absences manuelles) dans le dernier classeur")
user = None
prev = SRC or next(iter(sorted(glob.glob(str(BASE / "NBA_Analytics_2026-27_*.xlsx")), key=os.path.getmtime, reverse=True)), None)
if prev is None:
    cands = sorted(glob.glob(str(BASE / "NBA_Analytics_*.xlsx")), key=os.path.getmtime, reverse=True); prev = cands[0] if cands else None
if prev:
    try:
        user = extract_user(prev)
        print(f"  Classeur lu : {Path(prev).name} -> {len(user['SUIVI PARIS'])} lignes de paris, {len(user['MARCHÉS PARIS'])} lignes de cotes, {len(user['ABSENCES'])} absences manuelles")
        json.dump(user, open(UF, "w", encoding="utf-8"), default=_enc, ensure_ascii=False)
    except Exception as e:
        print("  Lecture impossible :", e)
if user is None and UF.exists():
    user = json.load(open(UF, encoding="utf-8"), object_hook=_dec); print("  Saisies reprises de la sauvegarde", UF.name)
if user is None: print("  Aucune saisie antérieure trouvée.")

# ---------- 1) données ----------
if not SKIP_EXPORT:
    step("Téléchargement des matchs (NBA.com via nba_api)")
    if not run("export_nba.py", fatal=False):
        step("NBA.com ne répond pas : source de secours ESPN (non officielle)"); run("export_nba_espn.py")
else: step("Export des matchs ignoré (--skip-export)")
if not SKIP_ABS:
    step("Rapport officiel de blessures NBA"); 
    if not run("export_absences.py", str(ABSD), fatal=False): print("  -> absences non mises à jour (le dernier rapport enregistré, s'il existe, est conservé)")
    step("Absences ESPN (blessés de longue durée, complément)")
    if not run("export_absences_espn.py", str(ABSD), fatal=False): print("  -> absences ESPN non mises à jour (le dernier fichier, s'il existe, est conservé)")
# ---------- 2) calculs ----------
step("Préparation des données (1/3)"); run("etl2.py")
step("Préparation des données (2/3)"); run("etl3.py")
step("Préparation des données (3/3)"); run("prep.py")
if "--app-seulement" in args:
    step("Données de l'application téléphone/tablette (sans reconstruire le classeur)")
    run("export_app.py"); step(f"TERMINÉ en {int(time.time()-T0)} s (application seule)"); sys.exit(0)
# ---------- 3) classeur ----------
step("Construction du classeur (plusieurs minutes)")
sys.path.insert(0, str(HERE)); os.chdir(HERE)
import build
out = BASE / f"NBA_Analytics_2026-27_{dt.datetime.now():%Y-%m-%d_%H%M}.xlsx"
print(build.build(str(out), user=user))
# ---------- 3 bis) application téléphone / tablette ----------
step("Données de l'application téléphone/tablette (dossier application)")
run("export_app.py", fatal=False)
# ---------- 4) ménage : on garde les 3 derniers classeurs ----------
olds = sorted(glob.glob(str(BASE / "NBA_Analytics_2026-27_*.xlsx")), key=os.path.getmtime, reverse=True)
for o in olds[3:]:
    try: os.remove(o)
    except Exception: pass
step(f"TERMINÉ en {int(time.time()-T0)//60} min {int(time.time()-T0)%60} s : {out.name}")
print("Les formules se calculent à l'ouverture dans Excel (quelques dizaines de secondes).")
