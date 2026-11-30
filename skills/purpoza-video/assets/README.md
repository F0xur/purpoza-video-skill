# Assets

## Dans le repo (`brand/`)
- `Archivo-var.ttf` : la police Purpoza (Google Fonts, licence SIL Open Font License, libre).
- `logo-purpoza-vert.png` : le cygne vert de l'outro.
- `cursor.png` : le curseur du bouton.

## Pas dans le repo (licences) : `sfx/` et `musique/`
Les bruitages et la musique viennent de banques de sons dont la licence interdit de les redistribuer tels quels
sur un dépôt public. Ils voyagent donc à part, dans un zip privé :

- sur le Mac de Ben : `./pack-assets.sh` → `~/Downloads/purpoza-assets-prives.zip` ;
- sur l'autre ordinateur (AirDrop, Drive privé, clé USB…) : `./install.sh ~/Downloads/purpoza-assets-prives.zip`.

Fichiers attendus (le moteur les cherche par début de nom) :

| Dossier | Fichier | Source |
|---|---|---|
| `sfx/` | `soft-pop-sfx-433612.mp3` | Pixabay, son n° 433612 |
| `sfx/` | `ipad_click-99325.mp3` | Pixabay, son n° 99325 |
| `sfx/` | `phone-typing-333292.mp3` | Pixabay, son n° 333292 |
| `sfx/` | `pop-up-notify-smooth-modern-332448.mp3` | Pixabay, son n° 332448 |
| `sfx/` | `universfield-computer-mouse-click-352734.mp3` | Pixabay (Universfield), n° 352734 |
| `sfx/` | `simple-whoosh-382724.mp3` | Pixabay, son n° 382724 |
| `sfx/` | `button-202966.mp3` | Pixabay, son n° 202966 |
| `musique/` | `audit-prospection MENUBUMP002.mp3` | morceau maison Blue Star (démarre à 3,70 s) |

Sans le zip : télécharger chaque son sur pixabay.com/sound-effects (chercher le nom), le renommer comme
ci-dessus, et mettre une musique calme sans voix dans `musique/`.
