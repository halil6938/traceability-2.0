"""Erreurs du cloud Tuya : la vraie raison est affichee, au lieu de « aucun
appareil » ou « capteur hors de portee »."""
import json
import time

from _harness import setup, cleanup  # noqa: E402
sandbox = setup("tuya_")

from src import database, sensor_reader, tuya_reader  # noqa: E402

database.init_db()
tuya_reader.set_creds("id", "secret")
jeton, reponse = {}, {}


class Cloud(tuya_reader.tinytuya.Cloud):
    """Le vrai client tinytuya, dont seul le reseau est simule."""
    def _tuyaplatform(self, uri, *a, **k):
        return jeton["r"] if uri.startswith("token") else reponse["r"]


tuya_reader.tinytuya.Cloud = Cloud
JETON_OK = {"success": True, "result": {"access_token": "x"}, "t": time.time() * 1000}
capteurs = [{"mac": "abc", "device_id": 1, "kind": "wifi"}]


def erreur_liste():
    try:
        return tuya_reader.list_cloud_devices()
    except RuntimeError as e:
        return str(e)


for j, r, attendu in (
        (JETON_OK, {"success": False, "code": 28841002,
                    "msg": "No permissions. Your subscription to cloud development "
                           "plan has expired."}, "Abonnement Tuya expiré"),
        ({"success": False, "code": 1004, "msg": "sign invalid"}, None, "Clés Tuya incorrectes"),
        ({"success": False, "code": 1002, "msg": "clientId is invalid"}, None,
         "Clés Tuya incorrectes"),
        (JETON_OK, {"success": False, "code": 1106, "msg": "permission deny"},
         "permission deny"),
        (JETON_OK, None, "pas de réponse")):
    jeton["r"], reponse["r"] = j, r
    if r is not None or j is not JETON_OK:        # tinytuya ne liste pas une reponse vide
        assert attendu in erreur_liste(), erreur_liste()
    resultats, err = sensor_reader.read_all(capteurs)
    assert resultats == {} and attendu in err, err
print("1. abonnement expire, cles fausses, refus : raison affichee : OK")

jeton["r"] = JETON_OK
reponse["r"] = {"success": True, "result": {"devices": [], "total": 0, "has_more": False}}
assert erreur_liste() == []
reponse["r"] = {"success": True, "result": {"devices": [
    {"id": "ABC", "name": "Vitrine", "product_name": "T&H"}], "has_more": False}}
assert erreur_liste() == [{"id": "ABC", "name": "Vitrine", "product": "T&H"}]
print("2. liste vide ou remplie : inchangee : OK")

reponse["r"] = {"success": True, "result": {"properties": [
    {"code": "temp_current", "value": 32, "time": time.time() * 1000}]}}
assert sensor_reader.read_all(capteurs) == ({"abc": 3.2}, None)
assert json.loads(database.get_meta("capteurs_pile_faible")) == []
print("3. lecture normale : inchangee : OK")

cleanup(sandbox)
print("\nTOUS LES TESTS OK")
