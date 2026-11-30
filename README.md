# Purpoza Video : le skill Claude Code des pubs vidéo Purpoza

Ce repo contient tout ce qu'il faut pour que **Claude Code** monte les pubs vidéo verticales (9:16, reels et
stories Meta) de **Purpoza** exactement dans leur DA, sur n'importe quel Mac : les coupures, les sous-titres,
le motion design, le sound design, l'outro et l'export.

![Aperçu de la DA Purpoza : accroche, étapes cochées, bouton, outro au cygne](docs/apercu.png)

## Ce que fait le skill

| Étape | Ce qui se passe | Où c'est décrit |
|---|---|---|
| Rush HDR → SDR | conversion Apple `avconvert`, couleurs intactes | `skills/purpoza-video/SKILL.md` |
| Coupures (dérush) | une coupe à chaque phrase, reprises retirées, meilleure prise au son et à l'image, 2 passes | `skills/derush/SKILL.md`, agent `agents/jarvis.md` |
| Sous-titres | mot à mot, le mot prononcé surligné en vert | `references/motion.md` |
| Motion | aplats nets vert / anthracite / blanc au-dessus de la tête, coches, recherche tapée, bouton cliqué, captures de résultats | `references/motion.md`, `references/charte.md` |
| Sound design | voix à −15 LUFS, musique 5-8 % avec ducking, un bruitage par animation | `references/sound-design.md` |
| Texte à l'écran | les mots de Noah, un vert par écran, aucun chiffre inventé | `references/ecriture.md` |
| Outro | grille de carrés anthracite puis le cygne Purpoza (2,4 s) | `references/motion.md` |
| Export | 1080×1920, H.264, SDR BT.709, cadence d'origine | `references/charte.md` |
| Contrôle | mesures automatiques + images à vérifier, jamais de son lu | `references/checklist.md` |

## Installer sur un autre Mac (10 minutes)

Il faut : un Mac, [Homebrew](https://brew.sh), [Claude Code](https://claude.com/claude-code).

1. Sur le Mac de Ben, préparer les sons (ils ne sont pas sur GitHub, voir plus bas) :
   ```bash
   ./pack-assets.sh
   ```
   → `~/Downloads/purpoza-assets-prives.zip`, à envoyer sur l'autre Mac (AirDrop, Drive privé…).
2. Sur l'autre Mac :
   ```bash
   git clone https://github.com/F0xur/purpoza-video-skill.git
   ```
   ```bash
   cd purpoza-video-skill && ./install.sh ~/Downloads/purpoza-assets-prives.zip
   ```
   Le script installe ffmpeg, whisper.cpp et Python, copie les skills `purpoza-video` et `derush` et l'agent
   `jarvis` dans `~/.claude/`, et télécharge le modèle de transcription (1,6 Go, une seule fois).
3. Vérifier que tout marche (fausse pub avec une voix de synthèse, aucun son joué) :
   ```bash
   ./tester.sh
   ```
   Il doit afficher `1080,1920,bt709,bt709` et environ `-15 LUFS`.
4. Dans Claude Code : « Monte la pub 03 Purpoza, le rush est dans ~/Downloads/03.mov ».

## Pourquoi les sons ne sont pas dans le repo
Les bruitages (Pixabay) et la musique ont des licences qui interdisent de les republier tels quels sur un dépôt
public. Le repo donne leur liste exacte et leur source (`skills/purpoza-video/assets/README.md`) ; les fichiers
voyagent dans le zip privé. Les captures de comptes publicitaires des clients restent aussi en privé (`screens/`).

## Organisation

```
install.sh            installe tout dans ~/.claude
tester.sh             fausse pub de bout en bout pour vérifier l'installation
pack-assets.sh        zip privé des sons et de la musique
agents/jarvis.md      agent monteur spécialisé dans le dérush
skills/derush/        méthode et outils des coupures
skills/purpoza-video/
  SKILL.md            la méthode complète, étape par étape
  references/         charte, motion, sound design, écriture, checklist
  engine/             montage.py (moteur), lire.py, verifier.sh
  exemples/           pubs réelles validées (pub-14 = le modèle) + pub de test
  assets/brand/       police Archivo, logo, curseur
```

## Un projet de pubs
```
~/Purpoza/ads-2026-12/
  derush/03.mp4      la vidéo dérushée
  cuts/03.json       ses coupes
  pubs/03.py         ses animations (écrites par Claude d'après la transcription)
  rendu/03 - Purpoza.mp4
```
Livraison : `~/Downloads/Purpoza ad 03 - 9x16.mp4`.

DA validée par Ben (Blue Star) le 30 novembre 2026 sur la pub 14. Mac uniquement (avconvert, say).
