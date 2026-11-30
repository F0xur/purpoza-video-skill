# Quoi écrire à l'écran

Le texte à l'écran sert à **retenir** ce que Noah dit, pas à le répéter en entier (le sous-titre fait déjà ça).

## Principes
1. **Ses mots, pas les nôtres.** On reprend ses expressions, raccourcies en 2 à 6 mots. On ne reformule pas en
   jargon, on n'ajoute pas d'idée qu'il ne dit pas.
2. **Une idée = un écran**, 1 à 4 lignes. Un nouvel écran toutes les 4 à 8 s environ ; des trous sans aplat sont normaux.
3. **Chaque aplat tombe sur le mot qui le déclenche** (temps lu dans `plan/NN.json`, ou `lire.py`).
4. **Un seul aplat vert par écran** : le mot qui porte (le bénéfice, le résultat, le mot-clé). Anthracite pour le
   sujet ou le contexte, blanc pour les listes et les détails.
5. **L'accroche** (0 à 5 s) : 2 lignes en grand (84 px), dès la première image (t ≈ 0,05 s).
6. **Les listes d'étapes** se cochent au rythme où il les dit. Les canaux ou exemples s'alignent côte à côte.
7. **Le CTA** : `button()` exactement quand il dit « cliquez » / « prenez rendez-vous », avec ses mots
   (« Prendre rendez-vous », « Réserver un audit »), puis éventuellement les conditions qu'il cite, cochées.
8. Vouvoiement, comme Noah dans ses pubs. Pas d'emoji, pas de point d'exclamation, pas de tiret long « — ».
9. Une faute de transcription corrige seulement le sous-titre (`FIX` / `PAIRS`). Ce que Noah dit ne se change pas.
10. Une affirmation douteuse (chiffre non vérifié) : on la laisse dans le sous-titre, on ne l'affiche pas en aplat,
    et on le note en tête de `pubs/NN.py` (voir `exemples/pub-07-structure-video.py`).

## Preuves que Noah cite (validées par Ben, affichables quand il les dit)
- Virage Prépa : ROAS de 10 sur Google, Meta, ChatGPT et TikTok Ads ; budget passé d'environ 2 000 € à 20-25 000 €
  pour 200 à 250 000 € de chiffre.
- AST Max : coût par lead de moins de 5 €.
- Purpoza pour ses propres campagnes Meta : ROAS de plus de 15.
- Les chiffres visibles sur les captures de comptes pub que Ben fournit (dossier `screens/`, privé).
Tout autre chiffre : demander à Ben avant de l'afficher.

## Exemple : la pub 14 (modèle validé)
Accroche « ChatGPT Ads / vient de sortir » → qui en profite → le canal qui convertit le plus → comparaison avec le
bouche à oreille → le parcours en 3 étapes cochées → GEO/SEO trop lents → comme Google Ads → une recherche tapée
→ confiance, clic, conversion → peu de concurrents → la VSL → le bouton → les conditions cochées.
Voir `exemples/pub-14-chatgpt-ads.py`.
