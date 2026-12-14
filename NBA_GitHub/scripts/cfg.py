# Chemins communs à tous les scripts (dossier NBA_Actualisation)
from pathlib import Path
HERE = Path(__file__).resolve().parent
BASE = HERE.parent
DATA = BASE / "donnees"
ARCH = DATA / "archives"      # saisons précédentes + données figées
COUR = DATA / "courant"       # exports du jour (saison 2026-27)
ABSD = DATA / "absences"      # rapports officiels de blessures
TMP  = BASE / "temp"          # fichiers intermédiaires
TMP.mkdir(exist_ok=True)

# Joueurs retenus dans les blocs de formules par joueur (TENDANCES) : en dessous, trop peu jouent pour parier
MIN_MATCHS_JOUEUR = 3     # matchs joués en 2026-27
MIN_MINUTES_JOUEUR = 10   # minutes moyennes en 2026-27
MIN_MPG_PARIS = 20        # tops de paris : seuls les joueurs jouant au moins ce nombre de minutes en moyenne (les bookmakers ne proposent que les joueurs de rotation)
