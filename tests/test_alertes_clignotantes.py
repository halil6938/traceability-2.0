"""Alertes plein ecran clignotantes : livraison trop chaude, et rappel de la
fiche de nettoyage de la veille."""
import time
from datetime import date, datetime, timedelta

from _harness import setup, cleanup  # noqa: E402
sandbox = setup("alertes_")

from src import ble_thermo, config, database, remote_lock, screen, ui_common  # noqa: E402

config.REMOTE_CONTROL_BASE = ""
config.REPO_URL = ""
config.SCREEN_OFF_S = 0
screen.on = screen.off = lambda: True
database.init_db()
database.set_meta("setup_done", "1")
database.set_meta("reception_thermo_mac", "07:b4:ec:14:67:5a")


class FauxPistolet:
    mesure = None

    def __init__(self, mac):
        self.status = ble_thermo.ST_CONNECTED

    def start(self):
        pass

    stop = start

    def poll(self):
        t, FauxPistolet.mesure = FauxPistolet.mesure, None
        return t


ble_thermo.ThermoConnection = FauxPistolet
ble_thermo.HAS_BLEAK = True

from src import ui_main  # noqa: E402
from src.ui_main import App, MainMenu  # noqa: E402
from src.ui_nettoyage import NettoyageScreen  # noqa: E402


class TestApp(App):
    def attributes(self, *a):
        if a and a[0] in ("-fullscreen", "-topmost"):
            return None
        return super().attributes(*a)

    def winfo_screenwidth(self):
        return 800

    def winfo_screenheight(self):
        return 480

    def focus_force(self):
        pass


class FausseDate(datetime):
    heure = 12

    @classmethod
    def now(cls, tz=None):
        return datetime.combine(date.today(), datetime.min.time()).replace(hour=cls.heure)


ui_main.datetime = FausseDate
app = TestApp()
app.geometry("800x480+20+20")
erreurs = []
app.report_callback_exception = lambda et, ev, tb: erreurs.append(f"{et.__name__}: {ev}")


def pump(ms=80):
    fin = time.time() + ms / 1000
    while time.time() < fin:
        app.update()
        time.sleep(0.005)


def tous(w):
    out = [w]
    for e in w.winfo_children():
        out += tous(e)
    return out


def bouton(w, texte):
    return next((b for b in tous(w) if ui_common.est_bouton(b)
                 and str(b.cget("text")) == texte), None)


def textes(w):
    return " ".join(str(x.cget("text")) for x in tous(w) if x.winfo_class() == "Label")


def alertes():
    return [p for p in ui_common.modales_ouvertes() if "TROP CHAUDE" in textes(p)]


def verifier_tient(alerte):
    for w in tous(alerte):
        if w.winfo_class() == "Label" or ui_common.est_bouton(w):
            x, y = w.winfo_rootx() - app.winfo_rootx(), w.winfo_rooty() - app.winfo_rooty()
            assert x >= 0 and y >= 0 and x + w.winfo_width() <= 802 \
                and y + w.winfo_height() <= 482, (w.cget("text"), x, y)


pump(200)

# --- livraison trop chaude ------------------------------------------------------
database.add_supplier("Viandes du Lyonnais")
fournisseur = database.list_suppliers()[0]
assert fournisseur["temp_max"] == 7, "maximum par defaut d'un nouveau fournisseur"
for nom, maximum in (("Ancien sans maximum", None), ("Volailles", 4)):
    database.add_supplier(nom)
    database.set_supplier_temp_max(database.list_suppliers()[-1]["id"], maximum)
database.set_meta("reception_max_defaut", "")     # base d'avant cette version
database.init_db()
assert [s["temp_max"] for s in database.list_suppliers()] == [7, 7, 4]
database.set_supplier_temp_max(database.list_suppliers()[1]["id"], None)
database.init_db()                                # redemarrage : choix respecte
assert database.list_suppliers()[1]["temp_max"] is None
print("0. maximum 7 °C par defaut, reglages existants gardes : OK")
app.show_reception(); pump(1800)                 # attente du pistolet passee
vu = {}


def tirer(t):
    """Une pression sur la gachette : deux trames rapprochees, puis silence."""
    FauxPistolet.mesure = t
    pump(400)
    FauxPistolet.mesure = t
    pump(3000)


def operateur():
    mesure = ui_common.modales_ouvertes()[-1]
    tirer(7.0)
    vu["limite"] = len(alertes())                # pile au maximum : accepte
    tirer(7.4)
    vu["chaud"] = textes(alertes()[-1])
    verifier_tient(alertes()[-1])
    fonds = set()
    for _ in range(20):
        pump(100)
        zone = next(w for w in alertes()[-1].winfo_children() if w.winfo_class() == "Frame"
                    and w.winfo_manager() == "pack" and w.pack_info()["side"] == "top")
        fonds.add(str(zone.cget("bg")))
    vu["fonds"] = fonds
    tirer(8.5)                                   # nouvelle mesure : une seule alerte
    vu["nombre"], vu["chaud2"] = len(alertes()), textes(alertes()[-1])
    pump(500)
    bouton(alertes()[-1], "J'ai compris").invoke(); pump()
    vu["apres"] = len(alertes())
    vu["ouverte"] = mesure.winfo_exists()
    bouton(mesure, "Enregistrer").invoke()


app.after(100, operateur)
app.current._measure(fournisseur)
pump()
assert vu["limite"] == 0, "alerte alors que le maximum n'est pas depasse"
assert "7.4 °C" in vu["chaud"] and "maximum 7 °C" in vu["chaud"], vu
assert vu["fonds"] == {config.COLOR_DANGER, "white"}, vu["fonds"]
assert vu["nombre"] == 1 and "8.5" in vu["chaud2"], vu
assert vu["apres"] == 0 and vu["ouverte"], vu
assert [r["temperature"] for r in database.receptions_on(date.today())] == [8.5]
print("1. livraison trop chaude : alerte clignotante, puis enregistrement possible : OK")

# --- rappel nettoyage -------------------------------------------------------------
app.show_menu(); pump()
hier = date.today() - timedelta(days=1)


def tick(heure):
    FausseDate.heure = heure
    app._dernier_rappel = 0
    app._rappel_tick(); pump()
    return app._rappel_affiche()


assert not tick(9), "rappel alors qu'aucun element n'est a nettoyer"
for nom in ("Plan de travail", "Billot", "Trancheuse"):
    database.add_element(nom)
database.add_operateur("Karim", "KB")
op = database.list_operateurs()[0]
elements = database.list_elements()
assert not tick(9), "rappel pour des elements crees aujourd'hui"
with database.connect() as c:
    c.execute("UPDATE nettoyage_elements SET created_at='2026-01-01T08:00:00'")
assert not tick(6), "rappel avant 7 h"
app.show_reception(); pump()
assert not tick(7), "rappel pendant une reception"
app.current._back(); pump()
config.SCREEN_OFF_S = 300
app._sleep(); pump()
assert tick(7) and app._sleep_overlay is None, "le rappel doit rallumer l'ecran"
assert textes(app._rappel) == "⚠ NETTOYAGE D'HIER À REMPLIR"
verifier_tient(app._rappel)
app._last_touch = 0
app._sleep_tick(); pump()
assert app._sleep_overlay is None, "veille par-dessus le rappel"
config.SCREEN_OFF_S = 0
print("2. aucune case hier : rappel des 7 h, depuis le menu, ecran rallume : OK")

pump(500)
bouton(app._rappel, "Plus tard").invoke(); pump()
app._rappel_tick(); pump()
assert not app._rappel_affiche(), "rappel redonne trop tot"
app._dernier_rappel -= config.NETTOYAGE_RAPPEL_REPETE_S
app._rappel_tick(); pump()
assert app._rappel_affiche(), "pas de nouveau rappel apres 30 min"
assert not tick(22), "le rappel doit s'arreter la nuit"
print("3. « Plus tard », arret a 22 h : OK")

database.cocher_nettoyage(elements[0]["id"], date.today(), op["id"])
assert tick(9), "une case d'aujourd'hui ne remplit pas la fiche d'hier"
pump(500)
bouton(app._rappel, "✨ Remplir").invoke(); pump()
assert isinstance(app.current, NettoyageScreen)
bouton(app.current, "Karim").invoke(); pump()
assert app.current.jour_affiche == hier
app.current._cases[elements[1]["id"]].invoke(); pump()
assert list(database.nettoyages_periode(hier, hier)) == [(elements[1]["id"], hier.isoformat())]
app.current._back(); pump()
assert isinstance(app.current, MainMenu)
assert not tick(10), "une seule case cochee hier suffit"
app.show_nettoyage(); pump()
app.current._choisir(op); pump()
assert app.current.jour_affiche == date.today(), "depuis le menu : fiche du jour"
app.current._back(); pump()
print("4. « Remplir » ouvre la veille ; une seule case suffit : OK")

database.decocher_nettoyage(elements[1]["id"], hier, op["id"])
app._lock_overlay = object()
assert not tick(9), "rappel sur un appareil verrouille"
app._lock_overlay = None
assert tick(9)
pump(500)
bouton(app._rappel, "Fermé hier").invoke(); pump()
assert not tick(10), "rappel malgre « Ferme hier »"
database.set_meta("nettoyage_rappel_ignore", "2000-01-01")
assert tick(10), "le rappel doit revenir les autres jours"
ui_common.close_modal(app._rappel)
print("5. appareil verrouille, « Ferme hier » : OK")

remote_lock.apply_config({"NETTOYAGE_RAPPEL_HEURE": 9})
assert not tick(8) and tick(9)
ui_common.close_modal(app._rappel)
remote_lock.apply_config({"NETTOYAGE_RAPPEL_HEURE": 0})
assert not tick(9), "0 = pas de rappel"
print("6. heure reglable a distance, 0 = jamais : OK")

assert not erreurs, erreurs
app.destroy()
cleanup(sandbox)
print("\nTOUS LES TESTS OK")
