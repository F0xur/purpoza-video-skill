# Charte Purpoza (vidéo)

Purpoza est la marque de Noah. Sa charte est séparée de celle de Blue Star : ne jamais les mélanger.

## Couleurs
| Rôle | Valeur | Dans le moteur |
|---|---|---|
| Vert (accent) | `#C5FC50` (197, 252, 80) | `LIME` |
| Anthracite (fond foncé, texte foncé) | `#282828` (40, 40, 40) | `DARK` |
| Blanc | `#FFFFFF` | `WHITE` |

Trois styles d'aplat seulement (`STYLE` dans `engine/montage.py`) :
- `"dark"` : fond anthracite, texte blanc ;
- `"lime"` : fond vert, texte anthracite ;
- `"white"` : fond blanc, texte anthracite.

Interdit : vert en texte sur du blanc, dégradés, ombres portées, halos, contours arrondis, bleu Blue Star.

## Formes
- **Aucun arrondi**, nulle part (aplats, sous-titres, cartes, bouton, captures). Tout est un rectangle net.
- Les coches sont dessinées en petits carrés (pixels), jamais une icône arrondie.
- Le logo : le cygne origami vert (`assets/brand/logo-purpoza-vert.png`), seul, centré, sur anthracite.

## Typographie
- Une seule police : **Archivo** variable (`assets/brand/Archivo-var.ttf`, licence OFL).
- Aplats : graisse 700, 56 px (accroche : 84 px). Sous-titres : 700, 54 px. Bouton : 700, 56 px.
- Sous-texte de carte vidéo : 500. Titre de carte vidéo : 800.

## Mise en page (1080 × 1920)
- Les aplats vivent **dans le ciel, au-dessus de la tête** : premier aplat à `TOP = 190` px du haut.
- Largeur utile 980 px ; une ligne trop longue rétrécit d'elle-même (`fit`), jamais de retour à la ligne dans un aplat.
- Hauteur de ligne 92 px, écart 12 px entre aplats et entre lignes, marge intérieure 30 px.
- Lignes centrées horizontalement.
- Sous-titres centrés à `SUB_Y = 1700` px (hauteur tracée par Ben), donc en bas, sous les mains, au-dessus de l'interface Instagram.
- Rien ne doit couvrir le visage. Si un objet gêne dans un coin, `BASE_ZOOM` recadre tous les plans (recadrage pur).

## Image
- Couleurs du rush intactes : aucun étalonnage, aucun filtre.
- Un plan sur deux est resserré de 8 % sur le visage (`ZOOM = 1.08`, centré à `FACE_Y = 900`) : ça cache les jump cuts.
- Export SDR BT.709, 1080 × 1920, cadence d'origine (30 ou 60 i/s).
