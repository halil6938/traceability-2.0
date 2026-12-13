"""Configuration globale de l'application Traceability."""
import os
import threading
from pathlib import Path

# Verrou global : une seule operation Bluetooth a la fois dans toute l'appli
# (deux scans simultanes peuvent bloquer BlueZ sur le Pi)
BLE_LOCK = threading.Lock()

# Dossiers sur la carte SD du Pi (config permanente)
APP_DIR = Path.home() / "traceability"
DB_PATH = APP_DIR / "config.db"
PENDING_DIR = APP_DIR / "pending_photos"  # photos en attente si pas d'USB
LOG_DIR = APP_DIR / "logs"

USB_SUBDIR = "traceability"  # sous-dossier créé sur la clé

# Parametres ecran — PAYSAGE 800x480
SCREEN_W = 800
SCREEN_H = 480

# Camera
CAMERA_RESOLUTION = (1640, 1232)  # capture haute qualite (ratio 4:3 natif Pi Camera v2)
PREVIEW_RESOLUTION = (640, 480)   # taille livree au preview (reduite par l'ISP
                                  # materiel du Pi : leger pour le CPU)
PREVIEW_SENSOR_MODE = (1296, 972) # mode capteur force pour le preview : le mode
                                  # 4:3 binne 2x2, bien plus net que le mode
                                  # capteur 640x480
CAMERA_ROTATION = 180             # rotation si camera montee de cote : 0, 90, 180 ou 270
FOCUS_DISTANCE_CM = 0             # 0 = autofocus reel avant chaque photo
                                  # (recommande : les modules AF generiques ne
                                  # sont pas calibres). >0 = focus fige a cette
                                  # distance en cm (necessite objectif calibre).
CROP_TO_LABEL = True              # recadre la photo sur l'etiquette detectee
                                  # (objectif grand angle : sans cela beaucoup
                                  # de decor inutile autour du ticket)
RECT_STABLE_FRAMES = 5            # frames consecutifs avec rectangle detecte avant capture
RECT_MIN_AREA_RATIO = 0.08        # aire min du rectangle / aire frame
RECT_ABSENT_FRAMES = 8            # apres une photo, frames consecutifs SANS
                                  # etiquette avant de réarmer (laisse le
                                  # temps de retirer le ticket)
SCAN_INACTIVITY_S = 180           # retour auto au menu si aucune etiquette
                                  # detectee pendant ce delai (mode scan)
HISTORY_INACTIVITY_S = 180        # retour auto au menu si aucun contact (Historique)
SETTINGS_INACTIVITY_S = 180       # retour auto au menu si aucun contact (Parametres)
RECEPTION_INACTIVITY_S = 180      # retour auto au menu si aucun contact (Reception) :
                                  # libere le pistolet et laisse passer les mises a jour
# Temperature maximale acceptee a la reception, pour un fournisseur dont le
# maximum n'a pas ete regle (7 °C : viande)
RECEPTION_TEMP_MAX = 7
NETTOYAGE_INACTIVITY_S = 180      # retour auto au menu (Nettoyage) : l'operateur
                                  # suivant devra s'identifier a nouveau
# Rappel plein ecran si aucune case n'a ete cochee la veille, a partir de cette
# heure et jusqu'au debut de la nuit (0 = pas de rappel)
NETTOYAGE_RAPPEL_HEURE = 7
NETTOYAGE_RAPPEL_REPETE_S = 1800  # delai avant de rappeler a nouveau
NETTOYAGE_JOURS_PASSES = 10       # jours precedents affiches a cote d'aujourd'hui
# La nuit, retour au menu de n'importe quel ecran apres ce delai sans contact :
# un ecran Reception ou Releve laisse ouvert bloquerait sinon le releve
# automatique de 3 h (Bluetooth reserve) et les mises a jour.
# Releve automatique des capteurs : a partir de 3 h, puis nouvel essai toutes
# les heures pour les appareils encore sans releve (capteur hors de portee...)
RELEVE_REESSAI_S = 3600
# Un appareil equipe d'un capteur sans releve du jour est signale a partir de
# cette heure (le releve de 3 h et ses nouveaux essais ont alors eu lieu)
RELEVE_ALERTE_HEURE = 5
NUIT_HEURES = (22, 5)             # de 22 h a 5 h
NUIT_INACTIVITE_S = 1800          # 30 min
SCREEN_OFF_S = 300                # veille de l'ecran apres ce delai sans
                                  # contact (0 = jamais de veille)

# Nom du magasin imprime sur les PDF (vide = nom de la machine).
# Reglable a distance : "NOM_MAGASIN": "Boucherie de St Priest".
NOM_MAGASIN = ""

# Retention photos (6 mois)
PHOTO_RETENTION_DAYS = 180

# --- Controle a distance (verrou + reglages) ---
# Chaque Pi lit SON fichier : <REMOTE_CONTROL_BASE>/<device_id>.json sur GitHub.
REMOTE_CONTROL_BASE = ("https://raw.githubusercontent.com/"
                       "halil6938/traceability-2.0/master/devices")
REMOTE_POLL_S = 20      # frequence de verification (secondes) : compromis
                        # entre reactivite du verrou et trafic reseau
DEVICE_ID = ""          # identifiant de CE Pi (= nom du fichier) ; vide = nom d'hote

# --- Mise a jour automatique du code (voir src/updater.py) ---
REPO_URL = "https://github.com/halil6938/traceability-2.0.git"
REPO_DIR = Path.home() / "traceability-2.0"  # depot local (clone au besoin)
REPO_BRANCH = "master"
UPDATE_CHECK_S = 900         # verification toutes les 15 min
UPDATE_QUIET_HOURS = (2, 5)  # heures creuses des mises a jour « auto »
UPDATE_MAX_PENDING_H = 24    # au-dela, appliquer meme hors heures creuses
                             # (Pi eteint la nuit)

# --- Signe de vie Telegram (voir src/heartbeat.py) ---
HEARTBEAT_HOUR = 8           # heure du message quotidien « en ligne »
HEARTBEAT_CHECK_S = 1800     # frequence de verification (30 min)

# Couleurs UI
# Style visuel : "classic" (actuel) ou "rounded" (cases arrondies qui
# s'enfoncent au toucher, memes couleurs).
# Reglable a distance, client par client.
STYLE = os.environ.get("TRACEABILITY_STYLE", "classic")   # variable : essais

COLOR_BG = "#1e293b"
COLOR_FG = "#f1f5f9"
COLOR_PRIMARY = "#0ea5e9"
COLOR_SUCCESS = "#22c55e"
COLOR_DANGER = "#ef4444"
COLOR_WARNING = "#f59e0b"
COLOR_CARD = "#334155"
COLOR_MUTED = "#94a3b8"
COLOR_NETTOYAGE = "#8b5cf6"       # violet : 4e case du menu (Nettoyage)

# Fonts
FONT_TITLE = ("DejaVu Sans", 24, "bold")
FONT_BIG = ("DejaVu Sans", 20, "bold")
FONT_MED = ("DejaVu Sans", 14)
# Largeur des barres de defilement (px) : facile a attraper au doigt
SCROLLBAR_W = 20
FONT_SMALL = ("DejaVu Sans", 11)

APP_DIR.mkdir(parents=True, exist_ok=True)
PENDING_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
