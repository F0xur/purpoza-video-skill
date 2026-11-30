---
name: purpoza-video
description: Monter les pubs vidéo verticales 9:16 de Purpoza (agence d'acquisition de Noah) dans leur DA exacte, du rush au fichier livré - coupures (dérush), sous-titres mot à mot, motion design posé sur l'image, sound design, outro au cygne, export SDR. À utiliser dès qu'on parle de pub, ad, reel, short, story ou montage vidéo « Purpoza », de « DA Purpoza », ou qu'on donne des rushes face caméra de Noah.
---

# Pubs vidéo Purpoza : la méthode complète

Tu montes des pubs Meta (reels, stories) verticales 9:16 pour **Purpoza**, l'agence d'acquisition de Noah
(Google Ads, Meta Ads, ChatGPT Ads). La DA a été validée par Ben (Blue Star) sur la pub 14 le 30 nov. 2026 :
tu la reproduis à l'identique, tu n'inventes pas de nouveau style.

Le rendu, en une phrase : Noah face caméra, plein écran, couleurs d'origine ; au-dessus de sa tête, des aplats
nets (zéro arrondi) vert #C5FC50 / anthracite #282828 / blanc qui reprennent ses mots au moment où il les dit ;
en bas, un sous-titre mot à mot avec le mot prononcé surligné en vert ; une musique discrète, un petit son à
chaque apparition ; à la fin, une grille de carrés anthracite recouvre l'image et le cygne Purpoza apparaît.

## Règles qui ne se discutent pas

1. **Jamais de son ni de vidéo lus pendant le travail** (Ben est souvent en appel). Tout se vérifie par
   fichiers : transcription, images extraites, mesures `ffprobe` / `ebur128`.
2. **Aucun chiffre, aucun fait inventé.** Le texte à l'écran reprend les mots de Noah. Un chiffre ne s'affiche
   que s'il le dit dans la vidéo ET qu'il est vrai (preuves validées : `references/ecriture.md`).
3. **Couleurs du rush intactes.** Pas d'étalonnage. Rush iPhone HDR : conversion SDR avec `avconvert` d'Apple
   d'abord, livraison en SDR BT.709.
4. **Charte Purpoza, pas Blue Star.** Vert #C5FC50 + anthracite #282828 + blanc, police Archivo, aucun arrondi,
   jamais de vert en texte sur du blanc. Le bleu Blue Star (#0055FF) n'apparaît jamais.
5. **Le dérush n'est jamais recoupé au moment du motion.** Les coupures se font avant (skill `derush`).
6. **Rien dans `~/Downloads` tant que ce n'est pas vérifié** : Ben ouvre les fichiers dès qu'ils arrivent.
7. Parle à Ben en français simple, tutoie-le, ne lui pose que des choix business.

## Le pipeline (une pub = NN, de 01 à 99)

Crée un dossier projet par campagne, par ex. `~/Purpoza/ads-2026-12/` :

```
derush/NN.mp4     cuts/NN.json     pubs/NN.py     screens/ (captures privées)
plan/  cache/  frames/  rendu/     (créés tout seuls)
```

Raccourcis (installés par `install.sh`) :
```bash
PY=~/.claude/skills/purpoza-video/.venv/bin/python
M=~/.claude/skills/purpoza-video/engine
```

### 0. Rush HDR → SDR (si besoin)
`ffprobe -v error -show_entries stream=color_transfer rush.mov` : `arib-std-b67` (HLG) ou `smpte2084` = HDR.
```bash
avconvert -s rush.mov -o rush-sdr.mov -p Preset1920x1080
```
Garde l'orientation verticale, même rendu que QuickTime. Ne jamais lire un rush HLG comme du SDR : couleurs délavées.

### 1. Coupures (dérush)
Charge le skill `derush` (ou l'agent `jarvis`) et suis sa méthode : **une coupe à chaque phrase**, chaque pause
≥ 0,20 s retirée, chaque reprise enlevée, la meilleure prise gardée au son ET à l'image, seconde passe critique
obligatoire. Résultat : `derush/NN.mp4` + `cuts/NN.json` (copie de son `cuts_v2.json`).
Si Ben a dérushé lui-même sans fichier de coupes : `$PY $M/montage.py <projet> NN cuts` les retrouve à l'image.
Une seule transcription Whisper à la fois sur le Mac (plusieurs en parallèle l'ont fait planter).

### 2. Transcription mot à mot
```bash
$PY $M/montage.py <projet> NN transcribe     # -> plan/NN.json (Whisper large-v3-turbo, -ml 1)
$PY $M/lire.py <projet> NN                   # version lisible avec les temps
```

### 3. Écrire `pubs/NN.py` (le cœur du travail)
Lis `references/motion.md` (composants et réglages) et `references/ecriture.md` (quoi mettre à l'écran),
puis pars de `exemples/pub-14-chatgpt-ads.py` (la pub modèle validée). En résumé :
- découpe le discours en idées ; **une idée = un écran** de 1 à 4 lignes d'aplats ;
- chaque aplat apparaît au temps exact du mot qui le déclenche (lu dans `plan/NN.json`) ;
- **un seul aplat vert par écran**, sur ce qui porte le message ; le reste en anthracite ou blanc ;
- cases à cocher pour une suite d'étapes, `search()` pour une recherche Google/ChatGPT, `video_card()` quand il
  parle d'une vidéo, `button()` quand il dit « cliquez », `shot()` pour une capture de résultats ;
- corrige les fautes de transcription des sous-titres avec `FIX` (un mot) et `PAIRS` (plusieurs mots).

### 4. Contrôle des images avant tout rendu
```bash
$PY $M/montage.py <projet> NN frames 1.5 8.2 17 33 60
```
Regarde chaque `frames/NN_t_*.png` (outil Read) : textes justes, aucun débordement, rien sur le visage,
sous-titre lisible, un seul vert par écran. Corrige `pubs/NN.py` et recommence.

### 5. Son puis rendu
```bash
$PY $M/montage.py <projet> NN audio     # voix −15 LUFS + musique + sons -> cache/NN-mix.wav
$PY $M/montage.py <projet> NN render    # -> rendu/NN - Purpoza.mp4
```
Le son se recalcule après chaque changement de `pubs/NN.py` (les bruitages suivent les animations).
Annonce la durée de calcul à Ben si la pub est longue (source 4K : environ 1 à 2 min par minute de vidéo).

### 6. Vérification puis livraison
```bash
$M/verifier.sh <projet> NN              # 1080×1920, bt709, durée = dérush + 2,4 s, ≈ −15 LUFS ; frames/verif_NN.png
$PY $M/montage.py <projet> NN livrer    # -> ~/Downloads/Purpoza ad NN - 9x16.mp4
```
Regarde `frames/verif_NN.png` (début, milieu, fin du discours, outro). Ne livre que si tout est bon.
Fais valider **une première pub** par Ben avant de décliner les autres.

## Références
- `references/charte.md` : couleurs, police, tailles, positions, ce qui est interdit.
- `references/motion.md` : chaque composant animé, ses courbes, ses durées, comment l'appeler.
- `references/sound-design.md` : voix, musique, bruitages, niveaux, ducking.
- `references/ecriture.md` : quoi écrire à l'écran, rythme, preuves autorisées, CTA.
- `references/checklist.md` : la liste de contrôle avant livraison.
- `exemples/` : pubs réelles validées (`pub-14-chatgpt-ads.py` = le modèle).
- Coupures : skill `derush` (installé à côté) et agent `jarvis`.
