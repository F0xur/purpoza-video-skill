# Motion design Purpoza

Tout le motion est dessiné image par image par `engine/montage.py` (Pillow), sur un calque transparent posé sur
la vidéo. Chaque pub déclare ses animations dans `<projet>/pubs/NN.py`, exécuté par le moteur : les fonctions
ci-dessous y sont directement disponibles. Tous les temps sont en secondes **dans la vidéo dérushée**.

## Courbes et durées (ne pas changer)
| Nom | Bézier | Usage |
|---|---|---|
| `MOVE` | (.37, 0, .56, 1) | entrées des aplats, cartes, curseur |
| `ENTER` | (.16, 1, .3, 1) | valeur par défaut de `prog` (coches, logo) |
| `EXIT` | (.7, 0, .84, 0) | sortie en fondu |

- **Entrée d'un aplat** (`reveal`) : volet de gauche à droite + montée de 16 px, 0,35 s, commence 0,1 s avant le mot.
- **Sortie** : fondu de 0,3 s qui finit à `t_out`. Tous les aplats d'un écran sortent ensemble.
- **Coche** : tracée carré par carré en 0,25 s au temps `t_coche`.
- **Bouton** : le curseur arrive en 0,8 s, clique, le bouton s'enfonce de 5 % pendant 0,12 s.
- **Outro** (2,4 s après la dernière image du dérush) : grille de carrés anthracite de 60 px qui recouvre l'image
  dans un ordre aléatoire en 0,45 s, puis le cygne (420 px de large) apparaît en fondu + montée de 24 px en 0,6 s.
  La dernière image de Noah reste figée sous la grille.

## Les composants

### `stack(t_in, t_out, lignes, size=56, lh=92)` : l'écran de base
`lignes` = liste de lignes ; une ligne = liste d'aplats côte à côte `(texte, style, t, t_coche)`.
- `style` : `"dark"`, `"lime"` ou `"white"` ;
- `t` : moment où l'aplat apparaît (temps du mot dans `plan/NN.json`) ;
- `t_coche` : `None`, ou le temps où une coche se trace dans un carré à droite de l'aplat.
```python
stack(0.0, 4.6, [[("ChatGPT Ads", "lime", 0.05, None)], [("vient de sortir", "dark", 0.8, None)]], size=84, lh=120)  # accroche
stack(34.2, 39.2, [[("Se renseigne sur ChatGPT", "white", 34.6, 35.3)], [("Clique sur le lien", "white", 36.1, 36.7)],
                   [("Réserve un appel", "lime", 38.2, 38.6)]])                                                         # étapes cochées
stack(24.8, 28.5, [[("Taux de conversion", "dark", 24.9, None)],
                   [("ChatGPT", "lime", 25.9, None), (">", "dark", 26.4, None), ("Bouche à oreille", "white", 27.3, None)]])  # comparaison
```
Accroche : `size=84, lh=120` (ou 62-66 / 104-108 si elle est longue). Écran chargé (4 lignes) : `size=50, lh=84`.

### `search(t_in, t_out, requête, t0, t1, t_annonce)`
Barre « Recherche » blanche à en-tête anthracite ; la requête se tape lettre par lettre de `t0` à `t1`
(curseur qui clignote ensuite), puis l'annonce « Annonce | Votre entreprise » sort à `t_annonce`.
```python
search(50.8, 61.3, "meilleure entreprise pour trouver une assurance sur Paris", 51.3, 55.2, 59.4)
```

### `video_card(t_in, t_out, titre, sous_titre)`
Carte anthracite avec un carré vert et un triangle de lecture, quand Noah parle d'une vidéo (VSL).
```python
video_card(72.0, 78.2, "Vidéo VSL", "Stratégie publicitaire sur ChatGPT")
```

### `button(t_in, t_out, texte, t_clic, sous_texte=None)`
Bouton vert, le curseur arrive et clique à `t_clic` (quand il dit « cliquez »). Le sous-texte anthracite arrive 2,2 s après.
```python
button(79.2, 86.9, "Prendre rendez-vous", 80.8, "avec moi ou une personne de l'équipe")
```

### `shot(t_in, t_out, clé, étiquette=None, w=980)`
Capture d'un compte publicitaire dans un cadre anthracite, avec une étiquette verte optionnelle au-dessus.
Déclare d'abord la capture dans la pub (fichier dans `<projet>/screens/`, recadrage gauche, haut, droite, bas) :
```python
SHOTS["virage"] = ("screen-2.png", (1559, 500, 2716, 1056))
shot(120.0, 126.0, "virage", "Virage Prépa : leads de 4,59 € à 12,25 €")
```
Recadre sur les colonnes de résultats : jamais le nom du compte ni des campagnes, texte lisible sur un téléphone.

## Sous-titres
- Lignes de 22 caractères au plus, coupées à la fin de phrase (ou à une virgule après 10 caractères).
- Bandeau anthracite (opacité 235/255) derrière la ligne ; le mot en cours est sur un aplat vert, texte anthracite ;
  les autres mots en blanc. La ligne s'affiche du premier mot jusqu'à 0,5 s après le dernier.
- Corrections (s'appliquent aux sous-titres seulement) :
```python
FIX.update({"Méta": "Meta", "GOO": "GEO"})                    # un mot -> un mot
PAIRS += [(("Cha", "GPT"), ("ChatGPT",)), (("300", "000"), ("300 000",))]   # suite de mots -> suite de mots
```
`FIX` contient déjà ChadGPT → ChatGPT, ads → Ads, Méta → Meta, 1000 → 1 000.

## Réglages de pub (rarement)
- `BASE_ZOOM = 1.05` : resserre tous les plans (objet gênant au bord). `ZOOM` / `FACE_Y` : zoom alterné.
- Les écrans peuvent laisser des trous : sans aplat, on voit juste Noah et le sous-titre. C'est voulu.
