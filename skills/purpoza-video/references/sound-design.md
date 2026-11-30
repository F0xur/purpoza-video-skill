# Sound design Purpoza

Tout est calculé par `montage.py <projet> NN audio` (numpy) dans `cache/NN-mix.wav`, puis collé à la vidéo au rendu.
On ne lit jamais le son pour vérifier : on mesure (`verifier.sh` donne le volume intégré en LUFS).

## Voix
- Piste du dérush, normalisée `loudnorm I=-15 : TP=-1.5 : LRA=7` (−15 LUFS, crête vraie −1,5 dB).
- Aucun autre traitement (pas d'égaliseur, pas de compresseur ajouté).

## Musique
- Un seul morceau, discret, en continu : `assets/musique/` (le morceau maison « MENUBUMP002 » démarre à 3,70 s,
  le moteur le sait ; tout autre morceau démarre à 0, ou choisis-le avec la variable `MUSIC=/chemin.mp3`).
- Volume : **8 % quand Noah se tait, environ 5 % sous la voix** (ducking automatique : enveloppe de la voix
  sur 50 ms, lissée sur 0,3 s, baisse jusqu'à 40 %). C'est le niveau de la VSL de Noah.
- Si la pub est plus longue que le morceau : bouclé avec un fondu enchaîné de 1,5 s.
- Fondu de sortie de 2 s à la toute fin.

## Bruitages (dans `assets/sfx/`, cherchés par début de nom)
| Moment | Fichier | Gain | Décalage |
|---|---|---|---|
| Chaque aplat qui apparaît | `soft-pop-sfx…` | 0,10 | 0,05 s avant |
| Chaque coche | `ipad_click…` | 0,12 | au temps de la coche |
| Requête tapée (`search`) | `phone-typing…` | 0,05 | au début de la frappe |
| Annonce qui sort (`search`) | `pop-up-notify-smooth-modern-332448.mp3` | 0,10 | 0,05 s avant |
| Clic du bouton | `universfield-computer-mouse-click…` | 0,25 | au clic |
| Grille de l'outro | `simple-whoosh-382724…` | 0,10 | début de la grille |
| Apparition du cygne | `button-202966…` | 0,08 | 0,1 s après la fin du discours |

Chaque bruitage est normalisé, coupé à 1,2 s, avec un fondu de 50 ms. Le mélange final est écrêté à ±0,89.
Ajouter un nouveau type d'animation = lui donner son son dans `CUES` au même niveau (0,05 à 0,25), jamais plus fort.

## Contrôle
`verifier.sh` doit donner environ **−15 LUFS** (−14,5 à −15,5). Plus fort : un bruitage trop fort ou une musique
mal réglée. On ne monte jamais la musique au-dessus de 8 %.
