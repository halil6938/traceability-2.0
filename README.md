# Traceability 2.0

Application de traçabilité pour Raspberry Pi 3 (écran tactile 5" 800×480, **paysage**) :

- 📷 **Scan ticket** : détection auto d'étiquettes blanches sur fond contrasté, capture automatique.
- 🌡 **Relevés de température** : saisie tactile quotidienne par appareil (frigo/congélateur) avec alerte hors seuils. Capteurs **BLE** (Brifit WS07) et **WiFi Tuya** (lecture via le cloud Smart Life — nécessite des clés API sur iot.tuya.com ; ⚠ le plan gratuit « Trial » expire tous les 6 mois, à renouveler sur iot.tuya.com si les lectures WiFi tombent en erreur d'autorisation).
- 🚚 **Réception** : relevé de température des produits livrés par fournisseur, via thermomètre Bluetooth (pistolet IR HoldPeak HP-985C-APP) ou saisie manuelle.
- 📊 **Historique** mensuel consultable et modifiable (tickets, températures, réceptions).
  Une réception oubliée se rattrape depuis **Historique ▸ Réceptions ▸ + Ajouter**
  (fournisseur, jour du mois affiché, température) ; chaque ligne est aussi
  modifiable et supprimable. Les jours à venir ne sont pas sélectionnables.
- ⏱ **Retour auto au menu** après 3 min d'inactivité, sur Réception, Scan ticket,
  Historique (et le tableau du Relevé de température) et Paramètres — suspendu
  tant qu'une fenêtre (mesure, numpad, confirmation) est ouverte. Délais réglables
  à distance (`RECEPTION_INACTIVITY_S`, `SCAN_INACTIVITY_S`, `HISTORY_INACTIVITY_S`,
  `SETTINGS_INACTIVITY_S`).
- ✨ **Nettoyage** (4e case du menu) : fiche de suivi du nettoyage et de la
  désinfection. L'opérateur choisit son prénom, puis touche la case du jour des
  éléments nettoyés : elle affiche ses initiales. Les 10 jours précédents sont
  affichés à côté et se cochent aussi ; ◀ ▶ remontent plus loin dans le temps.
  Seul celui qui a coché peut décocher. Opérateurs et éléments se gèrent avec « ⚙ Gérer » (retirés = archivés,
  les fiches passées restent complètes). Historique ▸ Nettoyage : fiche du mois
  et export PDF (`nettoyage_AAAA-MM.pdf`). Retour au menu après 3 min sans
  contact (`NETTOYAGE_INACTIVITY_S`) : l'opérateur suivant doit s'identifier.
  **Rappel** : si aucune case n'a été cochée la veille, un écran rouge clignotant
  s'affiche à partir de 7 h (et rallume l'écran), puis revient toutes les 30 min
  jusqu'à 22 h. Une seule case cochée suffit à l'arrêter ; « Fermé hier » aussi,
  jusqu'au lendemain. « Remplir » ouvre la fiche de la veille. Heure réglable
  à distance
  (`NETTOYAGE_RAPPEL_HEURE`, de 1 à 21 ; 0 = jamais).
- 📄 **Export PDF** par mois sur clé USB (températures + réceptions), avec le nom
  du magasin (`NOM_MAGASIN`, réglable à distance). Les valeurs saisies à l'écran
  sont marquées d'un `*`, les réceptions au-dessus du maximum du fournisseur en rouge.
- 🗂 **Rien n'est effacé de l'historique** : retirer un appareil ou un fournisseur
  le sort des listes, mais ses relevés restent dans l'historique et les PDF (le
  rajouter sous le même nom le remet en service).
- 🌡 **Seuil de réception par fournisseur** (Réception ▸ Fournisseurs ▸ Modifier) :
  une livraison au-dessus du maximum déclenche une alerte plein écran clignotante
  dès la mesure, puis reste signalée en rouge. Maximum par défaut : 7 °C ;
  champ vidé = pas de contrôle.
- ✍ **Une saisie manuelle prime** : un capteur n'écrase jamais une température
  saisie à la main le même jour.
- 🗑 **Purge auto** des photos > 6 mois.
- 🔒 **Contrôle à distance** : verrou + réglages via `remote_control.json` (voir plus bas).

## Contrôle à distance (verrou + réglages)

Chaque Pi lit périodiquement (≈20 s) **son propre fichier** `devices/<nom-du-pi>.json`
(le nom d'hôte du Pi), qu'on édite directement sur GitHub (téléphone ou PC). Un fichier
par client → pour en bloquer un, on ouvre juste son fichier. Gabarit :
[`devices/_modele.json`](devices/_modele.json).

`devices/raspstpriest.json` :
```json
{
  "locked": true,
  "message": "Application suspendue.\nContactez votre fournisseur.",
  "config": { "COLOR_PRIMARY": "#e11d48", "SCAN_INACTIVITY_S": 120 }
}
```

Nouveau client : copier `_modele.json` en `<hostname>.json` (voir `hostname` sur le Pi).

- **Bloquer** : `locked: true` + un `message`. Un overlay plein écran non fermable
  s'affiche. Le blocage est mémorisé localement → il **survit au redémarrage** de
  l'appli et du Pi, et à une coupure internet. Débloquer : remettre `locked: false`.
- **Régler à distance** (`config`) : liste blanche = `COLOR_*` (format `#rrggbb`),
  `STYLE`, `NOM_MAGASIN` (nom imprimé sur les PDF), `SCAN_INACTIVITY_S`,
  `HISTORY_INACTIVITY_S`, `SETTINGS_INACTIVITY_S`, `RECEPTION_INACTIVITY_S`,
  `NUIT_INACTIVITE_S`, `NETTOYAGE_RAPPEL_HEURE`,
  `SCREEN_OFF_S`, `HEARTBEAT_HOUR`, `RECT_STABLE_FRAMES`, `PHOTO_RETENTION_DAYS`,
  `FOCUS_DISTANCE_CM`, `CAMERA_ROTATION`. Une valeur inconnue/invalide est ignorée.
  Les nombres sont **bornés** (une faute de frappe ne peut pas tout casser) :
  retours au menu de 30 s à 1 h, `PHOTO_RETENTION_DAYS` d'au moins 30 jours,
  `SCREEN_OFF_S` à 0 (jamais) ou de 30 s à 24 h, `HEARTBEAT_HOUR` de 0 à 23,
  `CAMERA_ROTATION` à 0, 90, 180 ou 270. Une valeur hors limites est ignorée.
  Le menu se redessine dès qu'un réglage change. **Retirer une ligne** remet le
  réglage à sa valeur d'origine (sans redémarrage).
- Une coupure réseau **conserve le dernier état connu** (jamais de blocage accidentel).
  Un Pi non listé est considéré comme autorisé.
- ⚠ Blocage **dissuasif** (soft) : un accès physique + technique peut le contourner.
  Activer la **2FA** sur le compte GitHub (le Pi exécute ce que dit le dépôt).

## Architecture

```
traceability/
├── main.py                   # point d'entrée
├── src/
│   ├── config.py             # chemins, couleurs, polices
│   ├── database.py           # SQLite : appareils, relevés, pending
│   ├── usb_manager.py        # détection USB + sync
│   ├── purge.py              # suppression > 6 mois
│   ├── pdf_export.py         # export mensuel PDF
│   ├── camera_scan.py        # preview + détection rectangle + capture
│   ├── ui_common.py          # widgets + clavier tactile
│   ├── ui_setup.py           # wizard premier lancement
│   ├── ble_thermo.py         # pistolet IR HoldPeak HP-985C-APP (BLE)
│   ├── ble_reader.py         # capteurs frigo BLE (Brifit WS07)
│   ├── tuya_reader.py        # capteurs frigo WiFi Tuya (cloud Smart Life)
│   ├── sensor_reader.py      # lecture combinee BLE + WiFi
│   ├── ui_main.py            # menu principal + routeur
│   ├── ui_reception.py       # réception fournisseurs + lecture pistolet
│   ├── ui_history.py         # tableau mensuel + export
│   └── ui_settings.py        # gestion appareils
├── tools/                    # diagnostic (ble_e2e.py, focus_probe.py)
│                             # + déploiement (prepare_master.sh, set_client.sh)
├── requirements.txt
├── install.sh
└── traceability.service
```

## Installation sur le Raspberry Pi

1. Copier le dossier `traceability/` sur le Pi (clé USB, SCP, git clone...).
2. `cd traceability && bash install.sh`
3. Redémarrer : l'appli se lance automatiquement.

## Identifiants communs à plusieurs Pi

Le jeton Telegram et les clés Tuya sont les mêmes sur toutes tes machines ;
seul le nom d'hôte diffère. Après une installation depuis GitHub (où rien
n'est hérité d'une image), une seule commande les applique :

```bash
python3 tools/finaliser.py --exporter  # écrit le fichier depuis un Pi déjà configuré
python3 tools/finaliser.py             # le cherche sur la clé USB et l'applique
python3 tools/finaliser.py --etat      # ce qui est déjà configuré (secrets masqués)
python3 tools/finaliser.py --exemple   # crée un modèle vierge
```

`--exporter` est le plus simple pour constituer la clé : il récupère les
identifiants d'une machine qui fonctionne, sans avoir à les retrouver chez
BotFather ou sur iot.tuya.com.

Le fichier `identifiants.txt` reste sur la clé USB : il n'est jamais copié sur
le Pi, et il est exclu du dépôt. **Garde cette clé, ne la laisse pas chez un
client** — le jeton permet de piloter le bot, les clés Tuya donnent accès au
compte capteurs.

## Style visuel « arrondi »

Deuxième apparence, activable **client par client** sans toucher au code, dans
`devices/<nom>.json` :

```json
{ "config": { "STYLE": "rounded" } }
```

`"classic"` (défaut) : l'apparence d'origine. `"rounded"` : mêmes couleurs, cases
aux coins arrondis qui **s'enfoncent au toucher** (rebord sombre qui se
« tasse », contenu compris), sur toute l'appli — menus, boutons, pavé numérique,
fenêtres de saisie et de confirmation.

- L'action n'est validée qu'au **relâchement sur la case** ; glisser le doigt
  ailleurs avant de relâcher l'annule.
- Les grandes cases du menu ont 28 px d'écart et une **zone morte de 12 px** sur
  le pourtour : un appui qui déborde n'ouvre plus la case voisine.
- Après chaque changement d'écran, le toucher est ignoré pendant 0,4 s
  (contact parasite ou second appui impatient).
- Icône **WiFi** dans l'en-tête du menu : verte connecté, rouge barrée coupé.
- Essai sur PC : `Essayer sur ce PC.bat` (arrondi) ou `… (ancien style).bat`.
- `python tests/run_all.py` fait passer chaque test dans **les deux** styles.

## Essayer l'application sur un PC

Double-cliquer sur **`Essayer sur ce PC.bat`** (ou `python tools/run_pc.py`).

Ouvre l'appli dans une fenêtre 800×480 (la taille de l'écran du Pi). Pratique
pour essayer une modification **avant** de la pousser : les Pi suivent `master`,
donc tout ce qui est poussé finit déployé.

- Données isolées dans `_local/` : aucune configuration réelle n'est touchée.
- **Contrôle à distance, mise à jour automatique et signe de vie désactivés** —
  un essai sur PC ne peut ni verrouiller ni mettre à jour quoi que ce soit.
- La caméra utilise la webcam du PC : l'autofocus et la calibration ne sont pas
  représentatifs du module du Pi.
- `Échap` bascule le plein écran. Pour repartir de zéro : supprimer `_local/`.

Prérequis (une seule fois) : `pip install opencv-python-headless pillow reportlab bleak tinytuya`

## Tests automatiques

```bash
python tests/run_all.py
```

11 tests qui pilotent réellement l'application (interface comprise) et vérifient
les points qui ont posé problème en production : dialogues enchaînés qui figeaient
l'appli, contact sur écran en veille qui ne doit déclencher aucun bouton, une seule
photo par ticket, recadrage sur l'étiquette, calibration du focus, mise à jour
annulée si le code ne démarre pas, signe de vie, effacement des données client,
rattrapage d'une réception.

Chaque test s'exécute isolé (dossier temporaire, aucun réseau) : ni la config d'un
Pi ni celle du PC ne sont touchées. Certains ouvrent brièvement une fenêtre, c'est
normal. **À lancer avant chaque fabrication de carte SD.**

## Signe de vie Telegram (parc à distance)

Chaque Pi annonce sur Telegram son état, sa version et son verrou :

- **immédiat** à l'installation et à chaque mise à jour ;
- **immédiat quand le verrou change** — c'est la confirmation que l'ordre donné
  sur GitHub a bien été reçu par l'appareil (quelques dizaines de secondes) ;
- **quotidien** à partir de `HEARTBEAT_HOUR` (8 h par défaut, réglable à distance) :
  `boucherie-durand — en ligne, version 0558d3c` ou `— VERROUILLE, …`.

Un Pi qui ne donne plus signe de vie est hors ligne — c'est à l'exploitant de le
remarquer, rien ne surveille à sa place.

Configuration, **une seule fois sur le Pi modèle** (les identifiants partent dans
l'image et sont conservés par `prepare_master.sh`) :

1. Dans Telegram, écrire à **@BotFather** → `/newbot` → il donne un **jeton**.
2. Écrire un message quelconque à ce nouveau bot (sinon il ne peut pas répondre).
3. Sur le Pi :

```bash
python3 ~/traceability-app/tools/set_telegram.py --chat-id <jeton>   # trouve le chat_id
python3 ~/traceability-app/tools/set_telegram.py <jeton> <chat_id>   # enregistre
python3 ~/traceability-app/tools/set_telegram.py --test              # message d'essai
```

Seuls le **nom du magasin** et la **version** sont transmis — aucune donnée client.
Le jeton étant présent dans l'image, il se retrouve sur chaque Pi installé : en cas
de fuite, le régénérer via @BotFather suffit à tout invalider.

## Veille de l'écran

Après `SCREEN_OFF_S` secondes sans contact (600 par défaut, `0` = jamais),
l'application éteint l'écran : rétroéclairage coupé **et** voile noir plein écran.

Ce voile est le point important : il **absorbe le contact qui réveille
l'appareil**. Avec la veille du système, ce contact est transmis à l'application
et déclenche le bouton situé sous le doigt — l'opérateur se retrouve alors dans
un menu au hasard. Ici, le premier contact ne fait que rallumer.

L'appli désactive donc la veille du système au démarrage (`xset`) pour en garder
la maîtrise. Le délai est réglable à distance (`SCREEN_OFF_S` dans `config`).

## Mise à jour automatique du code

Chaque Pi compare toutes les 15 min le code déployé à la branche `master` du
dépôt. Si elle a avancé, il récupère la nouvelle version, **vérifie qu'elle
démarre**, puis redémarre l'application. Il suffit donc de pousser sur GitHub
pour mettre à jour tout le parc.

Garde-fous — une mauvaise version ne doit pas paralyser les magasins :

- mise à jour **uniquement quand l'appli est au repos** (menu principal), jamais
  pendant un scan ou une mesure ;
- en mode `auto`, **seulement entre 2 h et 5 h** — sauf si la mise à jour attend
  depuis plus de 24 h (Pi éteint la nuit) ;
- le nouveau code est **chargé en test avant d'être adopté** ; s'il ne démarre
  pas, **retour automatique à la version précédente** (journalisé dans
  `~/traceability/logs/update.log`) ;
- un commit qui ne touche **que** `devices/*.json` (verrou, réglages, mode de
  mise à jour) est enregistré sans redémarrer l'application — éditer le fichier
  de contrôle n'interrompt donc jamais un magasin ;
- pilotage par appareil dans `devices/<hostname>.json` :

```json
{ "update": "auto" }
```
`auto` (défaut) · `now` (dès que possible, pour un correctif urgent) ·
`off` (fige la version de ce client).

**Essayer une nouveauté sur un seul Pi** : la publier sur une branche à part
(ex. `essai-nettoyage`), puis ajouter dans le fichier de ce Pi seulement :

```json
{ "update": "now", "branche": "essai-nettoyage" }
```
Les autres Pi restent sur `master`. Essai concluant : fusionner la branche dans
`master` puis retirer la ligne `branche`. Essai raté : retirer la ligne
`branche`, le Pi revient tout seul à la version normale. Pendant l'essai, la
ligne « version » des **Paramètres** affiche `(essai : <branche>)`.

La version déployée et le nom du Pi sont affichés en bas de l'écran
**Paramètres** (utile pour le support à distance).

⚠ Le Pi exécute le code du dépôt : garder la **2FA** active sur le compte
GitHub, et tester avant de pousser.

## Déployer sur plusieurs Pi (clonage de carte SD)

Le clonage emporte tous les réglages système déjà faits sur le Pi maître
(rotation de l'écran, `dtoverlay=ov5647,vcm`, Bluetooth, démarrage auto) —
c'est ce qui rend la méthode rapide. Matériel identique requis.

**1. Préparer l'image modèle** (sur le Pi maître, une seule fois) :

```bash
bash tools/prepare_master.sh        # --garder-wifi pour conserver le WiFi
sudo poweroff                       # ÉTEINDRE, surtout ne pas redémarrer
```

Efface les données du client (relevés, appareils, fournisseurs, capteurs,
calibration caméra), les identifiants uniques (clés SSH, machine-id) et les
WiFi mémorisés. **Conserve les clés cloud Tuya** (compte développeur commun).

**2. Copier la carte SD** dans une image, sur le PC (Raspberry Pi Imager →
« Lire », ou Win32DiskImager → *Read*).

**3. Flasher chaque nouveau Pi** avec cette image via Raspberry Pi Imager, en
renseignant dans les **réglages avancés** (roue crantée) :
- un **nom d'hôte unique** = le nom du client (`boucherie-durand`) — c'est
  l'identifiant du [contrôle à distance](#contrôle-à-distance-verrou--réglages) ;
- le **WiFi du magasin**.

Si le nom n'a pas été défini au flashage : `bash tools/set_client.sh boucherie-durand`.

**4. Sur place**, au premier démarrage :
1. Assistant : créer les appareils (frigos/congélateurs) avec leurs seuils.
2. **Réception → ⚙ Fournisseurs** : fournisseurs + MAC du pistolet BLE.
3. **Paramètres → 📡 Capteurs temp.** : **📡 Ajouter BLE** (détection des
   capteurs à proximité, ou ⌨ pour saisir l'adresse) et **🌐 Ajouter WiFi**
   (liste du cloud Tuya), puis **Assigner** chaque capteur à un appareil.
4. **Paramètres → 📷 Test caméra → 🎯 Calibrer** (propre à chaque montage).
5. Sur GitHub, créer `devices/<nom-du-client>.json` (copie de `_modele.json`)
   pour pouvoir verrouiller ce Pi à distance. Sans fichier, il fonctionne
   normalement.

## Fonctionnement de nuit et alertes

- Relevé automatique des capteurs **à partir de 3 h**. Tant qu'un appareil équipé
  d'un capteur n'a pas son relevé du jour (capteur hors de portée, Pi éteint…),
  un **nouvel essai a lieu toutes les heures**, pour ce seul appareil : le relevé
  de 3 h des autres n'est jamais remplacé.
- **Relevé manquant** : un appareil équipé d'un capteur est signalé dans le menu
  dès **5 h** s'il n'a pas son relevé du jour ; un appareil sans capteur (saisi à
  la main) seulement s'il manque celui de la veille.
- De **22 h à 5 h**, un écran laissé ouvert revient au menu après 30 min sans
  contact (`NUIT_INACTIVITE_S`) : sinon le Bluetooth resterait réservé (relevé de
  3 h bloqué) et les mises à jour ne s'installeraient pas.
- Alertes « trop chaud » **et « trop froid »**, affichées sur n'importe quel écran
  (elles rallument l'écran en veille).
- Menu principal : ligne d'alerte pour les relevés manquants et les **piles faibles**
  (capteurs WiFi Tuya ; les capteurs Bluetooth n'indiquent pas leur pile).
- **Heure non vérifiée** (en orange dans le menu) : le Pi 3 n'a pas d'horloge
  interne ; démarré sans internet, il peut être à la mauvaise heure et mal dater
  relevés, réceptions et photos. Un petit module horloge (RTC, ~5-10 €) évite ce
  risque.

## Stockage

- **Carte SD** (`~/traceability/`) : base SQLite (config + relevés), photos en attente si USB absente,
  logs (plafonnés à 500 Ko par fichier, deux anciennes copies). La présence de la
  clé USB est vérifiée sans y écrire, et rien n'est réécrit en base si rien n'a
  changé : moins d'usure de la clé et de la carte SD.
- **Clé USB** (`/media/pi/<VOLUME>/traceability/`) : photos (`photos/YYYY-MM/…jpg`), exports PDF (`exports/`),
  **sauvegardes de la base** (`sauvegardes/config_AAAA-MM-JJ.db`), et les
  **tableaux mensuels** : `temperatures/`, `receptions/`, `nettoyage/`.

### Tableaux mensuels sur la clé

Le **1er de chaque mois** (à partir de 2 h), les tableaux du mois écoulé sont
enregistrés en PDF sur la clé, un dossier par élément, un fichier par mois :
`temperatures/temperatures_AAAA-MM.pdf`, `receptions/receptions_AAAA-MM.pdf`,
`nettoyage/nettoyage_AAAA-MM.pdf`. Clé absente ou Pi éteint ce jour-là : c'est
fait dès que possible ensuite, et les mois manqués sont rattrapés (12 au plus).
La première fois, tous les mois depuis la mise en service du Pi sont
enregistrés (12 derniers au plus).

### Sauvegarde et restauration de la base

Chaque nuit (à partir de 2 h, ou dès que la clé est rebranchée), une copie de la
base est écrite sur la clé USB ; les **14 dernières** sont gardées. Elle contient
tout l'historique (relevés, réceptions, appareils, fournisseurs, réglages) mais
**pas les identifiants** (jeton Telegram, clés Tuya) : la clé reste chez le client.

Restaurer (carte SD changée, base abîmée) :

1. arrêter l'appli : `sudo systemctl stop traceability`
2. copier la sauvegarde voulue à la place de `~/traceability/config.db`
3. redémarrer : `sudo systemctl start traceability`
4. remettre les identifiants : `python3 ~/traceability-app/tools/finaliser.py`

Si l'USB est absente au moment d'une photo, elle est stockée localement puis synchronisée automatiquement dès la reconnexion.

## Mise au point de la caméra (module autofocus)

Sur les modules AF clones (OV5647-AF…), l'autofocus continu n'est pas fiable :
le pilote expose bien le moteur, mais la lentille peut rester où elle était —
d'où une image nette un jour et floue après un redémarrage.

Comme la caméra est montée à distance fixe, on **calibre une fois** :

1. Placer un ticket à la distance de travail définitive (support en place).
2. **Paramètres → 📷 Test caméra → 🎯 Calibrer** (~10 s) : l'appli balaye toutes
   les positions de lentille, mesure la netteté à chacune (passe large puis
   fine) et **fige la meilleure**, enregistrée en base (`camera_lens_position`).
3. La mise au point est alors identique à chaque démarrage, sans autofocus.

**↺ Auto** efface la calibration et revient à l'autofocus automatique.
Prérequis : `dtoverlay=ov5647,vcm` dans `/boot/firmware/config.txt`
(+ `camera_auto_detect=0`) pour que le moteur de mise au point soit piloté.

## Premier lancement

Un assistant demande d'ajouter au moins un appareil (nom, seuil min/max). Modifiable ensuite dans Paramètres.

## Sortir du plein écran / quitter

- `Échap` : basculer plein écran (pour debug).
- Quitter l'appli : **appui long (3 s)** sur la ligne de version, en bas de
  Paramètres (réservé à l'installateur : l'appli ne se relance qu'au prochain
  redémarrage du Pi, et le verrouillage à distance ne s'applique plus).

## Raccourcis utiles

```bash
sudo systemctl status traceability    # état du service
sudo systemctl restart traceability   # redémarrer
journalctl -u traceability -f         # suivre les logs
```
